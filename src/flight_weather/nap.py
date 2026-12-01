"""Nap va kiem tra tinh toan ven du lieu tho BTS (Chuyen bay) & IEM (Thoi tiet)."""
import logging
import zipfile
from pathlib import Path
import pandas as pd

from .lop_co_so import (
    BoNapDuLieu,
    DuLieuHongError,
    KhongTimThayDuLieuError,
    ThieuCotError,
)

logger = logging.getLogger("flight_weather")


class BoNapChuyenBayBTS(BoNapDuLieu):
    """Bo nap va hop nhat du lieu chuyen bay tu thu muc chua cac tep .zip cua BTS."""

    COT_BAT_BUOC = {"Year", "Month", "FlightDate", "Origin", "Dest", "CRSDepTime", "DepDelay"}

    def __init__(self, duong_dan: str | Path, ma_san_bay: str = "JFK") -> None:
        super().__init__(duong_dan)
        self.ma_san_bay = ma_san_bay.strip().upper()

    @staticmethod
    def _doc_mot_tep_zip(duong_dan_zip: Path, ma_san_bay: str) -> pd.DataFrame:
        """Doc mot tep .zip BTS tren RAM, kiem tra cot va loc theo ma san bay."""
        if duong_dan_zip.stat().st_size == 0:
            raise DuLieuHongError(f"Tep ZIP rong (0 byte): '{duong_dan_zip.name}'")

        if not zipfile.is_zipfile(duong_dan_zip):
            raise DuLieuHongError(f"Tep hong dinh dang ZIP: '{duong_dan_zip.name}'")

        with zipfile.ZipFile(duong_dan_zip, "r") as z:
            cac_file_csv = [f for f in z.namelist() if f.lower().endswith(".csv")]
            if not cac_file_csv:
                raise DuLieuHongError(f"Khong tim thay tep .csv ben trong: '{duong_dan_zip.name}'")

            with z.open(cac_file_csv[0]) as f:
                df_tam = pd.read_csv(f, low_memory=False)

        if df_tam.empty:
            raise DuLieuHongError(f"Tep CSV ben trong '{duong_dan_zip.name}' khong co du lieu.")

        cot_thieu = BoNapChuyenBayBTS.COT_BAT_BUOC - set(df_tam.columns)
        if cot_thieu:
            raise ThieuCotError(
                f"Tep '{duong_dan_zip.name}' thieu cac cot bat buoc: {sorted(cot_thieu)}"
            )

        dieu_kien = df_tam["Origin"].astype(str).str.strip().str.upper() == ma_san_bay
        return df_tam[dieu_kien].copy()

    def nap(self) -> pd.DataFrame:
        """Quet toan bo tep .zip trong thu muc, loc san bay va gop thanh 1 DataFrame."""
        if not self.duong_dan.exists() or not self.duong_dan.is_dir():
            raise KhongTimThayDuLieuError(f"Khong tim thay thu muc BTS tai: '{self.duong_dan}'")

        danh_sach_zip = sorted(self.duong_dan.rglob("*.zip"))
        if not danh_sach_zip:
            raise KhongTimThayDuLieuError(f"Thu muc '{self.duong_dan}' khong chua tep .zip nao.")

        danh_sach_df: list[pd.DataFrame] = []
        for tep_zip in danh_sach_zip:
            df_loc = self._doc_mot_tep_zip(tep_zip, self.ma_san_bay)
            danh_sach_df.append(df_loc)
            logger.info("Da nap %s -> %d dong (%s)", tep_zip.name, len(df_loc), self.ma_san_bay)

        df_tong = pd.concat(danh_sach_df, ignore_index=True)
        if df_tong.empty:
            raise DuLieuHongError(
                f"Khong co chuyen bay nao xuat phat tu '{self.ma_san_bay}' trong {len(danh_sach_zip)} tep."
            )

        self._du_lieu = df_tong
        logger.info("Hoan tat nap BTS: %d dong x %d cot", df_tong.shape[0], df_tong.shape[1])
        return df_tong


class BoNapThoiTietIEM(BoNapDuLieu):
    """Bo nap du lieu quan trac thoi tiet theo gio tu tep CSV cua IEM."""

    COT_BAT_BUOC = {"station", "valid", "tmpf", "sknt", "vsby", "p01i", "metar"}

    def __init__(self, duong_dan: str | Path, ky_hieu_thieu: list[str] | None = None) -> None:
        super().__init__(duong_dan)
        self.ky_hieu_thieu = ky_hieu_thieu or ["M"]

    def nap(self) -> pd.DataFrame:
        """Doc tep CSV thoi tiet IEM, quy doi 'M' sang NaN va kiem tra cot bat buoc."""
        if not self.duong_dan.exists() or not self.duong_dan.is_file():
            raise KhongTimThayDuLieuError(f"Khong tim thay tep thoi tiet tai: '{self.duong_dan}'")

        if self.duong_dan.stat().st_size == 0:
            raise DuLieuHongError(f"Tep thoi tiet '{self.duong_dan.name}' bi rong (0 byte).")

        df_thoi_tiet = pd.read_csv(
            self.duong_dan,
            na_values=self.ky_hieu_thieu,
            low_memory=False,
        )

        if df_thoi_tiet.empty:
            raise DuLieuHongError(f"Tep '{self.duong_dan.name}' khong chua du lieu.")

        cot_thieu = self.COT_BAT_BUOC - set(df_thoi_tiet.columns)
        if cot_thieu:
            raise ThieuCotError(
                f"Tep thoi tiet thieu cac cot quan trong: {sorted(cot_thieu)}"
            )

        self._du_lieu = df_thoi_tiet
        logger.info("Hoan tat nap IEM: %d dong x %d cot", df_thoi_tiet.shape[0], df_thoi_tiet.shape[1])
        return df_thoi_tiet


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Doc du lieu tho tu thu muc BTS (.zip) hoac tep CSV thoi tiet IEM tren RAM.

    Tham so:
        duong_dan: duong dan toi thu muc chua tep .zip BTS hoac tep .csv IEM.

    Tra ve:
        Bang du lieu pandas.DataFrame da nap (khong tu ghi tep ra o cung).

    Ngoai le:
        KhongTimThayDuLieuError: khi duong dan khong ton tai.
        DuLieuHongError: khi tep rong, hong dinh dang hoac khong co du lieu.
        ThieuCotError: khi thieu cac cot bat buoc.
    """
    path_obj = Path(duong_dan)
    if not path_obj.exists():
        raise KhongTimThayDuLieuError(f"Khong tim thay duong dan du lieu: '{path_obj}'")

    if path_obj.is_dir():
        return BoNapChuyenBayBTS(path_obj).nap()
    return BoNapThoiTietIEM(path_obj).nap()