#Lớp ngoại lệ gốc, dùng chung cho toàn bộ dự án

from abc import ABC, abstractmethod

#ngoại lệ chung cho toàn bộ prj, DuAnError kế thừa lớp Exception có sẵn của pythonư
#4 class đầu để xử lí các expcetion của project
class DuAnError(Exception):
    """Ngoại lệ cơ sở của dự án."""

#kế thừa ngoại lệ chung để xử lí lỗi cấu hình:
class CauHinhError(DuAnError):
    """ngoại lệ khi cấu hình dự án không hợp lệ"""


#data expcetions
class TepDuLieuError(DuAnError):
    """Ngoại lệ khi xảy ra lỗi đọc dữ liệu"""

class ThieuCotError(TepDuLieuError):
    """Ngoại lệ khi data thiếu cột cần thiết"""


#Dựng lớp cơ sở trừu trượng 
class NguonDuLieu(ABC):
    """Lớp cơ sở trừu trượng cho các nguồn dữ liệu"""
    @abstractmethod
    def doc_du_lieu(self):
        """Đọc dữ liệu và trả về kết quả"""
        raise NotImplementedError