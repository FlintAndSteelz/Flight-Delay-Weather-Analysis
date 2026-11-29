"""Doc va kiem tra tinh hop le cua tep cau hinh YAML cho toan bo du an."""
from pathlib import Path
from typing import Any
import yaml

from .lop_co_so import (
    DuLieuHongError,
    KhongTimThayDuLieuError,
    ThieuCotError,
)


class CauHinhDuAn:
    """Lop quan ly va kiem tra cac tham so cau hinh tu tep cau_hinh.yaml."""

    KHOA_BAT_BUOC = {
        "thong_tin_nhom",
        "duong_dan",
        "nap_du_lieu",
        "lam_sach",
        "phan_tich",
        "bieu_do",
    }
    DUONG_DAN_BAT_BUOC = {
        "tho_bts",
        "tho_iem",
        "trung_gian_bts",
        "trung_gian_iem",
        "sach_bts",
        "sach_iem",
        "sach_hop_nhat",
        "thu_muc_hinh",
        "thu_muc_bang",
        "tom_tat",
        "nhat_ky",
    }

    def __init__(self, du_lieu: dict[str, Any], duong_dan_tep: str | Path = "cau_hinh.yaml") -> None:
        """Khoi tao va kiem tra tinh hop le cua tu dien cau hinh.

        Tham so:
            du_lieu: tu dien cau hinh da doc tu YAML.
            duong_dan_tep: duong dan tep nguon dung de thong bao loi neu co.

        Ngoai le:
            DuLieuHongError: khi cau hinh rong, sai dinh dang, thieu seed hoac chua duong dan tuyet doi.
            ThieuCotError: khi thieu cac khoa cau hinh bat buoc.
        """
        if not isinstance(du_lieu, dict) or not du_lieu:
            raise DuLieuHongError(f"Tep cau hinh '{duong_dan_tep}' rong hoac sai dinh dang YAML.")

        khoa_thieu = self.KHOA_BAT_BUOC - set(du_lieu.keys())
        if khoa_thieu:
            raise ThieuCotError(
                f"Tep '{duong_dan_tep}' thieu cac muc cau hinh bat buoc: {sorted(khoa_thieu)}"
            )

        duong_dan_cfg = du_lieu.get("duong_dan", {})
        if not isinstance(duong_dan_cfg, dict):
            raise DuLieuHongError("Muc 'duong_dan' trong cau_hinh.yaml phai la mot tu dien.")

        dd_thieu = self.DUONG_DAN_BAT_BUOC - set(duong_dan_cfg.keys())
        if dd_thieu:
            raise ThieuCotError(
                f"Muc 'duong_dan' thieu cac khoa bat buoc: {sorted(dd_thieu)}"
            )

        for ten_khoa, gia_tri in duong_dan_cfg.items():
            if Path(str(gia_tri)).is_absolute():
                raise DuLieuHongError(
                    f"Duong dan '{ten_khoa}: {gia_tri}' phai la duong dan tuong doi, khong duoc dung duong dan tuyet doi."
                )

        if "seed" not in du_lieu or not isinstance(du_lieu["seed"], int):
            raise DuLieuHongError("Tep cau hinh bat buoc phai co khoa 'seed' kieu so nguyen (int).")

        self._du_lieu = du_lieu
        self._duong_dan_tep = Path(duong_dan_tep)

    @classmethod
    def tu_tep(cls, duong_dan: str | Path = "cau_hinh.yaml") -> "CauHinhDuAn":
        """Doc tep YAML tu o dia va tra ve doi tuong CauHinhDuAn da kiem tra.

        Tham so:
            duong_dan: duong dan tuong doi toi tep cau_hinh.yaml.

        Tra ve:
            Doi tuong CauHinhDuAn hop le.

        Ngoai le:
            KhongTimThayDuLieuError: khi tep cau hinh khong ton tai.
            DuLieuHongError: khi tep YAML bi loi cu phap hoac sai cau truc.
            ThieuCotError: khi thieu cac khoa bat buoc.
        """
        path_obj = Path(duong_dan)
        if not path_obj.exists() or not path_obj.is_file():
            raise KhongTimThayDuLieuError(f"Khong tim thay tep cau hinh tai: '{path_obj}'")

        try:
            with path_obj.open("r", encoding="utf-8") as f:
                du_lieu = yaml.safe_load(f)
        except yaml.YAMLError as loi:
            raise DuLieuHongError(f"Loi cu phap YAML trong tep '{path_obj}': {loi}") from loi

        return cls(du_lieu=du_lieu, duong_dan_tep=path_obj)

    @property
    def seed(self) -> int:
        """Tra ve gia tri hat giong ngau nhien co dinh cua du an."""
        return int(self._du_lieu["seed"])

    @property
    def duong_dan(self) -> dict[str, Path]:
        """Tra ve tu dien anh xa ten moc du lieu sang doi tuong Path tuong doi."""
        return {k: Path(v) for k, v in self._du_lieu["duong_dan"].items()}

    def lay_muc(self, ten_muc: str, mac_dinh: Any = None) -> Any:
        """Lay mot muc cau hinh theo ten khoa.

        Tham so:
            ten_muc: ten khoa cap cao nhat trong cau_hinh.yaml.
            mac_dinh: gia tri tra ve neu khoa khong ton tai.

        Tra ve:
            Gia tri cau hinh tuong ung.
        """
        return self._du_lieu.get(ten_muc, mac_dinh)

    def __getitem__(self, khoa: str) -> Any:
        """Cho phep truy cap nhanh tham so bang cu phap cau_hinh['ten_khoa']."""
        if khoa not in self._du_lieu:
            raise ThieuCotError(f"Khoa '{khoa}' khong ton tai trong cau hinh.")
        return self._du_lieu[khoa]

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta doi tuong cau hinh."""
        return f"CauHinhDuAn(tep='{self._duong_dan_tep}', seed={self.seed})"