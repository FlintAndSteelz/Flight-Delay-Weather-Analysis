"""Giao diện nguồn dữ liệu và hệ thống ngoại lệ dùng chung."""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


class DuAnError(Exception):
    """Lỗi cơ sở của dự án.

    Tham so:
        args: mô tả bước xử lý gặp sự cố.
    Tra ve:
        Ngoại lệ DuAnError chứa thông báo cho người dùng.
    Ngoai le:
        Không phát sinh thêm ngoại lệ khi khởi tạo.
    """


class CauHinhError(DuAnError):
    """Cấu hình thiếu, sai miền hoặc có đường dẫn không an toàn.

    Tham so:
        args: khóa hoặc giá trị YAML không hợp lệ.
    Tra ve:
        Ngoại lệ CauHinhError chứa thông báo cho người dùng.
    Ngoai le:
        Không phát sinh thêm ngoại lệ khi khởi tạo.
    """


class DuLieuError(DuAnError):
    """Bảng rỗng hoặc không có dữ liệu hợp lệ.

    Tham so:
        args: mô tả điều kiện dữ liệu chưa đạt.
    Tra ve:
        Ngoại lệ DuLieuError chứa thông báo cho người dùng.
    Ngoai le:
        Không phát sinh thêm ngoại lệ khi khởi tạo.
    """


class TepDuLieuError(DuLieuError):
    """Không thể đọc tệp đầu vào.

    Tham so:
        args: tên tệp và nguyên nhân không đọc được.
    Tra ve:
        Ngoại lệ TepDuLieuError chứa thông báo cho người dùng.
    Ngoai le:
        Không phát sinh thêm ngoại lệ khi khởi tạo.
    """


class ThieuCotError(DuLieuError):
    """Thiếu cột bắt buộc của nguồn hoặc bảng kết quả.

    Tham so:
        args: tên bảng và danh sách cột thiếu.
    Tra ve:
        Ngoại lệ ThieuCotError chứa thông báo cho người dùng.
    Ngoai le:
        Không phát sinh thêm ngoại lệ khi khởi tạo.
    """


def _kiem_tra_cot(df: pd.DataFrame, cot: list[str], ten: str = "Bảng") -> None:
    thieu = sorted(set(cot) - set(df.columns))
    if thieu:
        raise ThieuCotError(f"{ten} thiếu cột {', '.join(thieu)}")


class NguonDuLieu(ABC):
    """Giao diện đọc bảng và theo dõi quy mô từng nguồn.

    Tham so:
        duong_dan: tệp hoặc thư mục nguồn.
    Tra ve:
        Đối tượng do lớp con triển khai.
    Ngoai le:
        TepDuLieuError: nguồn không đọc được khi nạp.
    """

    def __init__(self, duong_dan: str | Path) -> None:
        self.duong_dan = Path(duong_dan)
        self._so_dong = 0

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Đọc một nguồn vào bộ nhớ.

        Tham so:
            Không có.
        Tra ve:
            Bảng thô.
        Ngoai le:
            TepDuLieuError: tệp rỗng hoặc sai định dạng.
        """

    def __len__(self) -> int:
        return self._so_dong

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.duong_dan.name!r}, so_dong={len(self)})"
