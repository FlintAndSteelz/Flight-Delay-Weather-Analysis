"""Khai báo giao diện chung và các lỗi của khâu nạp dữ liệu."""

from collections.abc import Iterator
from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


class DuLieuError(Exception):
    """Lỗi chung của chương trình."""


class DuLieuHongError(DuLieuError):
    """Dữ liệu rỗng hoặc không thể đọc được."""


class ThieuCotError(DuLieuError):
    """Dữ liệu thiếu cột bắt buộc."""


class KhongTimThayDuLieuError(DuLieuError):
    """Không tìm thấy tệp hoặc thư mục dữ liệu."""


class NguonDuLieu(ABC):
    """Lưu đường dẫn và cung cấp giao diện chung cho các nguồn dữ liệu."""

    def __init__(self, duong_dan: str | Path) -> None:
        self.duong_dan = Path(duong_dan)
        self._du_lieu = pd.DataFrame()

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Đọc bảng và lưu vào đối tượng sau khi nạp thành công."""
        pass

    def nap_tung_phan(self) -> Iterator[pd.DataFrame]:
        """Nguồn một tệp trả một bảng. BTS có thể đọc lần lượt từng tháng."""
        yield self.nap()

    @property
    def so_dong(self) -> int:
        """Trả về số dòng đã nạp."""
        return len(self._du_lieu)

    def __len__(self) -> int:
        return self.so_dong

    def __repr__(self) -> str:
        ten_lop = type(self).__name__
        duong_dan = str(self.duong_dan)
        return f"{ten_lop}(duong_dan={duong_dan!r}, so_dong={self.so_dong})"

    @staticmethod
    def kiem_tra_cot(df: pd.DataFrame, cot_bat_buoc: list[str]) -> None:
        """Báo lỗi nếu bảng thiếu cột bắt buộc."""
        cot_thieu = []
        for cot in cot_bat_buoc:
            if cot not in df.columns:
                cot_thieu.append(cot)

        if cot_thieu:
            raise ThieuCotError(f"Dữ liệu thiếu cột: {', '.join(cot_thieu)}")
