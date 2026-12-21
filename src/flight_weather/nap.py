"""Nạp CSV và ZIP trực tiếp, lọc sớm sân bay/trạm theo cấu hình, không sửa nguồn."""

from pathlib import Path
from zipfile import BadZipFile, ZipFile

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import NguonDuLieu, TepDuLieuError, _kiem_tra_cot


class NguonBTS(NguonDuLieu):
    """Đọc một ZIP hoặc nối dọc nhiều ZIP cùng lược đồ, lọc sớm sân bay xuất phát.

    Tham so:
        duong_dan: vị trí nguồn BTS.
        quy_tac: danh sách cột trong YAML.
        san_bay: mã IATA sân bay xuất phát cần lọc (mặc định None là không lọc).
        ma_san_bay: bảng ánh xạ chuẩn hóa mã sân bay từ YAML.
    Tra ve:
        Bộ đọc dữ liệu chuyến bay.
    Ngoai le:
        TepDuLieuError: khi nạp nguồn hỏng.
    """

    def __init__(
        self,
        duong_dan: str | Path,
        quy_tac: dict,
        san_bay: str | None = None,
        ma_san_bay: dict | None = None,
    ) -> None:
        super().__init__(duong_dan)
        self.qt = quy_tac
        self.san_bay = san_bay.strip().upper() if san_bay else None
        self.ma_san_bay = ma_san_bay or {}

    def _doc_zip(self, tep: Path) -> pd.DataFrame:
        try:
            with ZipFile(tep) as kho:
                csv = [t for t in kho.namelist() if t.lower().endswith(".csv")]
                if len(csv) != 1:
                    raise TepDuLieuError(f"{tep} cần đúng một CSV, tìm thấy {len(csv)}")
                cot = set(self.qt["ma"] + self.qt["so"] + self.qt["khac"])
                with kho.open(csv[0]) as f:
                    bang = pd.read_csv(f, usecols=lambda c: c in cot, low_memory=False)
                _kiem_tra_cot(bang, self.qt["bat_buoc"], f"{tep} ({csv[0]})")
                if bang.empty:
                    raise TepDuLieuError(f"{tep} chứa CSV rỗng")

                if self.san_bay and "Origin" in bang.columns:
                    goc = (
                        bang["Origin"]
                        .astype("string")
                        .str.strip()
                        .str.upper()
                        .replace(self.ma_san_bay)
                    )
                    bang = bang.loc[goc == self.san_bay].copy()

                return bang
        except (OSError, BadZipFile, RuntimeError, ValueError) as exc:
            raise TepDuLieuError(f"Không đọc được {tep}: {exc}") from exc

    def nap(self) -> pd.DataFrame:
        """Nạp từng tệp theo thứ tự tên, hỗ trợ cả ZIP tổng hợp.

        Tham so:
            Không có.
        Tra ve:
            Các cột BTS được chọn (và đã lọc sân bay nếu cấu hình).
        Ngoai le:
            TepDuLieuError: thiếu ZIP hoặc CSV hỏng.
            ThieuCotError: thiếu cột bắt buộc.
        """
        p = self.duong_dan
        tep = sorted(p.glob("*.zip")) if p.is_dir() else [p]
        if not tep:
            raise TepDuLieuError(f"Không tìm thấy ZIP trong {p}")
        cac_bang = [b for t in tep if not (b := self._doc_zip(t)).empty]
        if not cac_bang:
            raise TepDuLieuError(f"Không có dữ liệu phù hợp trong {p}")
        bang = pd.concat(cac_bang, ignore_index=True)
        self._so_dong = len(bang)
        return bang


class NguonIEM(NguonDuLieu):
    """Đọc các bản tin thời tiết IEM.

    Tham so:
        duong_dan: CSV quan trắc.
        tram: mã trạm IEM cần lọc (mặc định None là không lọc).
        ma_san_bay: bảng ánh xạ chuẩn hóa mã sân bay từ YAML.
    Tra ve:
        Bộ đọc CSV.
    Ngoai le:
        TepDuLieuError: khi nạp nguồn hỏng.
    """

    def __init__(
        self,
        duong_dan: str | Path,
        tram: str | None = None,
        ma_san_bay: dict | None = None,
    ) -> None:
        super().__init__(duong_dan)
        self.tram = tram.strip().upper() if tram else None
        self.ma_san_bay = ma_san_bay or {}

    def nap(self) -> pd.DataFrame:
        """Đọc CSV thô, giữ ký hiệu M và T cho khâu làm sạch.

        Tham so:
            Không có.
        Tra ve:
            Bảng quan trắc.
        Ngoai le:
            TepDuLieuError: CSV rỗng hoặc không đọc được.
        """
        try:
            bang = pd.read_csv(self.duong_dan, low_memory=False)
        except (OSError, ValueError) as exc:
            raise TepDuLieuError(f"Không đọc được {self.duong_dan}: {exc}") from exc
        if bang.empty:
            raise TepDuLieuError(f"CSV rỗng {self.duong_dan}")

        if self.tram and "station" in bang.columns:
            ma_tram = (
                bang["station"]
                .astype("string")
                .str.strip()
                .str.upper()
                .replace(self.ma_san_bay)
            )
            bang = bang.loc[ma_tram == self.tram].copy()
            if bang.empty:
                raise TepDuLieuError(
                    f"Không tìm thấy dữ liệu trạm '{self.tram}' trong {self.duong_dan}"
                )

        self._so_dong = len(bang)
        return bang


def _nguon(duong_dan: str | Path, ch: CauHinh) -> NguonDuLieu:
    p = Path(duong_dan)
    if p.is_dir() or p.suffix.lower() == ".zip":
        return NguonBTS(p, ch["bts"], san_bay=ch.san_bay, ma_san_bay=ch["ma_san_bay"])
    if p.suffix.lower() == ".csv":
        return NguonIEM(p, tram=ch.san_bay, ma_san_bay=ch["ma_san_bay"])
    raise TepDuLieuError(f"Định dạng nguồn không hỗ trợ {p}")


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nạp một nguồn dữ liệu từ ZIP BTS, thư mục ZIP hoặc CSV IEM.

    Tham so:
        duong_dan: tệp hoặc thư mục nguồn.
    Tra ve:
        DataFrame chưa làm sạch (đã lọc theo sân bay trong cấu hình).
    Ngoai le:
        TepDuLieuError: không đọc được nguồn.
        ThieuCotError: CSV trong ZIP thiếu cột BTS.
    """
    return _nguon(duong_dan, CauHinh()).nap()