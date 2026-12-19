"""Đọc dữ liệu chuyến bay BTS và dữ liệu thời tiết IEM."""

import re
from collections.abc import Iterator
from pathlib import Path
from zipfile import BadZipFile, ZipFile

import pandas as pd

from .cau_hinh import doc_cau_hinh
from .lop_co_so import (
    DuLieuHongError,
    KhongTimThayDuLieuError,
    NguonDuLieu,
    ThieuCotError,
)


class _NguonCauHinh(NguonDuLieu):
    def __init__(self, duong_dan: str | Path, cau_hinh: dict | None = None) -> None:
        super().__init__(duong_dan)
        self.cau_hinh = doc_cau_hinh() if cau_hinh is None else cau_hinh


class NguonThoiTietIEM(_NguonCauHinh):
    """Đọc bảng quan trắc thời tiết từ một tệp CSV."""

    def nap(self) -> pd.DataFrame:
        duong_dan = self.duong_dan
        if not duong_dan.is_file():
            raise KhongTimThayDuLieuError(f"Không tìm thấy tệp CSV: {duong_dan}")

        try:
            bang = pd.read_csv(duong_dan, keep_default_na=False, na_values=[""], low_memory=False)
        except (OSError, UnicodeError, pd.errors.ParserError, pd.errors.EmptyDataError) as loi:
            raise DuLieuHongError(f"Không đọc được CSV {duong_dan}: {loi}") from loi

        try:
            self.kiem_tra_cot(bang, self.cau_hinh["inspect"]["iem"]["cot_bat_buoc"])
        except ThieuCotError as loi:
            raise ThieuCotError(f"{duong_dan}: {loi}") from loi

        if bang.empty:
            raise DuLieuHongError(f"Tệp CSV không có dòng dữ liệu: {duong_dan}")

        self._du_lieu = bang
        return bang


class NguonChuyenBayBTS(_NguonCauHinh):
    """Đọc một ZIP chỉ định hoặc các ZIP tháng thuộc phạm vi dự án."""

    def _danh_sach_zip(self) -> list[Path]:
        nguon = self.duong_dan
        if nguon.is_file() and nguon.suffix.lower() == ".zip":
            return [nguon]
        if not nguon.is_dir():
            raise KhongTimThayDuLieuError(f"Không tìm thấy nguồn ZIP: {nguon}")

        du_an = self.cau_hinh["project"]
        dau, cuoi = du_an["start_year"], du_an["end_year"]
        theo_thang = {}
        for tep in nguon.iterdir():
            if not tep.is_file() or tep.suffix.lower() != ".zip":
                continue
            khop = re.search(r"(?:^|[_-])(\d{4})[_-](\d{1,2})$", tep.stem)
            if not khop:
                raise DuLieuHongError(f"{tep}: tên ZIP cần kết thúc bằng YYYY_MM.zip")
            nam, thang = map(int, khop.groups())
            if not dau <= nam <= cuoi:
                continue
            if not 1 <= thang <= 12:
                raise DuLieuHongError(f"{tep}: tháng không hợp lệ")
            if (nam, thang) in theo_thang:
                raise DuLieuHongError(f"{tep}: trùng tháng với {theo_thang[nam, thang]}")
            theo_thang[nam, thang] = tep

        if not theo_thang:
            raise KhongTimThayDuLieuError(f"Không có ZIP BTS năm {dau}–{cuoi} trong {nguon}")
        return [theo_thang[khoa] for khoa in sorted(theo_thang)]

    def nap_tung_phan(self) -> Iterator[pd.DataFrame]:
        """Đọc theo thứ tự năm, tháng mà không giữ lại bảng tháng trước."""
        for tep in self._danh_sach_zip():
            yield self._doc_zip(tep)

    def nap(self) -> pd.DataFrame:
        """Dùng khi cần toàn bộ dữ liệu trong một DataFrame."""
        bang = list(self.nap_tung_phan())
        self._du_lieu = bang[0] if len(bang) == 1 else pd.concat(bang, ignore_index=True)
        return self._du_lieu

    def _doc_zip(self, tep_zip: Path) -> pd.DataFrame:
        """Đọc trực tiếp CSV trong một ZIP tháng."""
        try:
            with ZipFile(tep_zip) as kho:
                cac_csv = []
                for tep in kho.infolist():
                    if not tep.is_dir() and tep.filename.lower().endswith(".csv"):
                        cac_csv.append(tep)

                if len(cac_csv) != 1:
                    raise DuLieuHongError(
                        f"{tep_zip}: cần đúng một CSV, tìm thấy {len(cac_csv)}."
                    )

                with kho.open(cac_csv[0]) as tep_csv:
                    bang = pd.read_csv(tep_csv, low_memory=False)
        except (BadZipFile, OSError, RuntimeError, UnicodeError,
                pd.errors.ParserError, pd.errors.EmptyDataError) as loi:
            raise DuLieuHongError(f"Không đọc được ZIP {tep_zip}: {loi}") from loi

        cot_bat_buoc = self.cau_hinh["inspect"]["bts"]["cot_bat_buoc"]
        try:
            self.kiem_tra_cot(bang, cot_bat_buoc)
        except ThieuCotError as loi:
            raise ThieuCotError(f"{tep_zip}: {loi}") from loi

        if bang.empty:
            raise DuLieuHongError(f"CSV trong {tep_zip} không có dòng dữ liệu.")

        return bang


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Đọc một CSV IEM, một ZIP BTS hoặc thư mục chứa các ZIP BTS."""
    duong_dan = Path(duong_dan)
    if not duong_dan.exists():
        raise KhongTimThayDuLieuError(f"Không tìm thấy đường dẫn: {duong_dan}")

    if duong_dan.is_dir() or duong_dan.suffix.lower() == ".zip":
        return NguonChuyenBayBTS(duong_dan).nap()

    if duong_dan.suffix.lower() == ".csv":
        return NguonThoiTietIEM(duong_dan).nap()

    raise DuLieuHongError(f"Định dạng dữ liệu không được hỗ trợ: {duong_dan}")
