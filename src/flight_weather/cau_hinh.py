"""Đọc YAML an toàn, kiểm tra giá trị và giới hạn vị trí đầu ra."""

from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import yaml

from .lop_co_so import CauHinhError


class CauHinh:
    """Thống nhất tham số giữa các giai đoạn.

    Tham so:
        tep: tệp YAML, mặc định ở gốc kho.
    Tra ve:
        Đối tượng truy cập từng mục theo tên.
    Ngoai le:
        CauHinhError: thiếu tệp, khóa hoặc giá trị sai miền.
    """

    def __init__(self, tep: str | Path = "cau_hinh.yaml") -> None:
        self.goc = Path(__file__).resolve().parents[2]
        self.tep = self.goc / tep
        try:
            self._muc = yaml.safe_load(self.tep.read_text(encoding="utf-8"))
            self._kiem_tra()
        except (
            KeyError,
            ValueError,
            TypeError,
            AttributeError,
            OSError,
            yaml.YAMLError,
            ZoneInfoNotFoundError,
            CauHinhError,
        ) as exc:
            raise CauHinhError(f"{self.tep.name} không hợp lệ, kiểm tra {exc}") from exc

    def __getitem__(self, ten: str) -> dict | int:
        try:
            return self._muc[ten]
        except KeyError as exc:
            raise CauHinhError(f"Thiếu mục {ten}") from exc

    @property
    def san_bay(self) -> str:
        """Lấy mã sân bay dùng chung cho hai nguồn.

        Tham so:
            Không có.
        Tra ve:
            Mã đã chuẩn hóa.
        Ngoai le:
            CauHinhError: thiếu mã khi đọc YAML.
        """
        ma = self["pham_vi"]["san_bay"].strip().upper()
        return self["ma_san_bay"].get(ma, ma)

    def duong_dan(self, ten: str) -> Path:
        """Tra cứu đường dẫn theo gốc kho, độc lập thư mục làm việc.

        Tham so:
            ten: khóa trong duong_dan.
        Tra ve:
            Vị trí tệp hoặc thư mục.
        Ngoai le:
            CauHinhError: đường dẫn nằm ngoài kho.
        """
        p = Path(self["duong_dan"][ten])
        if (
            p.is_absolute()
            or ".." in p.parts
            or not (self.goc / p).resolve().is_relative_to(self.goc)
        ):
            raise CauHinhError(f"duong_dan.{ten}")
        return self.goc / p

    def _kiem_tra(self):
        for muc in ("bts", "iem"):
            nguon = self[muc]
            cot = nguon["ma"] + nguon["so"] + nguon["khac"]
            if not nguon["bat_buoc"] or not set(nguon["bat_buoc"]).issubset(cot):
                raise CauHinhError(f"{muc}.bat_buoc")
        p, a = self["pham_vi"], self["phan_tich"]
        ZoneInfo(p["mui_gio"])
        dau, cuoi = p["nam"]
        if not self.san_bay or dau > cuoi or p["lech_toi_da_phut"] < 0:
            raise CauHinhError("pham_vi")
        if (
            not isinstance(self["seed"], int)
            or not 0 <= self["seed"] < 2**32
            or self["bieu_do"]["dpi"] < 150
        ):
            raise CauHinhError("seed hoặc bieu_do.dpi")
        if self["bieu_do"].get("kieu_xuat", "ghep") not in ("ghep", "don", "tat-ca"):
            raise CauHinhError("bieu_do.kieu_xuat")
        mau = self["bieu_do"].get("mau")
        if mau is not None:
            from matplotlib.colors import is_color_like

            if len(mau) < 5 or not all(is_color_like(v) for v in mau):
                raise CauHinhError("bieu_do.mau cần ít nhất 5 màu hợp lệ")
        nhom = self["thong_tin_nhom"]
        if set(nhom) != {"nhom", "thanh_vien", "cau_hoi"} or not all(nhom.values()):
            raise CauHinhError("thong_tin_nhom")
        if len(a["mua"]) != 4 or len(set(a["mua"])) != 4:
            raise CauHinhError("mua")
        if not 0 < a["ty_le_bat_loi_gio_pct"] <= 100:
            raise CauHinhError("ty_le_bat_loi_gio_pct")
        for cot in ("mua_in", "gio_kt", "tam_nhin_dam"):
            if not a["bat_loi"][cot] > 0:
                raise CauHinhError(f"bat_loi.{cot}")
        for cot in ("tran_ft", "tam_nhin_dam"):
            if len(a["dieu_kien_bay"][cot]) != 3:
                raise CauHinhError(f"dieu_kien_bay.{cot}")
        if not 0 < a["tre_phut"] <= a["tre_dai_phut"]:
            raise CauHinhError("tre_phut hoặc tre_dai_phut")
        for khoa in (
            "mau_nho",
            "top_ngay",
            "top_diem_den",
            "cua_so_ngay",
            "so_su_kien",
            "gio_truoc",
            "gio_sau",
            "gio_toi_thieu",
        ):
            if not isinstance(a[khoa], int) or a[khoa] < 1:
                raise CauHinhError(khoa)
        for ten, moc in {**a["moc"], **a["dieu_kien_bay"], "khung_gio": a["khung_gio"]}.items():
            if not moc or moc != sorted(set(moc)):
                raise CauHinhError(f"mốc phân nhóm {ten}")
        if a["khung_gio"][0] != 0 or a["khung_gio"][-1] != 24:
            raise CauHinhError("khung_gio")
        dich = set()
        for ten in (
            "bts",
            "iem",
            "tam_bts",
            "tam_iem",
            "kiem_ke",
            "hop_nhat",
            "bang",
            "hinh",
            "nhat_ky",
            "tom_tat",
        ):
            path = self.duong_dan(ten).resolve()
            if ten not in ("bts", "iem"):
                if any(
                    path.is_relative_to(self.duong_dan(k).resolve()) for k in ("bts", "iem")
                ):
                    raise CauHinhError(f"Không ghi vào nguồn {ten}")
                if (
                    path.is_relative_to(self.goc / "data" / "raw")
                    or path in dich
                    or path == self.goc
                ):
                    raise CauHinhError(f"Đích ghi không hợp lệ {ten}")
                dich.add(path)
