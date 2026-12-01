"""Cac lop truu tuong va ngoai le dung chung cho toan bo du an."""
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any
import pandas as pd


class LoiDuAnError(Exception):
    """Lop ngoai le goc cho moi loi do chuong trinh chu dong phat ra."""


class KhongTimThayDuLieuError(LoiDuAnError):
    """Phat ra khi khong tim thay tep hoac thu muc du lieu."""


class DuLieuHongError(LoiDuAnError):
    """Phat ra khi tep du lieu bi rong, hong dinh dang hoac khong doc duoc."""


class ThieuCotError(LoiDuAnError):
    """Phat ra khi bang du lieu thieu cac cot bat buoc."""


class BoNapDuLieu(ABC):
    """Lop truu tuong quy dinh giao dien chung cho cac bo nap du lieu."""

    def __init__(self, duong_dan: str | Path, cau_hinh: dict[str, Any] | None = None) -> None:
        """Khoi tao bo nap du lieu.

        Tham so:
            duong_dan: duong dan toi tep hoac thu muc du lieu nguon.
            cau_hinh: tu dien tham so cau hinh cho nguon du lieu.
        """
        self._duong_dan = Path(duong_dan)
        self._cau_hinh = cau_hinh or {}
        self._so_dong_da_nap: int = 0

    @property
    def duong_dan(self) -> Path:
        """Tra ve doi tuong Path cua nguon du lieu."""
        return self._duong_dan

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Doc va kiem tra tinh toan ven du lieu tu nguon.

        Tra ve:
            Bang du lieu pandas DataFrame sau khi nap.
        """

    def __len__(self) -> int:
        """Tra ve so dong du lieu da nap o lan gan nhat."""
        return self._so_dong_da_nap

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta trang thai cua bo nap."""
        return f"{self.__class__.__name__}(duong_dan='{self._duong_dan}', so_dong={self._so_dong_da_nap})"