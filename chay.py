"""Điểm vào duy nhất cho bốn giai đoạn và toàn bộ quy trình."""

import argparse
import json
import logging
import platform
import random
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

from src.flight_weather.bieu_do import BoBieuDo
from src.flight_weather.cau_hinh import CauHinh
from src.flight_weather.lam_sach import BoLamSach, thong_ke_lam_sach
from src.flight_weather.lop_co_so import DuLieuError, TepDuLieuError, _kiem_tra_cot
from src.flight_weather.nap import _nguon
from src.flight_weather.phan_tich import PhanTichJFK


def _ghi_json(tep, du_lieu):
    tep.parent.mkdir(parents=True, exist_ok=True)
    tep.write_text(
        json.dumps(du_lieu, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8"
    )


def _ghi_csv(tep, bang):
    tep.parent.mkdir(parents=True, exist_ok=True)
    tam = tep.with_suffix(".csv.tmp")
    bang.to_csv(tam, index=False, encoding="utf-8-sig")
    tam.replace(tep)


class QuyTrinh:
    """Điều phối giai đoạn, ghi nhật ký và quản lý đầu ra trung gian.

    Tham so:
        cau_hinh: cấu hình đã kiểm tra.
    Tra ve:
        Bộ điều phối cho một lần chạy.
    Ngoai le:
        TepDuLieuError: thiếu đầu vào ở bước được chọn.
    """

    def __init__(self, cau_hinh: CauHinh) -> None:
        self.ch = cau_hinh
        self.path = cau_hinh.duong_dan
        self.bat_dau = perf_counter()
        self.pt = None
        self.ds_bang = []

    def _nap(self):
        for ten in ("bts", "iem"):
            nguon = _nguon(self.path(ten), self.ch)
            bang = nguon.nap()
            _kiem_tra_cot(bang, self.ch[ten]["bat_buoc"], str(self.path(ten)))
            _ghi_csv(self.path("tam_" + ten), bang)
            logging.info(
                "%r vào=%d ra=%d loại=0, giữ dữ liệu thô", nguon, len(nguon), len(bang)
            )

    def _doc(self, ten, buoc):
        tep = self.path(ten)
        if not tep.is_file():
            raise TepDuLieuError(f"Thiếu {tep}, cần chạy --giai-doan {buoc}")
        try:
            return pd.read_csv(tep, low_memory=False)
        except (OSError, ValueError) as exc:
            raise TepDuLieuError(f"Không đọc được {tep}: {exc}") from exc

    def _lam_sach(self):
        bo = BoLamSach(self.ch)
        sach, dem, so_dong = {}, {}, {}
        for ten in ("bts", "iem"):
            tho = self._doc("tam_" + ten, "nap")
            so_dong[ten] = len(tho)
            try:
                sau = bo.xu_ly(tho)
            except DuLieuError as exc:
                raise DuLieuError(f"{self.path('tam_' + ten)}: {exc}") from exc
            sach[ten] = sau
            dem[ten] = thong_ke_lam_sach(tho, sau)
            logging.info(
                "%s vào=%d ra=%d loại=%d, thiếu/sai khóa=%d, ngoài phạm vi=%d, thống kê=%s",
                ten,
                len(tho),
                len(sau),
                len(tho) - len(sau),
                sau.attrs["thieu_khoa"],
                sau.attrs["ngoai_pham_vi"],
                dem[ten],
            )
        ghep = bo.ghep(sach["bts"], sach["iem"])
        logging.info(
            "Ghép trái BTS=%d IEM=%d ra=%d loại=0, giữ %d chuyến không khớp",
            len(sach["bts"]),
            len(sach["iem"]),
            len(ghep),
            ghep.weather_time_utc.isna().sum(),
        )
        _ghi_csv(self.path("hop_nhat"), ghep)
        _ghi_json(
            self.path("kiem_ke"),
            {
                "so_dong_tho": so_dong,
                "thong_ke": dem,
                "so_dong_sach": len(ghep),
                "pham_vi": self.ch["pham_vi"],
            },
        )

    def _phan_tich(self):
        tep = self.path("hop_nhat")
        try:
            self.pt = PhanTichJFK(self._doc("hop_nhat", "lam-sach"), self.ch)
            bang = self.pt.tao_bang()
        except DuLieuError as exc:
            raise DuLieuError(f"{tep}: {exc}") from exc
        thu_muc = self.path("bang")
        muc_luc = thu_muc / "MUC_LUC.csv"
        tep_cu = set(pd.read_csv(muc_luc, encoding="utf-8-sig")["tep"]) if muc_luc.is_file() else set()
        tep_moi = set(bang["MUC_LUC"]["tep"])
        self.ds_bang = []
        for ten, t in bang.items():
            if ten == "MUC_LUC":
                continue
            path = thu_muc / (ten + ".csv")
            xuat = t.copy()
            for cot in t.select_dtypes(include="floating"):
                xuat[cot] = t[cot].round(3)
            _ghi_csv(path, xuat)
            self.ds_bang.append(path.relative_to(self.ch.goc).as_posix())
        # Chỉ dọn CSV do lần chạy trước liệt kê trong thư mục kết quả.
        for ten in tep_cu - tep_moi:
            cu = Path(ten)
            path = thu_muc / cu
            if (len(cu.parts) == 2 and cu.suffix == ".csv" and not cu.anchor
                    and path.resolve().is_relative_to(thu_muc.resolve())):
                path.unlink(missing_ok=True)
        _ghi_csv(muc_luc, bang["MUC_LUC"])
        self.ds_bang.append(muc_luc.relative_to(self.ch.goc).as_posix())
        d = self.pt.df
        logging.info(
            "Phân tích vào=%d ra=%d dòng trong %d bảng, loại khỏi mẫu trễ=%d "
            "(hủy hoặc thiếu độ trễ), thiếu bộ ba thời tiết=%d",
            len(d),
            sum(map(len, bang.values())),
            len(bang),
            d.tre.isna().sum(),
            (~d.du_so_do).sum(),
        )

    def _bieu_do(self):
        if self.pt is None:
            self._phan_tich()
        audit = json.loads(self.path("kiem_ke").read_text(encoding="utf-8"))
        if audit["pham_vi"] != self.ch["pham_vi"] or audit["so_dong_sach"] != len(self.pt.df):
            raise DuLieuError("Phạm vi hoặc số dòng đã đổi, hãy chạy --giai-doan tat-ca")
        ds = BoBieuDo(self.pt).ve(self.path("hinh"))
        logging.info(
            "Biểu đồ vào=%d ra=%d PNG, loại=0, dùng bảng đã tổng hợp", len(self.pt.df), len(ds)
        )
        dem = audit["thong_ke"]
        _ghi_json(
            self.path("tom_tat"),
            {
                **self.ch["thong_tin_nhom"],
                "nguon_du_lieu": [
                    {"ten": ten.upper(), "loai": loai, "duong_dan": self.ch["duong_dan"][ten]}
                    for ten, loai in (("bts", "zip"), ("iem", "csv"))
                ],
                "so_dong_tho": audit["so_dong_tho"]["bts"],
                "so_dong_sach": len(self.pt.df),
                "thong_ke_lam_sach": {k: dem["bts"][k] + dem["iem"][k] for k in dem["bts"]},
                "ket_qua": self.pt.tra_loi(),
                "hinh": [p.relative_to(self.ch.goc).as_posix() for p in ds],
                "bang": self.ds_bang,
                "seed": self.ch["seed"],
                "phien_ban_python": platform.python_version(),
                "thoi_gian_chay_giay": round(perf_counter() - self.bat_dau, 2),
            },
        )

    def chay(self, giai_doan: str) -> None:
        """Chạy tuần tự hoặc đọc đầu ra của bước trước.

        Tham so:
            giai_doan: lựa chọn từ argparse.
        Tra ve:
            Không có, kết quả ghi theo YAML.
        Ngoai le:
            DuLieuError: đầu vào bị thiếu hoặc không hợp lệ.
        """
        buoc = {
            "nap": self._nap,
            "lam-sach": self._lam_sach,
            "phan-tich": self._phan_tich,
            "bieu-do": self._bieu_do,
        }
        for ten in buoc if giai_doan == "tat-ca" else [giai_doan]:
            logging.info("Bắt đầu %s", ten)
            buoc[ten]()
            logging.info("Hoàn tất %s", ten)
            print(f"[xong] {ten}", flush=True)


def _main() -> int:
    parser = argparse.ArgumentParser(description="Phân tích chậm chuyến và thời tiết")
    parser.add_argument(
        "--giai-doan",
        choices=["nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"],
        default="tat-ca",
    )
    parser.add_argument("--cau-hinh", default="cau_hinh.yaml")
    args = parser.parse_args()
    try:
        ch = CauHinh(args.cau_hinh)
        tep = ch.duong_dan("nhat_ky")
        tep.parent.mkdir(parents=True, exist_ok=True)
        logging.basicConfig(
            filename=tep,
            filemode="w",
            encoding="utf-8",
            level=logging.INFO,
            format="%(asctime)s %(levelname)s %(message)s",
        )
        random.seed(ch["seed"])
        np.random.seed(ch["seed"])
        QuyTrinh(ch).chay(args.giai_doan)
        return 0
    except Exception as exc:
        if logging.getLogger().handlers:
            logging.exception("Lỗi %s", args.giai_doan)
        sys.stderr.reconfigure(errors="replace")
        print(f"Lỗi {args.giai_doan}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(_main())
