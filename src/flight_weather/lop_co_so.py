"""  
Trong dự án này chúng ta có 2 nguồn dữ liệu độc lập:
+bts: lưu trữ dữ liệu của các chuyến bay
+iem: dữ liệu quan trắc thời tiết tại JFK, dưới dạng csv

vì đây là 2 dữ liệu có cấu trúc khác nhau, nhưng chúng đều phải thực hiện 1 công việc chung
là đọc dữ liệu và trả về một pandas dataframe

vậy nên ta thiết kế 1 lớp cơ sở trừu tượng để định nghĩa cách các nguồn dữ liệu hoạt động

lop_co_so.py: định nghĩa giao diện chung, quy tắc chung và ngoại lệ
nap.pyL triển khai các lớp dùng để đọc bts và iem 


"""


from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


# ============================================================
# PART 1 - CUSTOM EXCEPTIONS
# ============================================================

class LoiDuAn(Exception):
    """Base exception for project-related errors."""


class ThieuCotError(LoiDuAn):
    """Raised when required DataFrame columns are missing."""


class TepDuLieuError(LoiDuAn):
    """Raised when a data source or file is invalid."""


class CauHinhError(LoiDuAn):
    """Raised when project configuration is invalid."""


# ============================================================
# PART 2 - ABSTRACT BASE CLASS
# ============================================================

class NguonDuLieu(ABC):
    """Abstract base class for project data sources."""

    def __init__(self, duong_dan: str | Path) -> None:
        """Initialize a data source.

        Tham so:
            duong_dan: File or directory containing source data.

        Ngoai le:
            TepDuLieuError: When the supplied path is invalid.
        """
        if (
            not isinstance(duong_dan, (str, Path))
            or not str(duong_dan).strip()
        ):
            raise TepDuLieuError("Invalid data source path.")

        self._duong_dan = Path(duong_dan).expanduser().resolve()

    @property
    def duong_dan(self) -> Path:
        """Return the configured data source path."""
        return self._duong_dan

    @abstractmethod
    def doc_du_lieu(self) -> pd.DataFrame:
        """Read data and return a Pandas DataFrame.

        Tra ve:
            DataFrame containing the source data.
        """
        pass

    @staticmethod
    def kiem_tra_cot(
        df: pd.DataFrame,
        cot_bat_buoc: list[str],
    ) -> None:
        """Check whether required columns exist.

        Tham so:
            df: DataFrame to validate.
            cot_bat_buoc: List of required column names.

        Ngoai le:
            LoiDuAn: When input is not a DataFrame.
            ThieuCotError: When required columns are missing.
        """
        if not isinstance(df, pd.DataFrame):
            raise LoiDuAn("Input must be a Pandas DataFrame.")

        cot_thieu = [
            cot
            for cot in cot_bat_buoc
            if cot not in df.columns
        ]

        if cot_thieu:
            raise ThieuCotError(
                f"Missing required columns: {cot_thieu}"
            )

    def __repr__(self) -> str:
        """Return a readable representation of the source."""
        return (
            f"{type(self).__name__}"
            f"(duong_dan={str(self.duong_dan)!r})"
        )

    def __eq__(self, other: object) -> bool:
        """Compare source type and configured path."""
        return (
            isinstance(other, NguonDuLieu)
            and type(self) is type(other)
            and self.duong_dan == other.duong_dan
        )
