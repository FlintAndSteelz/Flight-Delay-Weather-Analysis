# -*- coding: utf-8 -*-
"""SỔ TAY BẢO VỆ CODE — đọc trực tiếp hoặc tra cứu bằng Python.

Đây là tài liệu có thể chạy để tra cứu, không phải bản thay thế chay.py.
Chỉ import thư viện chuẩn, không đọc dữ liệu bay và không chạy pipeline.
Các ví dụ phân tích được chụp trước khi gộp bảng. Xem tai_lieu/tu_dien_du_lieu.md để tra tên bảng mới.
Mỗi mục có code gốc chụp tại thời điểm tạo; --kiem-tra phát hiện source đổi.

Chạy từ gốc dự án:
  python tai_lieu/SO_TAY_BAO_VE_CODE.py --phan-cong
  python tai_lieu/SO_TAY_BAO_VE_CODE.py --nguoi Tri
  python tai_lieu/SO_TAY_BAO_VE_CODE.py --tim BoLamSach.ghep --code
  python tai_lieu/SO_TAY_BAO_VE_CODE.py --tim PhanTichJFK._doi_chieu
  python tai_lieu/SO_TAY_BAO_VE_CODE.py --tim BoBieuDo._ve_ghep.cot --code
  python tai_lieu/SO_TAY_BAO_VE_CODE.py --kiem-tra

Tên Duy/Tri/Quy là PHÂN CÔNG HỌC VÀ TRẢ LỜI ĐỀ XUẤT, không xác nhận
ai đã viết code hay số commit. Mọi người vẫn học luồng chung.
'Nếu thiếu' mô tả việc bỏ chức năng và điều chỉnh lời gọi tương ứng;
xóa định nghĩa nhưng giữ import/lời gọi thường gây ImportError,
NameError hoặc AttributeError trước khi thấy ảnh hưởng nghiệp vụ.
'__init__ trả None' khác với 'gọi tên lớp tạo đối tượng'.
Helper sửa DataFrame tại chỗ có thể trả None nhưng vẫn tạo ra kết quả.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import sys
import unicodedata
from pathlib import Path

PHAN_CONG = "# Phân công học code để bảo vệ — nhóm 26\n\nĐây là phân công học sâu và thực hành đề xuất, không phải xác nhận người đã viết\ntừng phần hoặc lịch sử commit. Tên theo PHAN_CONG.md hiện tại. Chia tới phương thức\nvì phan_tich.py và bieu_do.py dài hơn nhiều so với các mô-đun còn lại.\n\n| Thành viên | Phần học sâu, chịu trách nhiệm giải thích và thao tác |\n|---|---|\n| Vũ Khánh Duy — 25280004 | Toàn bộ chay.py, lop_co_so.py, cau_hinh.py, nap.py và __init__.py; trong BoBieuDo: _ve_ghep cùng ba hàm lồng, _bo_sung, ve; hàm ve_bieu_do. Nắm rõ cách chọn giai đoạn, I/O, xử lý lỗi và cách truyền hàm để dựng hình ghép/hình đơn. |\n| Trương Đình Trí — 25280048 | Toàn bộ lam_sach.py; trong phan_tich.py: _phan_tram, _khoang, BoTongHop và wrapper tong_hop; PhanTichJFK.__init__, _thoi_gian, _thoi_tiet, _them, _nhom, _tong_quan. Trong BoBieuDo: __init__, _mau_cot, _khung, _luu, _cot, _duong, _so_sanh, _ma_tran, _ngang, _co_cau, _so_dep, _thoi_tiet_thang, _gio_tung_gio, _hang_cung_lich. |\n| Doãn Trọng Quý — 25280122 | Trong PhanTichJFK: _doi_chieu, _hang_va_tuyen, _nguyen_nhan, _van_hanh, _su_kien, _theo_gio, tao_bang, tra_loi; wrapper tra_loi_cau_hoi. Trong BoBieuDo: _tong_quan_bat_loi cùng hàm lồng ngang, _doi_chieu_cung_lich, _thoi_tiet_tung_hang, _chenh_theo_gio, _quanh_moc_gio, _truoc_trong_sau. |\n\nKhối lượng tham khảo (dòng không trống, không comment/docstring; mỗi dòng chỉ đếm\nmột lần ở định nghĩa cụ thể nhất): Duy **786**, Trí **786**, Quý **769**.\nSố dòng chỉ là một chỉ báo; độ khó của làm sạch/ghép và đối chiếu cao hơn phần\nkhai báo bố cục hình. Phân công xen kẽ phần tính và phần dựng hình để chia cả hai.\nCác khai báo lớp chung PhanTichJFK/BoBieuDo được học chung, không cộng vào phần riêng.\nQuý có ít tên hàm hơn nhưng nhiều hàm dài và công thức đối chiếu; không chia chỉ\ntheo số tên hàm. Cả ba có một bài thực hành và cùng số lượt hỏi/đáp/thao tác.\n\n## Các điểm nối phải dạy chéo\n\n- Duy → Trí: _nguon(...).nap() trả DataFrame đã chọn cột/lọc JFK nhưng chưa làm sạch sâu.\n  Trí giải thích lại vì sao bước sau vẫn cần xu_ly.\n- Trí → Quý: bảng ghép giữ số dòng BTS; tre có thể NA; du_so_do quyết định mẫu so sánh\n  thời tiết. Quý tự tính lại một nhóm bằng tay trên dữ liệu mẫu.\n- Quý → Duy: tao_bang trả dict bảng, không ghi tệp; tra_loi trả dict chỉ số.\n  Duy chỉ ra nơi xuất CSV/JSON và nơi gọi từng helper trong hình ghép.\n- Cả ba: hiểu PhanTichJFK/BoBieuDo là lớp chứa trạng thái; học từng phương thức là\n  phân công ôn tập, không tách lớp thành ba bản source khi chạy.\n\n## Những gì cả ba phải tự làm được\n\n1. Chỉ luồng gọi: __main__ → _main → CauHinh → QuyTrinh.chay → _nap → _lam_sach\n   → _phan_tich → _bieu_do. Khi chạy bieu-do riêng, pt=None nên tự phân tích lại.\n2. Nói chính xác đầu ra: nap/xu_ly/ghep/tong_hop trả DataFrame;\n   tao_bang trả dict[str, DataFrame]; tra_loi trả dict; ve trả list[Path];\n   QuyTrinh.chay và các bước của nó trả None nhưng ghi tệp/thay trạng thái.\n3. Chỉ ra mẫu số: trễ / chuyến không hủy có số phút; hủy / tổng lịch bay.\n   Ví dụ bốn chuyến: [4,25,55] phút của ba chuyến không hủy và một chuyến hủy:\n   tỷ lệ trễ ngưỡng 15 là 2/3, tỷ lệ hủy là 1/4, phút TB là 84/3=28.\n4. Giải thích merge_asof, backward, tolerance, UTC, 2400, mưa T, thiếu M,\n   vì sao không điền thiếu bằng 0 và vì sao giữ chuyến không khớp thời tiết.\n5. Giải thích self, __init__, super, ABC/abstractmethod, property, staticmethod,\n   __getitem__/__len__/__repr__, wrapper, exception và bound method.\n6. Tìm một hàm bằng Ctrl+F trong SO_TAY_BAO_VE_CODE.py, lần theo bên gọi/bên được gọi,\n   nói rõ khác biệt giữa kết quả return, sửa dữ liệu tại chỗ và ghi tệp.\n\n## Thực hành ngang nhau trước buổi bảo vệ\n\nMỗi người thực hiện đủ ba vai: người thao tác, người đóng vai thầy hỏi, người đối chiếu\nsource/test. Đổi vai sau mỗi lượt. Mỗi lượt chọn ngẫu nhiên một câu ở phần của người khác;\nngười phụ trách chỉ giải thích sau khi người đang thao tác đã tự trả lời.\n\n- Duy chuẩn bị một thao tác lỗi đường dẫn/thiếu cột và một lần chạy từng giai đoạn;\n  chỉ ra mã thoát, log và tệp mỗi bước. Tìm test_nap_du_lieu_quy_trinh_doc_lap.\n- Trí chuẩn bị một ví dụ 2400, một mưa vết T và một phép ghép đúng biên 60 phút;\n  giải thích bằng test_lam_sach.py và test_tong_hop_dung_nguong.\n- Quý chuẩn bị phép tính nền cùng lịch, thay tre_phut từ 15 sang 30 trong cấu hình\n  thử nghiệm, giải thích bảng/hình nào thay đổi; tìm test_tra_loi_cau_hoi_doi_nguong_yaml\n  và test_ve_bieu_do_doi_chieu_va_su_kien.\n\nCác thao tác thay dữ liệu/YAML nên làm trên bản sao hoặc cấu hình thử nghiệm và chạy\nlại tat-ca khi muốn đầu ra đồng bộ. Chạy toàn bộ trên dữ liệu thật có thể mất vài phút.\nTests dùng dữ liệu mẫu, không cần mạng. Không học thuộc kết quả mẫu thành kết quả dữ liệu thật.\n\n## Lệnh ôn tập (đứng tại gốc dự án)\n\n```powershell\n.\\.venv\\Scripts\\python.exe tai_lieu/SO_TAY_BAO_VE_CODE.py --phan-cong\n.\\.venv\\Scripts\\python.exe tai_lieu/SO_TAY_BAO_VE_CODE.py --nguoi Duy\n.\\.venv\\Scripts\\python.exe tai_lieu/SO_TAY_BAO_VE_CODE.py --nguoi Tri\n.\\.venv\\Scripts\\python.exe tai_lieu/SO_TAY_BAO_VE_CODE.py --nguoi Quy\n.\\.venv\\Scripts\\python.exe tai_lieu/SO_TAY_BAO_VE_CODE.py --tim BoLamSach.ghep --code\n.\\.venv\\Scripts\\python.exe tai_lieu/SO_TAY_BAO_VE_CODE.py --kiem-tra\n.\\.venv\\Scripts\\python.exe -m pytest -q\n.\\.venv\\Scripts\\python.exe chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml\n```\n\nSổ tay có **104 mục hàm/lớp**, gồm helper private, dunder và hàm lồng của source\nchạy chính (chay.py và src/flight_weather), kèm source gốc từng mục. __init__.py chỉ\nxuất sáu API, không có định nghĩa hàm/lớp riêng. Không bao gồm giải thích từng cell\nnotebook khảo sát hay từng hàm test; các tệp đó dùng làm ví dụ đối chiếu.\n\n## Câu dễ trả lời sai\n\n- Dự án hiện tính thống kê mô tả, không có lớp huấn luyện mô hình ML.\n- __init__ trả None; gọi CauHinh(...) tạo đối tượng. _ma/_bts/_iem trả None nhưng sửa\n  bảng đang xử lý; không được nói không có tác dụng vì không có return.\n- Private theo quy ước dấu '_' vẫn được gọi trong Python; không phải cơ chế khóa truy cập.\n- Wrapper công khai dùng CauHinh() mặc định; pipeline dùng đối tượng ch đọc từ --cau-hinh.\n- Bỏ __repr__ chỉ làm log kém rõ, không tự làm sai dữ liệu; không nói mọi hàm đều bắt buộc\n  về mặt toán học. Xóa định nghĩa nhưng giữ import/lời gọi sẽ lỗi trước khi xét nghiệp vụ.\n- So sánh cùng lịch là đối chiếu mô tả theo năm-tháng và giờ, không phải hồi quy hay chứng\n  minh thời tiết gây trễ. Cột nguyên nhân BTS nói về phân bổ trễ khi đến.\n- Cache tao_bang có thể cũ nếu sửa self.df sau khi tính; kiểm tra audit hiện chỉ đối chiếu\n  phạm vi và số dòng, không đủ phát hiện mọi thay đổi cấu hình hoặc nội dung.\n\n## Trả lời nhanh về cú pháp, lớp và hàm thư viện đang dùng\n\n| Thầy chỉ vào | Câu trả lời bám đúng code |\n|---|---|\n| self, __init__, super() | self là đối tượng đang nhận lời gọi; __init__ gán trạng thái sau khi đối tượng được tạo và trả None; super().__init__ dùng khởi tạo lớp cha để có đường dẫn/bộ đếm chung. |\n| ABC, abstractmethod | NguonDuLieu khai báo hợp đồng nap; không tạo trực tiếp lớp còn phương thức trừu tượng. NguonBTS và NguonIEM triển khai cách đọc khác nhau. Bỏ ràng buộc không tự đổi dữ liệu, nhưng mất kiểm tra hợp đồng. |\n| property, staticmethod | property cho phép ch.san_bay tính giá trị khi đọc thuộc tính; staticmethod như _gan_gia_tri/_so_dep không cần self. Decorator thể hiện cách gọi và phụ thuộc, không phải thuật toán tăng độ chính xác. |\n| bound method, ham(*args) | self._nap là hàm đã gắn với đối tượng, chưa chạy; self._nap() mới chạy. _ve_ghep giữ hàm và tuple đối số, rồi *args bung tuple khi gọi. |\n| __getitem__, __len__, __repr__ | Lần lượt hỗ trợ ch[ten], len(nguon), repr(nguon)/log %r. Thiếu __repr__ vẫn có biểu diễn mặc định; thiếu hai phương thức kia khiến cú pháp đang dùng không còn hoạt động. |\n| pd.DataFrame / pd.Series | DataFrame là bảng nhiều cột; Series là một cột có index. Dự án dùng pandas để đọc CSV, chuẩn hóa và tổng hợp theo cột; bỏ pandas cần thay phần lớn xử lý bảng. |\n| pd.to_numeric / to_datetime | Chuyển chuỗi sang số/ngày; errors='coerce' chuyển giá trị không đọc được thành NA/NaT để đánh dấu và xử lý tiếp. Không có nghĩa giá trị sai trở thành 0. |\n| groupby.agg / transform | agg thu mỗi nhóm thành dòng kết quả; transform trả Series cùng chiều dài bảng để gắn tổng/tải giờ lên từng chuyến. Nhầm hai cách có thể làm sai số dòng/index. |\n| pd.cut / Categorical | Chia số thành mức theo ngưỡng và giữ thứ tự nhóm; right=False dùng biên trái đóng. Thiếu bước này thì các bảng muc_* không có khóa nhóm. |\n| pd.merge_asof | Trả bảng ghép theo thời điểm gần nhất đáp ứng cùng trạm, backward và tolerance. Chọn vì giờ quan trắc không bằng chính xác giờ chuyến; không phải nối mọi bản tin vào từng chuyến. |\n| np.select / where / isfinite | Lần lượt chọn nhãn theo điều kiện có ưu tiên, giữ/mask giá trị theo điều kiện, nhận diện số hữu hạn. Kết quả vẫn cần quy tắc riêng cho dữ liệu thiếu. |\n| Path / ZipFile | Path biểu diễn và thao tác đường dẫn; ZipFile mở thành viên CSV trong ZIP bằng context manager. Path không tự tạo tệp khi khởi tạo; with giúp đóng ZIP/CSV khi xong hoặc có lỗi. |\n| Figure / Axes / SubFigure | Figure là toàn hình, Axes là vùng tọa độ vẽ, SubFigure chứa một phần bố cục ghép. Chọn giao diện Figure trực tiếp để xuất PNG mà không mở cửa sổ; savefig ghi tệp, không tính chỉ tiêu chuyến bay. |\n| yaml.safe_load / json.dumps | safe_load đọc cấu hình thành cấu trúc Python; dumps chuyển cấu trúc Python sang chuỗi JSON. _ghi_json mới ghi chuỗi ra tệp; allow_nan=False yêu cầu số JSON hợp lệ. |\n| __all__, wrapper | __all__ trong gói liệt kê sáu tên API cho import *, không khóa các tên private. Wrapper gọi các lớp với cấu hình mặc định; tách API ngắn khỏi cách điều phối dùng YAML riêng. |\n| copy, attrs, cache | xu_ly tạo bản sao để giữ nguồn; attrs chứa audit trong RAM nhưng không đi theo CSV; self.bang là cache nên sửa df sau khi tạo bảng có thể làm cache cũ. Ba khái niệm này phục vụ ba mục đích khác nhau. |\n"

DAU_VET_SOURCE = {'chay.py': '64895c4ca09081fac27cc6559767781104480f4973d9f9340e5a73cb1d617a19',
 'src/flight_weather/__init__.py': '556eebb95ad88d295f7e31592af2c054091ca18a5a47725fef97c8102a296c1b',
 'src/flight_weather/bieu_do.py': '4f87802ef0879be50b6ed674197198efc88ecd02e0abe2c5ad14cee0c8ad40c2',
 'src/flight_weather/cau_hinh.py': 'e295add214b8766232a93efc65210b8c45c5c2d6d441dd75eafdb67d0f8ada01',
 'src/flight_weather/lam_sach.py': '25b1a6167ed6e95ea4e61891ae80b0c367a4f21b1fa2ee6ddfd9801193286ecb',
 'src/flight_weather/lop_co_so.py': '08e01316e8e86e9841ae2b5f9603de696b5a901c760e47461ca6bce74d474a77',
 'src/flight_weather/nap.py': 'a3986e8227cb1eeca85393f93be7d0f6045f4e25f49ba5a5e15d2108b0b67f16',
 'src/flight_weather/phan_tich.py': 'd8c89099361d9d057528de233165733294c4213085d840ec7b212383fcbe9fd0'}

SO_TAY = {}

# ========================================================================================
# chay._ghi_json | Duy | chay.py:22
SO_TAY['chay._ghi_json'] = {'tep': 'chay.py',
 'dong': 22,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Tạo thư mục cha và ghi JSON UTF-8 có dấu, thụt lề.',
 'dau_vao': 'tep: Path; du_lieu: cấu trúc JSON-serializable.',
 'dau_ra': 'None; tạo/ghi đè tệp JSON.',
 'tai_sao_chon': 'ensure_ascii=False giữ tiếng Việt; allow_nan=False từ chối NaN/Infinity không hợp lệ '
                 'theo JSON chuẩn.',
 'neu_thieu': 'Không có kiem_ke.json/tom_tat.json qua pipeline; bỏ allow_nan=False có thể xuất JSON chứa '
              'số không chuẩn.',
 'diem_can_nho': 'Hàm này ghi trực tiếp, khác _ghi_csv có tệp tạm.'}
SO_TAY['chay._ghi_json']["source"] = r'''
def _ghi_json(tep, du_lieu):
    tep.parent.mkdir(parents=True, exist_ok=True)
    tep.write_text(
        json.dumps(du_lieu, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8"
    )
'''

# ========================================================================================
# chay._ghi_csv | Duy | chay.py:29
SO_TAY['chay._ghi_csv'] = {'tep': 'chay.py',
 'dong': 29,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Ghi DataFrame vào .csv.tmp rồi replace đích.',
 'dau_vao': 'tep: Path; bang: DataFrame.',
 'dau_ra': 'None; tạo/ghi đè CSV, không ghi index.',
 'tai_sao_chon': 'Tệp tạm giảm nguy cơ để lại CSV đích đang ghi dở; utf-8-sig giúp mở tiếng Việt trong '
                 'Excel.',
 'neu_thieu': 'Các bước không có bảng trung gian/kết quả trên đĩa; ghi thẳng có thể để lại tệp dở nếu bị '
              'ngắt.',
 'diem_can_nho': 'Không khẳng định mọi hệ tệp đều bảo đảm giao dịch tuyệt đối.'}
SO_TAY['chay._ghi_csv']["source"] = r'''
def _ghi_csv(tep, bang):
    tep.parent.mkdir(parents=True, exist_ok=True)
    tam = tep.with_suffix(".csv.tmp")
    bang.to_csv(tam, index=False, encoding="utf-8-sig")
    tam.replace(tep)
'''

# ========================================================================================
# chay.QuyTrinh | Duy | chay.py:36
SO_TAY['chay.QuyTrinh'] = {'tep': 'chay.py',
 'dong': 36,
 'loai': 'lop',
 'nguoi': 'Duy',
 'tac_dung': 'Điều phối bốn giai đoạn, quản lý tệp trung gian, log và đầu ra.',
 'dau_vao': 'CauHinh đã kiểm tra.',
 'dau_ra': 'Đối tượng có chay(giai_doan); kết quả chính là tệp, không phải return DataFrame.',
 'tai_sao_chon': 'Tách I/O và thứ tự chạy khỏi lớp làm sạch/phân tích/vẽ.',
 'neu_thieu': 'Mất cơ chế chạy toàn bộ hoặc từng bước từ CLI hiện tại.',
 'diem_can_nho': ''}
SO_TAY['chay.QuyTrinh']["source"] = r'''
class QuyTrinh:
    """Điều phối giai đoạn, ghi nhật ký và quản lý đầu ra trung gian.

    Tham so:
        cau_hinh: cấu hình đã kiểm tra.
    Tra ve:
        Bộ điều phối cho một lần chạy.
    Ngoai le:
        TepDuLieuError: thiếu đầu vào ở bước được chọn.
    """
'''

# ========================================================================================
# chay.QuyTrinh.__init__ | Duy | chay.py:47
SO_TAY['chay.QuyTrinh.__init__'] = {'tep': 'chay.py',
 'dong': 47,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Lưu cấu hình, alias hàm đường dẫn, mốc thời gian và trạng thái phân tích/danh sách bảng.',
 'dau_vao': 'cau_hinh.',
 'dau_ra': 'None; ch, path (bound method), bat_dau, pt=None, ds_bang=[].',
 'tai_sao_chon': 'Giữ trạng thái một lần chạy để chia sẻ đối tượng phân tích và ghi metadata.',
 'neu_thieu': "Các giai đoạn thiếu trạng thái; self.path hiện là hàm được gọi như self.path('bts'), không "
              'phải Path cố định.',
 'diem_can_nho': ''}
SO_TAY['chay.QuyTrinh.__init__']["source"] = r'''
def __init__(self, cau_hinh: CauHinh) -> None:
    self.ch = cau_hinh
    self.path = cau_hinh.duong_dan
    self.bat_dau = perf_counter()
    self.pt = None
    self.ds_bang = []
'''

# ========================================================================================
# chay.QuyTrinh._nap | Duy | chay.py:54
SO_TAY['chay.QuyTrinh._nap'] = {'tep': 'chay.py',
 'dong': 54,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Lặp BTS/IEM, factory chọn nguồn, nạp và kiểm tra cột rồi ghi hai CSV trung gian.',
 'dau_vao': 'Nguồn theo YAML.',
 'dau_ra': 'None; data/interim/bts.csv và iem.csv theo đường dẫn mặc định; log số dòng.',
 'tai_sao_chon': 'Cho phép nạp một lần rồi chạy lại bước sau từ trung gian.',
 'neu_thieu': 'Bước làm sạch không có đầu vào CSV nếu chưa có sẵn; chạy riêng bước sau với trung gian cũ '
              'vẫn có thể chạy nhưng không cập nhật nguồn.',
 'diem_can_nho': "'Giữ dữ liệu thô' ở log nghĩa chưa làm sạch sâu; dữ liệu đã được chọn cột và lọc sớm JFK "
                 'ở bộ đọc.'}
SO_TAY['chay.QuyTrinh._nap']["source"] = r'''
def _nap(self):
    for ten in ("bts", "iem"):
        nguon = _nguon(self.path(ten), self.ch)
        bang = nguon.nap()
        _kiem_tra_cot(bang, self.ch[ten]["bat_buoc"], str(self.path(ten)))
        _ghi_csv(self.path("tam_" + ten), bang)
        logging.info(
            "%r vào=%d ra=%d loại=0, giữ dữ liệu thô", nguon, len(nguon), len(bang)
        )
'''

# ========================================================================================
# chay.QuyTrinh._doc | Duy | chay.py:64
SO_TAY['chay.QuyTrinh._doc'] = {'tep': 'chay.py',
 'dong': 64,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Kiểm tra tồn tại và đọc CSV trung gian, thông báo cần chạy giai đoạn trước nếu thiếu.',
 'dau_vao': 'ten: khóa đường dẫn; buoc: tên giai đoạn hướng dẫn.',
 'dau_ra': 'DataFrame; TepDuLieuError khi thiếu/không đọc được.',
 'tai_sao_chon': 'Một điểm xử lý lỗi đọc trung gian, hỗ trợ chạy độc lập từng bước.',
 'neu_thieu': 'Các bước không đọc được đầu vào qua giao diện hiện tại; đọc CSV không tự phục hồi '
              'attrs/dtype thời gian.',
 'diem_can_nho': ''}
SO_TAY['chay.QuyTrinh._doc']["source"] = r'''
def _doc(self, ten, buoc):
    tep = self.path(ten)
    if not tep.is_file():
        raise TepDuLieuError(f"Thiếu {tep}, cần chạy --giai-doan {buoc}")
    try:
        return pd.read_csv(tep, low_memory=False)
    except (OSError, ValueError) as exc:
        raise TepDuLieuError(f"Không đọc được {tep}: {exc}") from exc
'''

# ========================================================================================
# chay.QuyTrinh._lam_sach | Duy | chay.py:73
SO_TAY['chay.QuyTrinh._lam_sach'] = {'tep': 'chay.py',
 'dong': 73,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Đọc hai CSV, làm sạch từng nguồn, lấy bộ đếm, ghép và ghi bảng hợp nhất cùng audit JSON.',
 'dau_vao': 'Hai CSV trung gian và CauHinh.',
 'dau_ra': 'None; data/processed/chuyen_bay_thoi_tiet.csv và data/interim/kiem_ke.json mặc định.',
 'tai_sao_chon': 'Audit riêng bảo toàn thống kê vì CSV không mang DataFrame.attrs; log phân biệt dòng '
                 'thiếu khóa/ngoài phạm vi.',
 'neu_thieu': 'Bước phân tích không có bảng ghép mới; bước vẽ cần audit nên không thể chỉ đưa một CSV ghép '
              'tùy ý vào mà bỏ kiểm kê.',
 'diem_can_nho': ''}
SO_TAY['chay.QuyTrinh._lam_sach']["source"] = r'''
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
'''

# ========================================================================================
# chay.QuyTrinh._phan_tich | Duy | chay.py:114
SO_TAY['chay.QuyTrinh._phan_tich'] = {'tep': 'chay.py',
 'dong': 114,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Đọc bảng ghép, tạo PhanTichJFK, lập bảng, làm tròn bản sao khi xuất và lưu danh sách tệp.',
 'dau_vao': 'CSV hợp nhất.',
 'dau_ra': 'None; self.pt, các CSV trong ket_qua/bang và self.ds_bang.',
 'tai_sao_chon': "Chỉ làm tròn bản sao xuất ra, giữ bảng trong bộ nhớ cho vẽ/tính; mỗi tên chứa '/' tạo "
                 'thư mục con khi ghi.',
 'neu_thieu': 'Không có CSV kết quả và đối tượng pt; _bieu_do có cơ chế gọi lại _phan_tich nếu pt=None.',
 'diem_can_nho': ''}
SO_TAY['chay.QuyTrinh._phan_tich']["source"] = r'''
def _phan_tich(self):
    tep = self.path("hop_nhat")
    try:
        self.pt = PhanTichJFK(self._doc("hop_nhat", "lam-sach"), self.ch)
        bang = self.pt.tao_bang()
    except DuLieuError as exc:
        raise DuLieuError(f"{tep}: {exc}") from exc
    for ten, t in bang.items():
        path = self.path("bang") / (ten + ".csv")
        xuat = t.copy()
        for cot in t.select_dtypes(include="floating"):
            xuat[cot] = t[cot].round(3)
        _ghi_csv(path, xuat)
        self.ds_bang.append(path.relative_to(self.ch.goc).as_posix())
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
'''

# ========================================================================================
# chay.QuyTrinh._bieu_do | Duy | chay.py:139
SO_TAY['chay.QuyTrinh._bieu_do'] = {'tep': 'chay.py',
 'dong': 139,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Bảo đảm có pt, đọc audit, đối chiếu phạm vi/số dòng, xuất PNG và JSON tóm tắt.',
 'dau_vao': 'self.pt hoặc CSV hợp nhất; kiem_ke.json; cấu hình.',
 'dau_ra': 'None; PNG trong ket_qua/hinh và ket_qua/tom_tat.json theo mặc định.',
 'tai_sao_chon': 'BoBieuDo nhận chính đối tượng phân tích đã tạo để thống nhất bảng/hình; summary thêm '
                 'seed, Python, thời gian chạy.',
 'neu_thieu': 'Không có hình và tóm tắt mới; bảng CSV vẫn có thể đã xuất từ bước phân tích.',
 'diem_can_nho': 'Kiểm tra audit chỉ so pham_vi và so_dong_sach, chưa so toàn nội dung/ngưỡng/cấu hình. '
                 'Sau thay nguồn hoặc YAML nên chạy tat-ca; không khẳng định kiểm tra này bắt được mọi dữ '
                 'liệu cũ.'}
SO_TAY['chay.QuyTrinh._bieu_do']["source"] = r'''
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
'''

# ========================================================================================
# chay.QuyTrinh.chay | Duy | chay.py:170
SO_TAY['chay.QuyTrinh.chay'] = {'tep': 'chay.py',
 'dong': 170,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Ánh xạ tên giai đoạn sang bound method và gọi lần lượt, ghi log/in thông báo hoàn tất.',
 'dau_vao': 'giai_doan: nap, lam-sach, phan-tich, bieu-do hoặc tat-ca từ argparse.',
 'dau_ra': 'None; tác dụng phụ chạy bước được chọn.',
 'tai_sao_chon': 'Dict giữ thứ tự chèn nên tat-ca chạy đúng nap→lam-sach→phan-tich→bieu-do; buoc[ten]() '
                 'mới gọi hàm.',
 'neu_thieu': 'CLI không có điểm điều phối; đổi thứ tự có thể đọc tệp chưa có hoặc kết quả cũ.',
 'diem_can_nho': 'Không có ngoặc ở self._nap khi tạo dict: lưu hàm để gọi sau, không chạy ngay.'}
SO_TAY['chay.QuyTrinh.chay']["source"] = r'''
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
'''

# ========================================================================================
# chay._main | Duy | chay.py:193
SO_TAY['chay._main'] = {'tep': 'chay.py',
 'dong': 193,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Parse CLI, đọc cấu hình, thiết lập log/seed, chạy quy trình và chuyển lỗi thành mã thoát.',
 'dau_vao': 'sys.argv: --giai-doan và --cau-hinh.',
 'dau_ra': 'int: 0 thành công, 1 khi exception trong khối try; argparse tự thoát với mã 2 nếu đối số sai.',
 'tai_sao_chon': "argparse giới hạn lựa chọn; if __name__ == '__main__' tránh chạy pipeline khi import; "
                 'SystemExit chuyển return thành exit code.',
 'neu_thieu': 'Chạy chay.py không có quy trình khởi động; bỏ guard có thể chạy ngoài ý muốn khi import.',
 'diem_can_nho': 'random.seed và np.random.seed thiết lập khả năng lặp cho phần ngẫu nhiên; pipeline chính '
                 'dùng toàn bộ dữ liệu, không phải thuật toán huấn luyện ML. perf_counter đo thời gian '
                 'chạy, không phải ngày giờ lịch.'}
SO_TAY['chay._main']["source"] = r'''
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
'''

# ========================================================================================
# bieu_do.BoBieuDo | Duy + Tri + Quy | src/flight_weather/bieu_do.py:33
SO_TAY['bieu_do.BoBieuDo'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 33,
 'loai': 'lop',
 'nguoi': 'Duy + Tri + Quy',
 'tac_dung': 'Nhận đối tượng phân tích và vẽ từ đúng bảng đã tổng hợp, hỗ trợ hình đơn/hình ghép.',
 'dau_vao': 'phan_tich: PhanTichJFK.',
 'dau_ra': 'Đối tượng vẽ; ve() trả danh sách Path PNG.',
 'tai_sao_chon': 'Tách biểu diễn khỏi tính chỉ tiêu; Figure dùng trực tiếp không cần cửa sổ pyplot.',
 'neu_thieu': 'Không xuất được hình qua pipeline hiện tại; bảng CSV vẫn có thể được lập riêng.',
 'diem_can_nho': 'Khối vẽ được chia phương thức cho cả ba người. Màu/định dạng là trình bày, không phải '
                 'thuật toán làm thay đổi tỷ lệ đã tính.'}
SO_TAY['bieu_do.BoBieuDo']["source"] = r'''
class BoBieuDo:
    """Vẽ các kết quả có dữ liệu từ một đối tượng phân tích.

    Tham so:
        phan_tich: bộ phân tích dùng chung với bước lập bảng.
    Tra ve:
        Bộ vẽ dùng Matplotlib, không mở cửa sổ.
    Ngoai le:
        DuLieuError: bảng không hợp lệ khi phân tích.
    """
'''

# ========================================================================================
# bieu_do.BoBieuDo.__init__ | Tri | src/flight_weather/bieu_do.py:44
SO_TAY['bieu_do.BoBieuDo.__init__'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 44,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Lưu đối tượng phân tích, cấu hình màu, ánh xạ nhóm và nhãn ngưỡng trễ; đặt trạng thái khung '
             'ghép.',
 'dau_vao': 'PhanTichJFK có df/ch/a.',
 'dau_ra': 'None; tạo pt, cfg, mau, mau_nhom, _khung_ghep, nhan_tre.',
 'tai_sao_chon': 'Các hàm vẽ dùng cùng màu/nhãn, tránh nhầm nhóm giữa nhiều hình.',
 'neu_thieu': 'Hàm vẽ thiếu cấu hình và trạng thái cần dùng; ve mới tạo thu_muc và tep.',
 'diem_can_nho': ''}
SO_TAY['bieu_do.BoBieuDo.__init__']["source"] = r'''
def __init__(self, phan_tich: PhanTichJFK) -> None:
    self.pt = phan_tich
    self.cfg = phan_tich.ch["bieu_do"]
    self.mau = self.cfg.get("mau", MAU_MAC_DINH)
    self.mau_nhom = {
        "Tham chiếu": self.mau[0], "Bất lợi": self.mau[1],
        "Hãng bay": self.mau[0], "Thời tiết": self.mau[1],
        "Hệ thống hàng không": self.mau[2],
        "Máy bay đến muộn": self.mau[3], "An ninh": self.mau[4],
    }
    self.mau_nhom.update({
        "Dông": self.mau[2], "Mưa": self.mau[0],
        "Sương / mù": self.mau[3], "Tuyết / băng": self.mau[-1],
        "Không ghi nhận hiện tượng": MAU_TRUNG_TINH,
        "Đông": self.mau[0], "Xuân": self.mau[4],
        "Hạ": self.mau[3], "Thu": self.mau[2],
    })
    for cot in ("Reporting_Airline", "Year"):
        for i, v in enumerate(sorted(self.pt.df[cot].dropna().unique())):
            self.mau_nhom[str(v)] = self.mau[i % len(self.mau)]
    self._khung_ghep = None
    self.nhan_tre = f"Trễ từ {self.pt.a['tre_phut']} phút"
'''

# ========================================================================================
# bieu_do.BoBieuDo._mau_cot | Tri | src/flight_weather/bieu_do.py:67
SO_TAY['bieu_do.BoBieuDo._mau_cot'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 67,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Ánh xạ giá trị nhóm sang danh sách màu, có màu luân phiên dự phòng.',
 'dau_vao': 'gia_tri: iterable nhãn.',
 'dau_ra': 'list màu cùng độ dài đầu vào.',
 'tai_sao_chon': 'Giữ màu của nhóm quen thuộc và vẫn vẽ được nhóm chưa đăng ký.',
 'neu_thieu': 'Cần thay logic color trong các biểu đồ; số liệu không thay đổi nếu dùng màu khác.',
 'diem_can_nho': ''}
SO_TAY['bieu_do.BoBieuDo._mau_cot']["source"] = r'''
def _mau_cot(self, gia_tri):
    return [self.mau_nhom.get(str(v), self.mau[i % len(self.mau)])
            for i, v in enumerate(gia_tri)]
'''

# ========================================================================================
# bieu_do.BoBieuDo._khung | Tri | src/flight_weather/bieu_do.py:71
SO_TAY['bieu_do.BoBieuDo._khung'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 71,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Tạo Figure/Axes mới hoặc vẽ vào SubFigure đang chọn; đặt tiêu đề, trục, lưới và chú thích.',
 'dau_vao': 'tieu_de, x, y: chuỗi nhãn; trạng thái _khung_ghep.',
 'dau_ra': 'tuple (fig, ax); ở chế độ ghép đánh dấu _o_co_du_lieu=True.',
 'tai_sao_chon': 'Tái sử dụng cùng helper cho hình đơn và từng ô ghép, định dạng phần trăm theo nhãn y.',
 'neu_thieu': 'Các hàm biểu đồ không có vùng vẽ; bỏ phần chú giải có thể khiến người đọc hiểu sai mẫu số.',
 'diem_can_nho': 'PercentFormatter(100) vì dữ liệu đã nằm trên thang 0..100, không phải 0..1.'}
SO_TAY['bieu_do.BoBieuDo._khung']["source"] = r'''
def _khung(self, tieu_de, x, y):
    if self._khung_ghep is not None:
        fig = self._khung_ghep
        ax = fig.subplots()
        fig.subplots_adjust(left=0.12, right=0.95, top=0.76, bottom=0.25)
        fig.text(0.08, 0.92, fill(tieu_de, 49), fontsize=12,
                 weight="bold", color=MAU_CHU, va="top")
        self._o_co_du_lieu = True
    else:
        fig = Figure(figsize=self.cfg["kich_thuoc"], facecolor="white")
        ax = fig.subplots()
        fig.subplots_adjust(left=0.10, right=0.96, top=0.79, bottom=0.28)
        fig.text(0.10, 0.93, fill(tieu_de, 68), fontsize=16,
                 weight="bold", color=MAU_CHU)
        d = self.pt.df
        pham_vi = (f"{self.pt.ch.san_bay} / {d.Year.min()}–{d.Year.max()}"
                   "   •   BTS × IEM")
        fig.text(0.10, 0.035, pham_vi, fontsize=9, color=MAU_CHU_PHU)
        fig.text(
            0.10, 0.105,
            f"Trễ ≥ {self.pt.a['tre_phut']} phút / chuyến không hủy có độ trễ; "
            "hủy / tổng lịch bay.\n"
            f"Cột gạch chéo: mẫu trễ < {self.pt.a['mau_nho']} chuyến. "
            "So sánh mô tả, không suy ra quan hệ nhân quả.",
            fontsize=8, color=MAU_CHU_PHU, linespacing=1.5,
        )
    ax.set_xlabel(x, labelpad=8)
    ax.set_ylabel(y, labelpad=9)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(MAU_VIEN)
    ax.tick_params(length=0, pad=6, colors=MAU_CHU, labelsize=9)
    ax.grid(axis="y", color=MAU_LUOI)
    ax.set_axisbelow(True)
    if "%" in y:
        ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=1))
    return fig, ax
'''

# ========================================================================================
# bieu_do.BoBieuDo._luu | Tri | src/flight_weather/bieu_do.py:108
SO_TAY['bieu_do.BoBieuDo._luu'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 108,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Lưu PNG theo DPI cấu hình, ghi Path vào self.tep và clear Figure.',
 'dau_vao': 'fig; ten không có đuôi; self.thu_muc/tep.',
 'dau_ra': 'None; tác dụng phụ tạo tệp và cập nhật danh sách. Khi đang vẽ ô ghép thì return ngay.',
 'tai_sao_chon': 'Chỉ lưu sau khi hoàn thành hình; không xuất từng ô thành ảnh để ghép lại.',
 'neu_thieu': 'Không có tệp PNG hoặc danh sách kết quả để pipeline ghi JSON.',
 'diem_can_nho': 'clear dọn nội dung Figure, không cam kết trả toàn bộ bộ nhớ ngay cho hệ điều hành.'}
SO_TAY['bieu_do.BoBieuDo._luu']["source"] = r'''
def _luu(self, fig, ten):
    if self._khung_ghep is not None:
        return
    tep = self.thu_muc / (ten + ".png")
    fig.savefig(tep, dpi=self.cfg["dpi"], bbox_inches="tight", pad_inches=0.2)
    self.tep.append(tep)
    fig.clear()
'''

# ========================================================================================
# bieu_do.BoBieuDo._cot | Tri | src/flight_weather/bieu_do.py:116
SO_TAY['bieu_do.BoBieuDo._cot'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 116,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Vẽ cột đứng cho một chỉ tiêu theo nhóm, loại dòng thiếu và gạch chéo mẫu trễ nhỏ.',
 'dau_vao': 'ten, bang, cot nhóm, chi_so, tieu_de, truc, don_vi, nhan.',
 'dau_ra': 'None; thêm nét vẽ vào ô ghép hoặc gọi _luu cho hình đơn; bỏ qua None/rỗng.',
 'tai_sao_chon': 'Một helper xử lý nhiều bảng với định dạng/cảnh báo mẫu nhỏ thống nhất.',
 'neu_thieu': 'Thiếu các ô/cột tương ứng; việc tính CSV không bị thay đổi.',
 'diem_can_nho': ''}
SO_TAY['bieu_do.BoBieuDo._cot']["source"] = r'''
def _cot(self, ten, bang, cot, chi_so, tieu_de, truc, don_vi, nhan):
    if bang is None:
        return
    t = bang.dropna(subset=[cot, chi_so])
    if t.empty:
        return
    fig, ax = self._khung(tieu_de, truc, don_vi)
    x = np.arange(len(t))
    y = t[chi_so].to_numpy(dtype=float)
    cot_ve = ax.bar(x, y, width=0.62, color=self._mau_cot(t[cot]), label=nhan)
    if "mau_tre_nho" in t:
        for thanh, nho in zip(cot_ve, t.mau_tre_nho):
            if nho:
                thanh.set_hatch("///")
                thanh.set_edgecolor("#FFFFFF")
    if len(t) <= 12:
        ax.bar_label(cot_ve, fmt="%.1f", padding=3, fontsize=9, color=MAU_CHU)
    nhan_x = [
        fill(str(s), 18)
        .replace("Không ghi nhận hiện tượng", "Không ghi nhận\nhiện tượng")
        .replace("Hệ thống hàng không", "Hệ thống\nhàng không")
        .replace("Máy bay đến muộn", "Máy bay\nđến muộn")
        for s in t[cot]
    ]
    ax.set_xticks(x, nhan_x, rotation=25 if len(t) > 12 else 0)
    ax.set_ylim(0, max(max(y) * 1.18, 1))
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1), frameon=False, fontsize=9)
    self._luu(fig, ten)
'''

# ========================================================================================
# bieu_do.BoBieuDo._duong | Tri | src/flight_weather/bieu_do.py:145
SO_TAY['bieu_do.BoBieuDo._duong'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 145,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Vẽ tỷ lệ trễ theo thời gian/giá trị x, có thể tách nhiều đường theo nhóm.',
 'dau_vao': 'ten, t, cot x, tieu_de, truc; nhom tùy chọn.',
 'dau_ra': 'None; vẽ/lưu hoặc bỏ qua nếu không có tỷ lệ.',
 'tai_sao_chon': 'Đường thể hiện diễn biến có thứ tự; nhãn năm-tháng được giãn để không chồng.',
 'neu_thieu': 'Không có đồ thị diễn biến tương ứng; bảng đầu vào vẫn giữ nguyên.',
 'diem_can_nho': ''}
SO_TAY['bieu_do.BoBieuDo._duong']["source"] = r'''
def _duong(self, ten, t, cot, tieu_de, truc, nhom=None):
    if t is None or t.ty_le_cham_pct.isna().all():
        return
    fig, ax = self._khung(tieu_de, truc, "Tỷ lệ trễ (%)")
    ds = [(self.nhan_tre, t)] if not nhom else t.groupby(nhom, sort=True)
    for i, (nhan, g) in enumerate(ds):
        ax.plot(
            np.arange(len(g)) if cot == "nam_thang" else g[cot],
            g.ty_le_cham_pct,
            marker="o",
            markersize=4,
            linewidth=2.3,
            color=self.mau_nhom.get(nhan, self.mau[i % len(self.mau)]),
            label=nhan,
        )
    if cot == "nam_thang":
        nhan = t[cot].unique()
        buoc = max(1, int(np.ceil(len(nhan) / 10)))
        ax.set_xticks(np.arange(0, len(nhan), buoc), nhan[::buoc], rotation=25, ha="right")
    else:
        ax.set_xticks(sorted(t[cot].unique()))
    ax.set_ylim(bottom=0)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1), ncol=3, frameon=False, fontsize=9)
    self._luu(fig, ten)
'''

# ========================================================================================
# bieu_do.BoBieuDo._so_sanh | Tri | src/flight_weather/bieu_do.py:170
SO_TAY['bieu_do.BoBieuDo._so_sanh'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 170,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Vẽ cột cạnh nhau của hai nhóm Tham chiếu/Bất lợi cho trễ và hủy.',
 'dau_vao': 't: bảng 03_thoi_tiet/bat_loi có đúng hai nhóm và tỷ lệ trễ hợp lệ.',
 'dau_ra': 'None; hình đơn 00_so_sanh_thoi_tiet hoặc nét vẽ.',
 'tai_sao_chon': 'Hai màu/nhóm cạnh nhau giúp so tỷ lệ nhưng vẫn ghi riêng mẫu số trễ/hủy.',
 'neu_thieu': 'Mất hình so sánh đơn; hình tổng quan ghép có cách vẽ riêng.',
 'diem_can_nho': ''}
SO_TAY['bieu_do.BoBieuDo._so_sanh']["source"] = r'''
def _so_sanh(self, t):
    if t is None or len(t) != 2 or t.ty_le_cham_pct.isna().any():
        return
    fig, ax = self._khung(
        "Trễ khởi hành và hủy chuyến theo điều kiện thời tiết", "Chỉ tiêu", "Tỷ lệ (%)"
    )
    for i, ten in enumerate(["Tham chiếu", "Bất lợi"]):
        dong = t.loc[t.bat_loi.eq(ten)].iloc[0]
        cot = ax.bar(
            np.arange(2) + (i - 0.5) * 0.35,
            [dong.ty_le_cham_pct, dong.ty_le_huy_pct],
            width=0.33,
            color=self.mau[i % len(self.mau)],
            label=ten,
        )
        ax.bar_label(cot, fmt="%.3f%%", padding=4, fontsize=10)
    ax.set_xticks([0, 1], [self.nhan_tre + " trên chuyến đủ dữ liệu", "Hủy trên lịch bay"])
    ax.set_ylim(0, max(1, t.ty_le_cham_pct.max(), t.ty_le_huy_pct.max()) * 1.2)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1), frameon=False, ncol=2)
    n = self.pt.a["bat_loi"]
    ax.set_xlabel(
        fill(f"Bất lợi: mưa ≥ {n['mua_in']} inch, gió ≥ {n['gio_kt']} kt "
             f"hoặc tầm nhìn < {n['tam_nhin_dam']} dặm", 68)
    )
    self._luu(fig, "00_so_sanh_thoi_tiet")
'''

# ========================================================================================
# bieu_do.BoBieuDo._ma_tran | Tri | src/flight_weather/bieu_do.py:196
SO_TAY['bieu_do.BoBieuDo._ma_tran'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 196,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Pivot tháng-giờ thành ma trận tỷ lệ trễ, che nhóm dưới cỡ mẫu rồi imshow.',
 'dau_vao': 't: bảng 02_thoi_gian/gio_thang.',
 'dau_ra': 'None; ma trận màu, thang tỷ lệ và nhãn.',
 'tai_sao_chon': 'Heatmap giúp nhìn đồng thời hai chiều; ô trắng biểu diễn thiếu/ít mẫu, không phải 0%.',
 'neu_thieu': 'Mất ô tháng-giờ; bỏ mask dễ làm ô rất ít mẫu trông đáng tin như ô lớn.',
 'diem_can_nho': ''}
SO_TAY['bieu_do.BoBieuDo._ma_tran']["source"] = r'''
def _ma_tran(self, t):
    t = t.dropna(subset=["Month", "local_hour"]).copy()
    if t.empty:
        return
    t.loc[t.mau_tre_nho, "ty_le_cham_pct"] = np.nan
    mat = t.pivot(index="Month", columns="local_hour", values="ty_le_cham_pct")
    fig, ax = self._khung("Tỷ lệ trễ theo tháng và giờ dự kiến", "Giờ địa phương", "Tháng")
    ax.grid(False)
    anh = ax.imshow(mat.to_numpy(dtype=float), cmap=THANG_MAU_TRE, aspect="auto", vmin=0)
    ax.set_xticks(range(len(mat.columns)), mat.columns.astype(int))
    ax.set_yticks(range(len(mat)), mat.index)
    ax.set_title(
        f"Ô trắng: thiếu dữ liệu hoặc dưới {self.pt.a['mau_nho']} chuyến",
        loc="left",
        fontsize=10,
        pad=10,
    )
    fig.colorbar(anh, ax=ax, label="Tỷ lệ trễ (%)")
    self._luu(fig, "09_thang_gio")
'''

# ========================================================================================
# bieu_do.BoBieuDo._ngang | Tri | src/flight_weather/bieu_do.py:216
SO_TAY['bieu_do.BoBieuDo._ngang'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 216,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Vẽ thanh ngang cho nhóm có tên dài hoặc nhiều nhóm, hỗ trợ cả giá trị âm.',
 'dau_vao': 'ten, bang, cot nhãn, chi_so, tieu_de, don_vi.',
 'dau_ra': 'None; vẽ/lưu nếu đủ dữ liệu.',
 'tai_sao_chon': 'Thanh ngang dễ đọc hãng/tuyến/ngày; trục có đường 0 để đọc chênh lệch.',
 'neu_thieu': 'Mất các thanh hãng/tuyến/độ trễ dùng helper; không đổi bảng phân tích.',
 'diem_can_nho': ''}
SO_TAY['bieu_do.BoBieuDo._ngang']["source"] = r'''
def _ngang(self, ten, bang, cot, chi_so, tieu_de, don_vi):
    if bang is None:
        return
    t = bang.dropna(subset=[cot, chi_so]).copy()
    if t.empty:
        return
    fig, ax = self._khung(tieu_de, don_vi, "")
    if self._khung_ghep is None:
        fig.set_size_inches(self.cfg["kich_thuoc"][0],
                            max(self.cfg["kich_thuoc"][1], len(t) * 0.32 + 2.8))
    fig.subplots_adjust(left=0.28)
    y = np.arange(len(t))
    thanh = ax.barh(y, t[chi_so], color=self._mau_cot(t[cot]), height=0.64,
                    label=don_vi)
    if "mau_tre_nho" in t:
        for bar, nho in zip(thanh, t.mau_tre_nho):
            if nho:
                bar.set_hatch("///")
                bar.set_edgecolor("white")
    ax.set_yticks(y, [fill(str(v), 24) for v in t[cot]])
    ax.invert_yaxis()
    ax.bar_label(thanh, fmt="%.1f", padding=4, fontsize=9)
    ax.grid(False)
    ax.grid(axis="x", color=MAU_LUOI)
    lo, hi = min(0, t[chi_so].min()), max(0, t[chi_so].max())
    ax.set_xlim(lo * 1.3, max(1, hi * 1.25))
    ax.axvline(0, color=MAU_TRUNG_TINH, linewidth=0.8)
    if "%" in don_vi:
        ax.xaxis.set_major_formatter(PercentFormatter(100))
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1), frameon=False, fontsize=9)
    self._luu(fig, ten)
'''

# ========================================================================================
# bieu_do.BoBieuDo._co_cau | Tri | src/flight_weather/bieu_do.py:248
SO_TAY['bieu_do.BoBieuDo._co_cau'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 248,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Pivot bảng dài rồi vẽ cột chồng tỷ trọng từng thành phần.',
 'dau_vao': 'ten, bang, cot trục x, nhom thành phần, gia_tri %, tieu_de, ghi_chu.',
 'dau_ra': 'None; cột chồng và chú giải.',
 'tai_sao_chon': 'bottom cộng dồn đặt các phần lên nhau; phù hợp cơ cấu lý do/phút đã tính ở phân tích.',
 'neu_thieu': 'Mất hình cơ cấu; không được thay NA bằng 0 ở dữ liệu thô chỉ vì helper dùng fillna(0) khi '
              'dựng phần chồng.',
 'diem_can_nho': ''}
SO_TAY['bieu_do.BoBieuDo._co_cau']["source"] = r'''
def _co_cau(self, ten, bang, cot, nhom, gia_tri, tieu_de, ghi_chu):
    if bang is None:
        return
    t = bang.dropna(subset=[cot, nhom, gia_tri])
    if t.empty:
        return
    mat = t.pivot(index=cot, columns=nhom, values=gia_tri)
    fig, ax = self._khung(tieu_de, "Nhóm", "Tỷ trọng (%)")
    x = np.arange(len(mat))
    day = np.zeros(len(mat))
    for i, c in enumerate(mat):
        y = mat[c].fillna(0).to_numpy(dtype=float)
        ax.bar(x, y, bottom=day, color=self.mau_nhom.get(c, self.mau[i % len(self.mau)]),
               width=0.65, label=fill(str(c), 22))
        for j, v in enumerate(y):
            if v >= 8:
                ax.text(j, day[j] + v / 2, f"{v:.0f}%", ha="center",
                        va="center", color="white", fontsize=9, weight="bold")
        day += y
    ax.set_xticks(x, [fill(str(v), 16) for v in mat.index])
    ax.set_ylim(0, 105)
    ax.set_xlabel(ghi_chu)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1), ncol=3,
              frameon=False, fontsize=8)
    self._luu(fig, ten)
'''

# ========================================================================================
# bieu_do.BoBieuDo._bo_sung | Duy | src/flight_weather/bieu_do.py:274
SO_TAY['bieu_do.BoBieuDo._bo_sung'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 274,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Điều phối các hình đơn bổ sung theo năm/thứ/mùa/hãng/tuyến/vận hành/nguyên nhân.',
 'dau_vao': 'b: dict bảng phân tích.',
 'dau_ra': 'None; gọi các helper và có thể thêm PNG vào self.tep.',
 'tai_sao_chon': 'Tái sử dụng bảng có sẵn; melt ở đây chỉ đổi hình dạng để vẽ tỷ trọng nguyên nhân theo '
                 'năm.',
 'neu_thieu': 'Chế độ don/tat-ca thiếu nhóm hình bổ sung; chế độ ghep không gọi helper này.',
 'diem_can_nho': ''}
SO_TAY['bieu_do.BoBieuDo._bo_sung']["source"] = r'''
def _bo_sung(self, b):
    # Chỉ vẽ các bảng đã được PhanTichJFK tạo ra, không tính phân tích mới.
    for ten, tep, cot, tieu_de, truc in [
        ("15_theo_nam", "02_thoi_gian/nam", "Year", "năm", "Năm"),
        ("16_theo_thu", "02_thoi_gian/thu", "thu", "thứ trong tuần",
         "Thứ: 1 = thứ Hai, 7 = Chủ nhật"),
        ("17_theo_mua", "02_thoi_gian/mua", "mua_nam", "mùa", "Mùa"),
        ("18_dieu_kien_bay", "03_thoi_tiet/dieu_kien_bay", "dieu_kien_bay",
         "điều kiện bay", "VFR → LIFR: hạn chế tầm nhìn / trần mây tăng dần"),
        ("19_gio_giat", "03_thoi_tiet/gio_giat", "muc_gust", "gió giật", "Knot"),
        ("20_nhiet_do", "03_thoi_tiet/nhiet_do", "muc_tmpf", "nhiệt độ", "°F"),
        ("21_tran_may", "03_thoi_tiet/tran_may", "muc_tran_may_ft",
         "trần mây", "Độ cao trần mây (ft)"),
    ]:
        self._cot(ten, b.get(tep), cot, "ty_le_cham_pct",
                  "Tỷ lệ trễ theo " + tieu_de, truc, "Tỷ lệ trễ (%)", self.nhan_tre)
    self._duong("22_gio_thoi_tiet", b.get("03_thoi_tiet/gio_bat_loi"),
                "local_hour", "Hai nhóm thời tiết theo giờ khởi hành",
                "Giờ địa phương", "bat_loi")
    for ten, tep, cot, chi_so, tieu_de, don_vi in [
        ("23_diem_den", "06_diem_den/tong_hop", "Dest", "ty_le_cham_pct",
         "Tỷ lệ trễ tại các tuyến có nhiều lịch bay nhất", "Tỷ lệ trễ (%)"),
        ("24_hang_huy", "05_hang_bay/tong_hop", "Reporting_Airline", "ty_le_huy_pct",
         "Tỷ lệ hủy theo hãng báo cáo", "Tỷ lệ hủy (%)"),
        ("25_lan_banh", "09_van_hanh/lan_banh_hien_tuong", "hien_tuong",
         "trung_binh_phut", "Thời gian lăn bánh theo hiện tượng thời tiết", "Phút / chuyến"),
        ("26_ngay_nhieu_tre", "10_ngay/nhieu_tre", "FlightDate", "ty_le_cham_pct",
         "Các ngày có tỷ lệ trễ cao nhất (đủ mẫu)", "Tỷ lệ trễ (%)"),
        ("27_phan_phoi_tre", "01_tong_quan/phan_phoi_muc_tre", "muc_phut",
         "ty_trong_chuyen_pct", "Phân bố chuyến theo số phút trễ", "Tỷ trọng chuyến (%)"),
        ("28_tap_trung_phut", "10_ngay/tap_trung", "top_ngay_pct",
         "ty_trong_phut_pct", "Tổng phút trễ tập trung ở bao nhiêu ngày?",
         "Tỷ trọng phút trễ (%)"),
    ]:
        t = b.get(tep)
        if t is not None:
            if cot == "Dest":
                t = t.nlargest(self.pt.a["top_diem_den"], "so_chuyen_lich")
            elif cot == "FlightDate":
                t = t.head(10).copy()
                t[cot] = pd.to_datetime(t[cot]).dt.strftime("%d/%m/%Y")
            elif cot == "top_ngay_pct":
                t = t.copy()
                t[cot] = t[cot].map(lambda v: f"Top {v:g}% ngày")
            self._ngang(ten, t, cot, chi_so, tieu_de, don_vi)
    t = b.get("07_huy/ly_do_theo_Year")
    self._co_cau("29_ly_do_huy", t, "Year", "ly_do", "ty_trong_pct",
                 "Cơ cấu lý do hủy chuyến theo năm", "Mẫu số: các chuyến bị hủy trong năm")
    t = b.get("08_nguyen_nhan_bts/theo_nam")
    if t is not None:
        ma = self.pt.a["nguyen_nhan"]
        t = t.melt(id_vars="Year", value_vars=[c + "_pct" for c in ma],
                   var_name="nguyen_nhan", value_name="ty_trong")
        t["nguyen_nhan"] = t.nguyen_nhan.str.removesuffix("_pct").map(ma)
        self._co_cau("30_nguyen_nhan_theo_nam", t, "Year", "nguyen_nhan", "ty_trong",
                     "Cơ cấu phút trễ khi đến theo năm",
                     "Mẫu số: tổng phút trễ được BTS phân bổ đủ năm nguyên nhân")
'''

# ========================================================================================
# bieu_do.BoBieuDo._so_dep | Tri | src/flight_weather/bieu_do.py:333
SO_TAY['bieu_do.BoBieuDo._so_dep'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 333,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Định dạng dấu phân cách hàng nghìn và thập phân kiểu Việt.',
 'dau_vao': 'v: số; so_le: số chữ số lẻ, mặc định 0.',
 'dau_ra': "str, ví dụ 1234.5 với so_le=1 thành '1.234,5'.",
 'tai_sao_chon': 'Chỉ dùng cho nhãn, không sửa số trong bảng.',
 'neu_thieu': 'Nhãn số không được định dạng theo quy ước hiện tại; có thể thay bằng định dạng khác.',
 'diem_can_nho': '@staticmethod vì không dùng thuộc tính đối tượng.'}
SO_TAY['bieu_do.BoBieuDo._so_dep']["source"] = r'''
@staticmethod
def _so_dep(v, so_le=0):
    return f"{v:,.{so_le}f}".replace(",", "_").replace(".", ",").replace("_", ".")
'''

# ========================================================================================
# bieu_do.BoBieuDo._thoi_tiet_thang | Tri | src/flight_weather/bieu_do.py:336
SO_TAY['bieu_do.BoBieuDo._thoi_tiet_thang'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 336,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Vẽ ma trận tỷ trọng hiện tượng chính theo 12 tháng cho các hiện tượng có trong YAML và dữ '
             'liệu.',
 'dau_vao': 't: bảng hien_tuong_theo_thang có so_chuyen_lich và tong_chuyen_thang.',
 'dau_ra': 'None; hình/ô heatmap % lịch bay.',
 'tai_sao_chon': 'Chia số chuyến của hiện tượng cho toàn lịch bay của tháng; mẫu số không chỉ gồm các hiện '
                 'tượng được vẽ.',
 'neu_thieu': 'Mất ma trận hiện tượng theo tháng; không ảnh hưởng bảng tổng hợp.',
 'diem_can_nho': 'Tháng không có lịch bay có mẫu số NA nên trắng; không tự kết luận tháng đó không có hiện '
                 'tượng.'}
SO_TAY['bieu_do.BoBieuDo._thoi_tiet_thang']["source"] = r'''
def _thoi_tiet_thang(self, t):
    if t is None or t.empty:
        return
    # Nhóm không có hiện tượng đã được thể hiện ở ba ô bên cạnh.
    ds = [v for v in self.pt.ch["iem"]["hien_tuong"]
          if t.hien_tuong.eq(v).any()]
    if not ds:
        return
    dem = t.pivot(index="hien_tuong", columns="Month", values="so_chuyen_lich")
    tong = t.groupby("Month").tong_chuyen_thang.first().reindex(range(1, 13))
    mat = dem.reindex(index=ds, columns=range(1, 13)).fillna(0)
    mat = mat.div(tong, axis=1) * 100
    fig, ax = self._khung("Hiện tượng chính gặp ở tháng nào?", "Tháng trong năm", "")
    fig.subplots_adjust(left=0.18, right=0.93, top=0.76, bottom=0.26)
    ax.grid(False)
    du_lieu = mat.to_numpy(dtype=float)
    vmax = max(1, float(np.nanmax(du_lieu)))
    anh = ax.imshow(du_lieu, cmap=THANG_MAU_THOI_TIET, aspect="auto", vmin=0, vmax=vmax)
    ax.set_xticks(range(12), range(1, 13))
    ax.set_yticks(range(len(ds)), [fill(v, 12) for v in ds])
    for i in range(len(ds)):
        for j in range(12):
            v = du_lieu[i, j]
            if np.isfinite(v):
                ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=8,
                        color="white" if v > vmax * 0.6 else "black")
    fig.colorbar(anh, ax=ax, label="% lịch bay trong tháng", fraction=0.04, pad=0.025)
    ax.set_xlabel("Tháng (gộp các năm); ô = % chuyến gặp hiện tượng chính\n"
                  "Mẫu số: toàn bộ lịch bay; không phải số ngày có hiện tượng", fontsize=8)
    self._luu(fig, "31_hien_tuong_theo_thang")
'''

# ========================================================================================
# bieu_do.BoBieuDo._gio_tung_gio | Tri | src/flight_weather/bieu_do.py:367
SO_TAY['bieu_do.BoBieuDo._gio_tung_gio'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 367,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Reindex đủ 24 giờ, vẽ cột giờ có tỷ lệ và tô nền giờ thiếu dữ liệu trễ.',
 'dau_vao': 't: bảng theo local_hour.',
 'dau_ra': 'None; ô/hình tỷ lệ theo giờ 00h..23h.',
 'tai_sao_chon': 'Giữ trục giờ liên tục để không che mất giờ không có dữ liệu; gạch chéo nhóm ít mẫu.',
 'neu_thieu': 'Mất hình cột từng giờ; helper đường theo giờ vẫn có thể được dùng ở ô khác.',
 'diem_can_nho': ''}
SO_TAY['bieu_do.BoBieuDo._gio_tung_gio']["source"] = r'''
def _gio_tung_gio(self, t):
    if t is None or t.ty_le_cham_pct.isna().all():
        return
    t = t.set_index("local_hour").reindex(range(24))
    fig, ax = self._khung("Tỷ lệ trễ theo từng giờ khởi hành", "", "Tỷ lệ trễ (%)")
    x = np.arange(24)
    y = t.ty_le_cham_pct.to_numpy(dtype=float)
    co = np.isfinite(y)
    bars = ax.bar(x[co], y[co], width=0.76, color=self.mau[2], label=self.nhan_tre)
    for bar, nho in zip(bars, t.loc[co, "mau_tre_nho"]):
        if nho:
            bar.set_hatch("///")
            bar.set_edgecolor("white")
    for gio in x[~co]:
        ax.axvspan(gio - 0.45, gio + 0.45, color=MAU_LUOI, zorder=0)
    ax.set_xticks(x, [f"{g:02d}h" for g in x], rotation=60)
    ax.tick_params(axis="x", labelsize=7)
    ax.set_xlim(-0.65, 23.65)
    ax.set_ylim(0, max(1, float(np.nanmax(y)) * 1.18))
    ax.set_xlabel("Giờ địa phương: 05h = [05:00, 06:00)\n"
                  "Mỗi cột = 1 giờ; nền xám = không có chuyến đủ dữ liệu trễ", fontsize=8)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1), frameon=False, fontsize=9)
    self._luu(fig, "32_tre_tung_gio")
'''

# ========================================================================================
# bieu_do.BoBieuDo._tong_quan_bat_loi | Quy | src/flight_weather/bieu_do.py:391
SO_TAY['bieu_do.BoBieuDo._tong_quan_bat_loi'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 391,
 'loai': 'ham',
 'nguoi': 'Quy',
 'tac_dung': 'Tự dựng hình insight_01 với 6 chỉ số nhanh và 6 ô trạng thái/độ phủ/trễ/hủy/mức trễ/số yếu '
             'tố.',
 'dau_vao': 'b: dict bảng; self.pt.df và self.pt.tra_loi().',
 'dau_ra': 'None; lưu insight_01_bat_loi.png khi được gọi trong luồng ve.',
 'tai_sao_chon': 'Một hình đặt quy mô và các mẫu số cạnh tỷ lệ để đọc được kết quả tổng thể.',
 'neu_thieu': 'Chế độ ghép mất hình tổng quan; các bảng phân tích không thay đổi.',
 'diem_can_nho': 'Đây là dựng hình trực tiếp bằng Figure/add_gridspec, không ghép PNG đã xuất.'}
SO_TAY['bieu_do.BoBieuDo._tong_quan_bat_loi']["source"] = r'''
def _tong_quan_bat_loi(self, b):
    d = self.pt.df
    k = self.pt.tra_loi()
    n = len(d)
    fig = Figure(figsize=(16, 10.6), facecolor=MAU_NEN)
    fig.text(0.04, 0.965, "Tổng quan lịch bay và thời tiết bất lợi",
             fontsize=23, weight="bold", color=MAU_CHU, va="top")
    fig.text(0.04, 0.922, "Quy mô dữ liệu → độ phủ thời tiết → trễ, hủy và mức độ trễ",
             fontsize=11, color=MAU_CHU_PHU)
    du = int(d.du_so_do.sum())
    bat_loi = int(d.bat_loi.eq("Bất lợi").sum())
    thong_so = [
        ("CHUYẾN THEO LỊCH", self._so_dep(n), "Toàn bộ mẫu", self.mau[0]),
        ("CHUYẾN TRỄ", self._so_dep(k["so_chuyen_cham"]),
         f"{self._so_dep(k['ty_le_cham_pct'], 2)}% trên chuyến đủ độ trễ", self.mau[1]),
        ("CHUYẾN HỦY", self._so_dep(k["so_chuyen_huy"]),
         f"{self._so_dep(k['ty_le_huy_pct'], 2)}% trên toàn bộ lịch bay", self.mau[2]),
        ("PHÚT TRỄ TRUNG BÌNH", self._so_dep(k["phut_cham_tb"], 2),
         "Trên chuyến không hủy có độ trễ", self.mau[3]),
        ("ĐỦ BA SỐ ĐO", self._so_dep(du), f"{100 * du / n:.2f}% lịch bay", MAU_CHU),
        ("GẶP BẤT LỢI", self._so_dep(bat_loi),
         f"{100 * bat_loi / du:.2f}% chuyến đủ ba số đo" if du else "Chưa đủ số đo",
         self.mau[1]),
    ]
    for i, (nhan, v, note, mau) in enumerate(thong_so):
        x = 0.035 + i * 0.157
        fig.add_artist(FancyBboxPatch(
            (x, 0.765), 0.147, 0.115, transform=fig.transFigure,
            boxstyle="round,pad=0.006,rounding_size=0.01",
            facecolor="white", edgecolor=MAU_VIEN, linewidth=0.8,
        ))
        fig.text(x + 0.008, 0.858, nhan, fontsize=8, weight="bold", color=MAU_CHU_PHU)
        fig.text(x + 0.008, 0.814, v, fontsize=22, weight="bold", color=mau)
        fig.text(x + 0.008, 0.782, note, fontsize=7, color=MAU_CHU_PHU)
    grid = fig.add_gridspec(2, 3, left=0.12, right=0.97, top=0.685,
                            bottom=0.13, hspace=0.65, wspace=0.52)
    axes = [fig.add_subplot(grid[i // 3, i % 3]) for i in range(6)]
    for ax in axes:
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color(MAU_VIEN)
        ax.tick_params(length=0, labelsize=8, pad=5)
        ax.grid(axis="y", color=MAU_LUOI, linewidth=0.7)
        ax.set_axisbelow(True)
    def ngang(ax, nhan, so, title, mau):
        y = np.arange(len(nhan))
        bars = ax.barh(y, so, color=mau, height=0.58)
        ax.set_yticks(y, nhan)
        ax.invert_yaxis()
        ax.set_xlim(0, max(1, max(so)) * 1.48)
        ax.bar_label(bars, labels=[f"{self._so_dep(v)} ({100*v/n:.1f}%)" for v in so],
                     padding=4, fontsize=8)
        ax.set_title(title, loc="left", fontsize=11, weight="bold", pad=13)
        ax.set_xlabel("Số chuyến • % trên toàn bộ lịch bay", fontsize=8)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v/1000:g}k"))
        ax.grid(False)
        ax.grid(axis="x", color=MAU_LUOI, linewidth=0.7)
    trang_thai = [int(d.tre.eq(0).sum()), int(d.tre.eq(1).sum()),
                  int(d.Cancelled.eq(1).sum()),
                  int((d.Cancelled.ne(1) & d.tre.isna()).sum())]
    ngang(axes[0], [f"Dưới {self.pt.a['tre_phut']} phút", self.nhan_tre,
                    "Hủy", "Thiếu độ trễ"], trang_thai,
          "01  Lịch bay theo trạng thái", [self.mau[0], self.mau[1],
                                           self.mau[2], MAU_TRUNG_TINH])
    tham = int(d.bat_loi.eq("Tham chiếu").sum())
    ngang(axes[1], ["Tham chiếu", "Bất lợi", "Thiếu bộ ba số đo"],
          [tham, bat_loi, n-du], "02  Độ phủ thời tiết và quy mô nhóm",
          [self.mau[0], self.mau[1], MAU_TRUNG_TINH])
    t = b.get("03_thoi_tiet/bat_loi")
    if t is not None:
        t = t.set_index("bat_loi").reindex(["Tham chiếu", "Bất lợi"])
        for ax, cot, title, mau_so in [
            (axes[2], "ty_le_cham_pct", "03  Tỷ lệ trễ giữa hai nhóm", "co_du_lieu_tre"),
            (axes[3], "ty_le_huy_pct", "04  Tỷ lệ hủy giữa hai nhóm", "so_chuyen_lich"),
        ]:
            bars = ax.bar([0, 1], t[cot], color=self.mau[:2], width=0.54)
            ax.bar_label(bars, labels=[f"{v:.2f}%" if pd.notna(v) else ""
                                      for v in t[cot]], padding=4, fontsize=10)
            ax.set_xticks([0, 1], [f"{v}\nn={self._so_dep(t.loc[v, mau_so])}"
                                  if pd.notna(t.loc[v, mau_so]) else f"{v}\nKhông có mẫu"
                                  for v in t.index])
            ax.set_ylim(0, max(1, t[cot].max()) * 1.25)
            ax.yaxis.set_major_formatter(PercentFormatter(100))
            ax.set_title(title, loc="left", fontsize=11, weight="bold", pad=13)
            ax.set_ylabel("Tỷ lệ (%)", fontsize=8)
            small = t.co_du_lieu_tre.lt(self.pt.a["mau_nho"])
            for bar, flag in zip(bars, small):
                if flag:
                    bar.set_hatch("///")
                    bar.set_edgecolor("white")
        ax = axes[4]
        for i, (col, label, color) in enumerate([
            ("phut_cham_tb", "Trung bình", self.mau[2]),
            ("p90_phut", "P90", self.mau[3]),
        ]):
            bars = ax.bar(np.arange(2)+(i-0.5)*0.34, t[col], width=0.32,
                          color=color, label=label)
            ax.bar_label(bars, fmt="%.1f", padding=3, fontsize=8)
        ax.set_xticks([0, 1], ["Tham chiếu", "Bất lợi"])
        ax.set_ylabel("Phút / chuyến đủ độ trễ", fontsize=8)
        ax.set_ylim(0, max(1, t[["phut_cham_tb", "p90_phut"]].max().max())*1.28)
        ax.set_title("05  Mức trễ trung bình và P90", loc="left",
                     fontsize=11, weight="bold", pad=13)
        ax.legend(frameon=False, fontsize=8, loc="upper left")
    else:
        for ax in axes[2:5]:
            ax.text(0.5, 0.5, "Chưa đủ số đo thời tiết", ha="center", transform=ax.transAxes)
    t = b.get("03_thoi_tiet/so_yeu_to")
    ax = axes[5]
    if t is not None:
        t = t.dropna(subset=["so_yeu_to", "ty_le_cham_pct"])
        if not t.empty:
            ax.plot(t.so_yeu_to.astype(float), t.ty_le_cham_pct,
                    color=MAU_TRUNG_TINH, linewidth=1.8, linestyle="--", zorder=2)
            ax.scatter(t.so_yeu_to.astype(float), t.ty_le_cham_pct,
                       s=140, c=self._mau_cot(t.so_yeu_to),
                       edgecolor="white", linewidth=1.2, zorder=3)
            for _, row in t.iterrows():
                ax.annotate(f"{row.ty_le_cham_pct:.1f}%\nn={self._so_dep(row.co_du_lieu_tre)}",
                            (float(row.so_yeu_to), row.ty_le_cham_pct),
                            xytext=(0, 16), textcoords="offset points", ha="center", fontsize=8)
            ax.set_xticks(t.so_yeu_to.astype(int))
            ax.set_xlim(float(t.so_yeu_to.min())-0.5, float(t.so_yeu_to.max())+0.5)
            ax.set_ylim(0, max(1, t.ty_le_cham_pct.max())*1.4)
            ax.yaxis.set_major_formatter(PercentFormatter(100))
    ax.set_title("06  Số yếu tố bất lợi và tỷ lệ trễ", loc="left",
                 fontsize=11, weight="bold", pad=13)
    ax.set_xlabel("Số yếu tố bất lợi • n = chuyến đủ độ trễ trong nhóm", fontsize=8)
    nguong = self.pt.a["bat_loi"]
    fig.text(0.04, 0.065,
             f"{self.pt.ch.san_bay} | {d.Year.min()}–{d.Year.max()} | BTS × IEM. "
             f"Bất lợi: mưa ≥ {nguong['mua_in']} inch, gió ≥ {nguong['gio_kt']} kt "
             f"hoặc tầm nhìn < {nguong['tam_nhin_dam']} dặm.", fontsize=9, color=MAU_CHU_PHU)
    fig.text(0.04, 0.035,
             "n = mẫu số của tỷ lệ. P90: 90% chuyến có độ trễ không vượt mức này. "
             "Gạch chéo: mẫu trễ nhỏ. So sánh mô tả, không suy ra nhân quả.",
             fontsize=9, color=MAU_CHU_PHU)
    self._luu(fig, "insight_01_bat_loi")
'''

# ========================================================================================
# bieu_do.BoBieuDo._tong_quan_bat_loi.ngang | Quy | src/flight_weather/bieu_do.py:434
SO_TAY['bieu_do.BoBieuDo._tong_quan_bat_loi.ngang'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 434,
 'loai': 'ham',
 'nguoi': 'Quy',
 'tac_dung': 'Hàm lồng vẽ thanh ngang trạng thái hoặc độ phủ trong hình tổng quan.',
 'dau_vao': 'ax, nhan, so, title, mau; dùng self và n từ hàm ngoài (closure).',
 'dau_ra': 'None; cập nhật Axes được truyền.',
 'tai_sao_chon': 'Tái sử dụng hai lần trong một hình, giữ phạm vi helper ở chỗ dùng.',
 'neu_thieu': 'Hai ô đầu không vẽ được nếu lời gọi còn nguyên; không ảnh hưởng công thức ở PhanTichJFK.',
 'diem_can_nho': ''}
SO_TAY['bieu_do.BoBieuDo._tong_quan_bat_loi.ngang']["source"] = r'''
def ngang(ax, nhan, so, title, mau):
    y = np.arange(len(nhan))
    bars = ax.barh(y, so, color=mau, height=0.58)
    ax.set_yticks(y, nhan)
    ax.invert_yaxis()
    ax.set_xlim(0, max(1, max(so)) * 1.48)
    ax.bar_label(bars, labels=[f"{self._so_dep(v)} ({100*v/n:.1f}%)" for v in so],
                 padding=4, fontsize=8)
    ax.set_title(title, loc="left", fontsize=11, weight="bold", pad=13)
    ax.set_xlabel("Số chuyến • % trên toàn bộ lịch bay", fontsize=8)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v/1000:g}k"))
    ax.grid(False)
    ax.grid(axis="x", color=MAU_LUOI, linewidth=0.7)
'''

# ========================================================================================
# bieu_do.BoBieuDo._doi_chieu_cung_lich | Quy | src/flight_weather/bieu_do.py:529
SO_TAY['bieu_do.BoBieuDo._doi_chieu_cung_lich'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 529,
 'loai': 'ham',
 'nguoi': 'Quy',
 'tac_dung': 'Vẽ hai điểm nối nhau: chênh lệch thô và chênh lệch cùng lịch cho từng phép so sánh.',
 'dau_vao': 't: bảng 04_so_sanh/cung_thang_gio.',
 'dau_ra': 'None; vẽ ô ghép hoặc lưu hình đơn 33_doi_chieu_cung_lich.',
 'tai_sao_chon': 'Đặt hai ước lượng mô tả trên một trục điểm phần trăm; nhãn cho biết phần mẫu có nền.',
 'neu_thieu': 'Mất ô/hình tương ứng nếu bỏ lời gọi; bảng phân tích gốc vẫn giữ nguyên.',
 'diem_can_nho': 'Không coi độ giảm chênh lệch là chứng minh loại hết nhiễu.'}
SO_TAY['bieu_do.BoBieuDo._doi_chieu_cung_lich']["source"] = r'''
def _doi_chieu_cung_lich(self, t):
    if t is None:
        return
    t = t.dropna(subset=["chenh_tho_diem_pct", "chenh_cung_lich_diem_pct"])
    if t.empty:
        return
    fig, ax = self._khung("Chênh lệch thô và sau đối chiếu cùng lịch", "", "")
    fig.subplots_adjust(left=0.37, right=0.95, bottom=0.22)
    y = np.arange(len(t))
    for i, (_, row) in enumerate(t.iterrows()):
        ax.plot([row.chenh_tho_diem_pct, row.chenh_cung_lich_diem_pct], [i, i],
                color=MAU_VIEN, linewidth=3, zorder=1)
        ax.annotate(f"{row.chenh_cung_lich_diem_pct:+.2f}",
                    (row.chenh_cung_lich_diem_pct, i),
                    xytext=(6, 5), textcoords="offset points", fontsize=8)
    ax.scatter(t.chenh_tho_diem_pct, y, color=self.mau[2], s=48,
               label="Thô", zorder=3)
    ax.scatter(t.chenh_cung_lich_diem_pct, y, color=self.mau[1], s=48,
               label="Cùng năm-tháng và giờ", zorder=3)
    nhan = [fill(row.so_sanh, 25) +
            f"\nn={self._so_dep(row.n_xet_co_doi_chieu)}/{self._so_dep(row.n_nhom_xet)}"
            for _, row in t.iterrows()]
    ax.set_yticks(y, nhan)
    ax.tick_params(axis="y", labelsize=7)
    ax.invert_yaxis()
    lo = min(0, t[["chenh_tho_diem_pct", "chenh_cung_lich_diem_pct"]].min().min())
    hi = max(1, t[["chenh_tho_diem_pct", "chenh_cung_lich_diem_pct"]].max().max())
    ax.set_xlim(lo-0.7, hi*1.2)
    ax.axvline(0, color=MAU_TRUNG_TINH, linewidth=1)
    ax.grid(False)
    ax.grid(axis="x", color=MAU_LUOI)
    ax.set_xlabel("Chênh lệch tỷ lệ trễ (điểm phần trăm)\n"
                  "n = chuyến xét có đối chiếu / toàn bộ chuyến xét", fontsize=8)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1), frameon=False, fontsize=8)
    self._luu(fig, "33_doi_chieu_cung_lich")
'''

# ========================================================================================
# bieu_do.BoBieuDo._hang_cung_lich | Tri | src/flight_weather/bieu_do.py:565
SO_TAY['bieu_do.BoBieuDo._hang_cung_lich'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 565,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Vẽ chênh lệch tỷ lệ trễ của từng hãng so với nền hãng khác cùng lịch.',
 'dau_vao': 't: bảng 05_hang_bay/so_voi_hang_khac.',
 'dau_ra': 'None; vẽ ô ghép hoặc lưu hình đơn 34_hang_cung_lich.',
 'tai_sao_chon': 'Thanh hai phía đường 0 cho thấy cao/thấp hơn nền đã tính.',
 'neu_thieu': 'Mất ô/hình tương ứng nếu bỏ lời gọi; bảng phân tích gốc vẫn giữ nguyên.',
 'diem_can_nho': 'Màu chỉ dấu của chênh lệch; không tự tính lại nền trong hàm vẽ.'}
SO_TAY['bieu_do.BoBieuDo._hang_cung_lich']["source"] = r'''
def _hang_cung_lich(self, t):
    if t is None:
        return
    t = t.dropna(subset=["chenh_diem_pct"]).sort_values("chenh_diem_pct")
    if t.empty:
        return
    fig, ax = self._khung("Hãng so với các hãng khác cùng lịch", "", "")
    fig.subplots_adjust(left=0.18, right=0.93, bottom=0.24)
    y = np.arange(len(t))
    bars = ax.barh(y, t.chenh_diem_pct,
                   color=[self.mau[4] if v < 0 else self.mau[1] for v in t.chenh_diem_pct])
    ax.set_yticks(y, [f"{r.Reporting_Airline}\nn={self._so_dep(r.so_chuyen)}"
                     for _, r in t.iterrows()])
    ax.tick_params(axis="y", labelsize=7)
    ax.invert_yaxis()
    ax.bar_label(bars, fmt="%+.1f", padding=4, fontsize=8)
    ax.axvline(0, color=MAU_CHU_PHU, linewidth=1)
    ax.set_xlim(min(0, t.chenh_diem_pct.min())*1.3,
                max(1, t.chenh_diem_pct.max())*1.3)
    ax.grid(False)
    ax.grid(axis="x", color=MAU_LUOI)
    ax.set_xlabel("Chênh lệch (điểm phần trăm)\n"
                  "Xanh: thấp hơn nền; hồng: cao hơn nền các hãng khác", fontsize=8)
    self._luu(fig, "34_hang_cung_lich")
'''

# ========================================================================================
# bieu_do.BoBieuDo._thoi_tiet_tung_hang | Quy | src/flight_weather/bieu_do.py:590
SO_TAY['bieu_do.BoBieuDo._thoi_tiet_tung_hang'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 590,
 'loai': 'ham',
 'nguoi': 'Quy',
 'tac_dung': 'Vẽ cặp tỷ lệ tham chiếu/bất lợi theo hãng và vòng đánh dấu ít mẫu.',
 'dau_vao': 't: bảng 04_so_sanh/chenh_lech_hang.',
 'dau_ra': 'None; vẽ ô ghép hoặc lưu hình đơn 35_thoi_tiet_tung_hang.',
 'tai_sao_chon': 'Nhìn khác biệt trong từng hãng thay vì chỉ toàn sân bay.',
 'neu_thieu': 'Mất ô/hình tương ứng nếu bỏ lời gọi; bảng phân tích gốc vẫn giữ nguyên.',
 'diem_can_nho': 'So sánh trong hãng này chưa ghép cùng năm-tháng/giờ.'}
SO_TAY['bieu_do.BoBieuDo._thoi_tiet_tung_hang']["source"] = r'''
def _thoi_tiet_tung_hang(self, t):
    if t is None:
        return
    t = t.dropna(subset=["tre_tham_chieu_pct", "tre_bat_loi_pct"])
    t = t.sort_values("chenh_diem_pct")
    if t.empty:
        return
    fig, ax = self._khung("Chênh lệch thời tiết có giống nhau ở mọi hãng?", "", "")
    fig.subplots_adjust(left=0.29, right=0.94, bottom=0.23)
    y = np.arange(len(t))
    for i, (_, row) in enumerate(t.iterrows()):
        ax.plot([row.tre_tham_chieu_pct, row.tre_bat_loi_pct], [i, i],
                color=MAU_VIEN, linewidth=3)
    for cot, nhan, mau in [("tre_tham_chieu_pct", "Tham chiếu", self.mau[0]),
                           ("tre_bat_loi_pct", "Bất lợi", self.mau[1])]:
        ax.scatter(t[cot], y, s=46, color=mau, label=nhan, zorder=3)
    for i, (_, row) in enumerate(t.iterrows()):
        if row.mau_nho:
            ax.scatter([row.tre_tham_chieu_pct, row.tre_bat_loi_pct], [i, i],
                       s=100, facecolors="none", edgecolors=MAU_CHU, zorder=4)
    ax.set_yticks(y, [f"{r.Reporting_Airline}: {self._so_dep(r.n_bat_loi)}/"
                     f"{self._so_dep(r.n_tham_chieu)}" for _, r in t.iterrows()])
    ax.tick_params(axis="y", labelsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, max(1, t[["tre_tham_chieu_pct", "tre_bat_loi_pct"]].max().max())*1.13)
    ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.grid(False)
    ax.grid(axis="x", color=MAU_LUOI)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1), frameon=False, fontsize=8, ncol=2)
    ax.set_xlabel("Tỷ lệ trễ (%) • nhãn hãng: n bất lợi / n tham chiếu\n"
                  "Vòng đen: ít mẫu; so sánh trong hãng chưa đối chiếu lịch", fontsize=8)
    self._luu(fig, "35_thoi_tiet_tung_hang")
'''

# ========================================================================================
# bieu_do.BoBieuDo._chenh_theo_gio | Quy | src/flight_weather/bieu_do.py:623
SO_TAY['bieu_do.BoBieuDo._chenh_theo_gio'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 623,
 'loai': 'ham',
 'nguoi': 'Quy',
 'tac_dung': 'Vẽ chênh lệch bất lợi-tram chiếu theo giờ địa phương, đánh dấu ít mẫu.',
 'dau_vao': 't: bảng 04_so_sanh/chenh_lech_gio.',
 'dau_ra': 'None; vẽ ô ghép hoặc lưu hình đơn 36_chenh_theo_gio.',
 'tai_sao_chon': 'Giữ dấu âm/dương và đường 0 để đọc khoảng cách hai nhóm.',
 'neu_thieu': 'Mất ô/hình tương ứng nếu bỏ lời gọi; bảng phân tích gốc vẫn giữ nguyên.',
 'diem_can_nho': 'So sánh trong giờ chưa đối chiếu cùng năm-tháng.'}
SO_TAY['bieu_do.BoBieuDo._chenh_theo_gio']["source"] = r'''
def _chenh_theo_gio(self, t):
    if t is None:
        return
    t = t.dropna(subset=["chenh_diem_pct"]).sort_values("local_hour")
    if t.empty:
        return
    fig, ax = self._khung("Khoảng cách hai nhóm thời tiết theo giờ", "", "Điểm phần trăm")
    bars = ax.bar(t.local_hour, t.chenh_diem_pct,
                  color=[self.mau[4] if v < 0 else self.mau[1] for v in t.chenh_diem_pct])
    for bar, nho in zip(bars, t.mau_nho):
        if nho:
            bar.set_hatch("///")
            bar.set_edgecolor("white")
    du = t.loc[~t.mau_nho]
    if not du.empty:
        row = du.loc[du.chenh_diem_pct.idxmax()]
        ax.annotate(f"{row.chenh_diem_pct:+.2f} đpt\nn bất lợi={self._so_dep(row.n_bat_loi)}",
                    (row.local_hour, row.chenh_diem_pct),
                    xytext=(-50, 18), textcoords="offset points", fontsize=8,
                    arrowprops={"arrowstyle": "-", "color": MAU_CHU_PHU})
    ax.axhline(0, color=MAU_CHU_PHU, linewidth=1)
    ax.set_xticks(t.local_hour, [f"{int(v):02d}h" for v in t.local_hour], rotation=50)
    ax.tick_params(axis="x", labelsize=7)
    ax.set_ylim(min(0, t.chenh_diem_pct.min())-1.5,
                max(1, t.chenh_diem_pct.max())*1.45)
    ax.set_xlabel("Giờ địa phương • bất lợi − tham chiếu\n"
                  "So sánh trong giờ, chưa đối chiếu cùng năm-tháng", fontsize=8)
    self._luu(fig, "36_chenh_theo_gio")
'''

# ========================================================================================
# bieu_do.BoBieuDo._quanh_moc_gio | Quy | src/flight_weather/bieu_do.py:652
SO_TAY['bieu_do.BoBieuDo._quanh_moc_gio'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 652,
 'loai': 'ham',
 'nguoi': 'Quy',
 'tac_dung': 'Vẽ tỷ lệ trễ cùng mức bất lợi quanh mốc, hoặc vẽ tỷ lệ hủy khi huy=True.',
 'dau_vao': 't: bảng 10_ngay/quanh_gio_bat_loi; huy=False mặc định.',
 'dau_ra': 'None; vẽ ô ghép hoặc lưu hình đơn 37_quanh_moc_gio hoặc 37_quanh_moc_huy.',
 'tai_sao_chon': 'Dùng cùng bảng cho hai góc nhìn nhưng ghi đúng mẫu số mỗi chỉ tiêu.',
 'neu_thieu': 'Mất ô/hình tương ứng nếu bỏ lời gọi; bảng phân tích gốc vẫn giữ nguyên.',
 'diem_can_nho': 'so_moc có thể thay đổi theo độ lệch; không được nói tất cả điểm đều cùng mẫu.'}
SO_TAY['bieu_do.BoBieuDo._quanh_moc_gio']["source"] = r'''
def _quanh_moc_gio(self, t, huy=False):
    cot = "ty_le_huy_pct" if huy else "ty_le_cham_pct"
    if t is None or t[cot].isna().all():
        return
    t = t.sort_values("lech_gio")
    title = ("Hủy chuyến và số mốc quan sát được" if huy
             else "Thời tiết và trễ biến đổi khác nhịp")
    fig, ax = self._khung(title, "", "Tỷ lệ (%)")
    if huy:
        ax.plot(t.lech_gio, t.ty_le_huy_pct, color=self.mau[2], marker="o",
                linewidth=2.5, label="Hủy / lịch bay")
        for _, row in t.iterrows():
            ax.annotate(f"n={int(row.so_moc)}", (row.lech_gio, row.ty_le_huy_pct),
                        xytext=(0, 9), textcoords="offset points", ha="center", fontsize=7)
        ax.set_ylim(0, max(1, t.ty_le_huy_pct.max())*1.45)
    else:
        for col, nhan, color in [("bat_loi_pct", "Bất lợi / chuyến đủ ba số đo", self.mau[1]),
                                 ("ty_le_cham_pct", "Trễ / chuyến đủ độ trễ", self.mau[0])]:
            ax.plot(t.lech_gio, t[col], color=color, marker="o", linewidth=2.5, label=nhan)
        ax.set_ylim(0, 105)
    ax.axvline(0, color=MAU_CHU_PHU, linestyle="--", linewidth=1.2)
    ax.set_xticks(t.lech_gio, [f"{int(v):+d}" for v in t.lech_gio])
    ax.set_xlabel("Giờ so với mốc bất lợi (0)\n"
                  "n = số mốc còn quan sát được; mẫu thay đổi theo độ lệch", fontsize=8)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1), frameon=False, fontsize=8)
    self._luu(fig, "37_quanh_moc_huy" if huy else "37_quanh_moc_gio")
'''

# ========================================================================================
# bieu_do.BoBieuDo._truoc_trong_sau | Quy | src/flight_weather/bieu_do.py:679
SO_TAY['bieu_do.BoBieuDo._truoc_trong_sau'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 679,
 'loai': 'ham',
 'nguoi': 'Quy',
 'tac_dung': 'Vẽ đường tỷ lệ trễ từng ngày mốc, hoặc heatmap mức bất lợi khi thoi_tiet=True.',
 'dau_vao': 't: bảng 10_ngay/truoc_trong_sau; thoi_tiet=False mặc định.',
 'dau_ra': 'None; vẽ ô ghép hoặc lưu hình đơn 38_su_kien_tre hoặc 38_su_kien_thoi_tiet.',
 'tai_sao_chon': 'Đường cho diễn biến từng sự kiện; heatmap cho bối cảnh thời tiết cùng cửa sổ.',
 'neu_thieu': 'Mất ô/hình tương ứng nếu bỏ lời gọi; bảng phân tích gốc vẫn giữ nguyên.',
 'diem_can_nho': 'Đường trễ mask mẫu nhỏ; các ngày được chọn vì bất lợi cao, không phải mẫu thí nghiệm '
                 'ngẫu nhiên.'}
SO_TAY['bieu_do.BoBieuDo._truoc_trong_sau']["source"] = r'''
def _truoc_trong_sau(self, t, thoi_tiet=False):
    if t is None or t.empty:
        return
    t = t.copy()
    t["ngay_moc"] = pd.to_datetime(t.ngay_moc)
    title = "Mức bất lợi quanh những ngày được chọn" if thoi_tiet else (
        "Tỷ lệ trễ trước, trong và sau từng ngày mốc")
    fig, ax = self._khung(title, "Ngày so với mốc", "Tỷ lệ trễ (%)")
    fig.subplots_adjust(bottom=0.23)
    if thoi_tiet:
        mat = t.pivot(index="ngay_moc", columns="lech_ngay", values="bat_loi_pct")
        ax.grid(False)
        anh = ax.imshow(mat.to_numpy(dtype=float), cmap=THANG_MAU_THOI_TIET, aspect="auto",
                        vmin=0, vmax=100)
        ax.set_xticks(range(len(mat.columns)), [f"{int(v):+d}" for v in mat.columns])
        ax.set_yticks(range(len(mat)), [v.strftime("%d/%m/%Y") for v in mat.index])
        ax.set_ylabel("Ngày mốc được chọn", fontsize=9)
        for i in range(len(mat)):
            for j in range(len(mat.columns)):
                v = mat.iloc[i, j]
                if pd.notna(v):
                    ax.text(j, i, f"{v:.0f}%", ha="center", va="center", fontsize=9,
                            color="white" if v > 60 else "black")
        fig.colorbar(anh, ax=ax, label="% chuyến đủ ba số đo gặp bất lợi",
                     fraction=0.04, pad=0.025)
    else:
        for i, (ngay, g) in enumerate(t.groupby("ngay_moc", sort=True)):
            y = g.ty_le_cham_pct.mask(g.mau_tre_nho)
            ax.plot(g.lech_ngay, y, marker="o", linewidth=2.4,
                    color=self.mau[i % len(self.mau)], label=ngay.strftime("%d/%m/%Y"))
            moc = g.loc[g.lech_ngay.eq(0) & ~g.mau_tre_nho]
            if not moc.empty:
                r = moc.iloc[0]
                ax.annotate(f"{r.ty_le_cham_pct:.1f}% (n={int(r.co_du_lieu_tre)})",
                            (0, r.ty_le_cham_pct), xytext=(5, -17 if i % 2 else 8),
                            textcoords="offset points", fontsize=7,
                            color=self.mau[i % len(self.mau)])
        ax.axvline(0, color=MAU_CHU_PHU, linestyle="--", linewidth=1)
        ax.set_xticks(sorted(t.lech_ngay.unique()))
        ax.set_ylim(0, max(1, t.ty_le_cham_pct.max())*1.35)
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1), ncol=3,
                  frameon=False, fontsize=8)
    ax.set_xlabel("Ngày so với ngày mốc (0)\n"
                  "Chọn ngày có tỷ lệ bất lợi cao; cửa sổ không chồng nhau", fontsize=8)
    self._luu(fig, "38_su_kien_thoi_tiet" if thoi_tiet else "38_su_kien_tre")
'''

# ========================================================================================
# bieu_do.BoBieuDo._ve_ghep | Duy | src/flight_weather/bieu_do.py:725
SO_TAY['bieu_do.BoBieuDo._ve_ghep'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 725,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Khai báo các nhóm ô, gọi lại helper trong SubFigure và lưu các hình insight có dữ liệu.',
 'dau_vao': 'b: dict bảng từ PhanTichJFK.tao_bang().',
 'dau_ra': 'None; thêm hình insight vào self.tep; khôi phục _khung_ghep=None trong finally.',
 'tai_sao_chon': 'Lưu cặp (hàm, tuple đối số) rồi ham(*args) để tái dùng biểu đồ; vẽ lại trên vector '
                 'Matplotlib thay vì ghép ảnh PNG.',
 'neu_thieu': 'Chế độ mặc định ghep không có bộ hình insight; chế độ don vẫn có thể chạy nếu bỏ nhánh gọi '
              'tương ứng.',
 'diem_can_nho': 'finally phải trả trạng thái ghép về None để _luu thực sự lưu hình lớn. _o_co_du_lieu '
                 'phân biệt ô rỗng với ô đã vẽ; có tối đa 10 hình, không cam kết mọi mẫu đều đủ 10.'}
SO_TAY['bieu_do.BoBieuDo._ve_ghep']["source"] = r'''
def _ve_ghep(self, b):
    # Mỗi ô gọi lại hàm vẽ từ bảng gốc, không ghép ảnh PNG đã xuất.
    # Cấu trúc: phương thức, tham số của phương thức đó.
    def cot(tep, khoa, chi_so, tieu_de, truc, don_vi="Tỷ lệ trễ (%)"):
        return (self._cot, ("", b.get(tep), khoa, chi_so,
                            tieu_de, truc, don_vi, don_vi))

    def duong(tep, khoa, tieu_de, truc, nhom=None):
        return (self._duong, ("", b.get(tep), khoa, tieu_de, truc, nhom))

    def ngang(t, khoa, chi_so, tieu_de, don_vi):
        return (self._ngang, ("", t, khoa, chi_so, tieu_de, don_vi))

    w = "03_thoi_tiet/"
    g = "02_thoi_gian/"
    self._tong_quan_bat_loi(b)
    nhom = [
        ("insight_02_hien_tuong", "Một hiện tượng, nhiều khía cạnh vận hành",
         "Đọc trễ, hủy, mức trễ cạnh phân bố hiện tượng chính theo tháng.", [
            cot(w + "hien_tuong", "hien_tuong", "ty_le_cham_pct",
                "Tỷ lệ trễ khởi hành", "Hiện tượng"),
            cot(w + "hien_tuong", "hien_tuong", "ty_le_huy_pct",
                "Tỷ lệ hủy trên lịch bay", "Hiện tượng", "Tỷ lệ hủy (%)"),
            cot(w + "hien_tuong", "hien_tuong", "phut_cham_tb",
                "Số phút trễ trung bình", "Hiện tượng", "Phút / chuyến"),
            (self._thoi_tiet_thang, (b.get(w + "hien_tuong_theo_thang"),)),
        ]),
    ]
    cac_nguong = [
        ("luong_mua", "muc_p01i", "Lượng giáng thủy", "Inch trong giờ qua"),
        ("tam_nhin", "muc_vsby", "Tầm nhìn", "Dặm"),
        ("toc_do_gio", "muc_sknt", "Tốc độ gió", "Knot"),
        ("gio_giat", "muc_gust", "Gió giật", "Knot"),
        ("nhiet_do", "muc_tmpf", "Nhiệt độ", "°F"),
        ("tran_may", "muc_tran_may_ft", "Trần mây", "Feet"),
    ]
    nhom.append(("insight_03_nguong_thoi_tiet", "Các ngưỡng thời tiết và tỷ lệ trễ",
                 "Cùng chỉ tiêu tỷ lệ trễ; mỗi ô giữ đơn vị của yếu tố thời tiết.",
                 [cot(w + tep, khoa, "ty_le_cham_pct", ten, truc)
                  for tep, khoa, ten, truc in cac_nguong]))
    nhom.append(("insight_04_thoi_gian", "Trễ khởi hành qua các lớp thời gian",
                 "Đối chiếu theo tháng, từng giờ khởi hành, mùa và thứ trong tuần.", [
        duong(g + "nam_thang", "nam_thang", "Diễn biến trong kỳ nghiên cứu", "Năm–tháng"),
        (self._gio_tung_gio, (b.get(g + "gio"),)),
        cot(g + "mua", "mua_nam", "ty_le_cham_pct", "So sánh các mùa", "Mùa"),
        cot(g + "thu", "thu", "ty_le_cham_pct", "Nhịp theo thứ trong tuần",
            "1 = thứ Hai; 7 = Chủ nhật"),
    ]))
    nhom.append(("insight_05_gio_khoi_hanh", "Giờ khởi hành trong bối cảnh thời tiết",
                 "Ma trận chỉ vị trí tháng–giờ; đường biểu diễn giúp đối chiếu hai nhóm.", [
        (self._ma_tran, (b[g + "gio_thang"],)),
        duong(g + "gio", "local_hour", "Tỷ lệ trễ chung theo giờ", "Giờ địa phương"),
        duong(w + "gio_bat_loi", "local_hour", "Hai nhóm thời tiết theo giờ",
              "Giờ địa phương", "bat_loi"),
        cot(w + "dieu_kien_bay", "dieu_kien_bay", "ty_le_cham_pct",
            "Đối chiếu theo điều kiện bay", "VFR → LIFR: hạn chế tăng dần"),
    ]))
    t = b.get("06_diem_den/tong_hop")
    if t is not None:
        t = t.nlargest(self.pt.a["top_diem_den"], "so_chuyen_lich")
    nhom.append(("insight_06_hang_va_tuyen", "Hãng bay và các tuyến nhiều lịch bay",
                 "Tỷ lệ trễ và hủy có mẫu số riêng; đối chiếu thêm lịch bay khi diễn giải.", [
        ngang(b.get("05_hang_bay/tong_hop"), "Reporting_Airline", "ty_le_cham_pct",
              "Tỷ lệ trễ theo hãng", "Tỷ lệ trễ (%)"),
        ngang(b.get("05_hang_bay/tong_hop"), "Reporting_Airline", "ty_le_huy_pct",
              "Tỷ lệ hủy theo hãng", "Tỷ lệ hủy (%)"),
        ngang(t, "Dest", "ty_le_cham_pct", "Tuyến nhiều lịch bay nhất", "Tỷ lệ trễ (%)"),
    ]))
    t = b.get("08_nguyen_nhan_bts/theo_nam")
    if t is not None:
        ma = self.pt.a["nguyen_nhan"]
        t = t.melt(id_vars="Year", value_vars=[c + "_pct" for c in ma],
                   var_name="nguyen_nhan", value_name="ty_trong")
        t["nguyen_nhan"] = t.nguyen_nhan.str.removesuffix("_pct").map(ma)
    nhom.append(("insight_07_nguyen_nhan", "Hai cách đọc nguyên nhân trong BTS",
                 "Lý do hủy và phút trễ khi đến là hai loại kết quả khác nhau.", [
        ngang(b.get("08_nguyen_nhan_bts/co_cau"), "nguyen_nhan", "ty_trong_phut_pct",
              "Cơ cấu tổng phút trễ khi đến", "Tỷ trọng phút (%)"),
        (self._co_cau, ("", b.get("07_huy/ly_do_theo_Year"), "Year", "ly_do",
                       "ty_trong_pct", "Lý do hủy qua các năm", "Trong số chuyến hủy")),
        (self._co_cau, ("", t, "Year", "nguyen_nhan", "ty_trong",
                       "Phút trễ khi đến qua các năm", "Trong tổng phút được phân bổ")),
    ]))
    t = b.get("10_ngay/nhieu_tre")
    if t is not None:
        t = t.head(10).copy()
        t["FlightDate"] = pd.to_datetime(t.FlightDate).dt.strftime("%d/%m/%Y")
    tap_trung = b.get("10_ngay/tap_trung")
    if tap_trung is not None:
        tap_trung = tap_trung.copy()
        tap_trung["top_ngay_pct"] = tap_trung.top_ngay_pct.map(lambda v: f"Top {v:g}% ngày")
    nhom.append(("insight_08_muc_do_va_ngay", "Độ dài trễ và những ngày tập trung trễ",
                 "Phân bố số chuyến khác với tỷ trọng tổng phút trễ; đọc cả hai.", [
        ngang(b.get("01_tong_quan/phan_phoi_muc_tre"), "muc_phut", "ty_trong_chuyen_pct",
              "Phân bố số chuyến theo số phút trễ", "Tỷ trọng chuyến (%)"),
        ngang(tap_trung, "top_ngay_pct", "ty_trong_phut_pct",
              "Tổng phút trễ tập trung ở nhóm ngày nào?", "Tỷ trọng phút (%)"),
        ngang(t, "FlightDate", "ty_le_cham_pct",
              "Các ngày có tỷ lệ trễ cao (đủ mẫu)", "Tỷ lệ trễ (%)"),
        duong("10_ngay/quanh_gio_bat_loi", "lech_gio",
              "Quanh mốc giờ thời tiết bất lợi", "Số giờ so với mốc bất lợi"),
    ]))
    cung_lich = b.get("04_so_sanh/cung_thang_gio")
    ghi_chu_lich = ("Đối chiếu cùng năm-tháng và giờ; "
                    "chưa loại hết khác biệt hãng, tuyến và vận hành.")
    if cung_lich is not None:
        dong = cung_lich.loc[cung_lich.so_sanh.eq("Bất lợi so với tham chiếu")]
        if not dong.empty:
            r = dong.iloc[0]
            ghi_chu_lich = (f"Bất lợi − tham chiếu: {r.chenh_tho_diem_pct:+.2f} đpt (thô) → "
                            f"{r.chenh_cung_lich_diem_pct:+.2f} đpt (cùng năm-tháng và giờ).")
    nhom.append(("insight_09_doi_chieu_cung_lich", "Khác biệt còn lại khi đối chiếu cùng lịch",
                 ghi_chu_lich, [
        (self._doi_chieu_cung_lich, (cung_lich,)),
        (self._hang_cung_lich, (b.get("05_hang_bay/so_voi_hang_khac"),)),
        (self._thoi_tiet_tung_hang, (b.get("04_so_sanh/chenh_lech_hang"),)),
        (self._chenh_theo_gio, (b.get("04_so_sanh/chenh_lech_gio"),)),
    ]))
    quanh_gio = b.get("10_ngay/quanh_gio_bat_loi")
    ghi_chu_moc = "Đọc đồng thời diễn biến quanh mốc giờ và từng trường hợp ngày cụ thể."
    if quanh_gio is not None:
        moc = quanh_gio.loc[quanh_gio.lech_gio.eq(0)]
        sau = quanh_gio.loc[quanh_gio.lech_gio.gt(0)].dropna(subset=["ty_le_cham_pct"])
        if not moc.empty and not sau.empty:
            a = moc.iloc[0]
            z = sau.loc[sau.ty_le_cham_pct.idxmax()]
            ghi_chu_moc = (f"Trễ tại mốc: {a.ty_le_cham_pct:.2f}% → "
                           f"{z.ty_le_cham_pct:.2f}% ở +{int(z.lech_gio)} giờ; "
                           f"bất lợi: {a.bat_loi_pct:.1f}% → {z.bat_loi_pct:.1f}%.")
    nhom.append(("insight_10_quanh_dot_bat_loi", "Quanh mốc bất lợi: trễ có giảm ngay?",
                 ghi_chu_moc, [
        (self._quanh_moc_gio, (quanh_gio,)),
        (self._quanh_moc_gio, (quanh_gio, True)),
        (self._truoc_trong_sau, (b.get("10_ngay/truoc_trong_sau"),)),
        (self._truoc_trong_sau, (b.get("10_ngay/truoc_trong_sau"), True)),
    ]))
    for ten, tieu_de, ghi_chu, cac_o in nhom:
        hang = int(np.ceil(len(cac_o) / 2))
        fig = Figure(figsize=(16, 5.1 * hang + 1.7), facecolor=MAU_NEN)
        dau, than, cuoi = fig.subfigures(
            3, 1, height_ratios=[0.13, 0.78, 0.09], hspace=0
        )
        grid = than.add_gridspec(hang, 2, hspace=0.045, wspace=0.035)
        dau.text(0.035, 0.80, tieu_de, fontsize=23, weight="bold",
                 color=MAU_CHU, va="top")
        dau.text(0.035, 0.35, ghi_chu, fontsize=11, color=MAU_CHU_PHU, va="top")
        co_du_lieu = False
        try:
            for i, (ham, args) in enumerate(cac_o):
                o = grid[i // 2, :] if len(cac_o) % 2 and i == len(cac_o) - 1 else (
                    grid[i // 2, i % 2])
                self._khung_ghep = than.add_subfigure(o, facecolor="white")
                self._o_co_du_lieu = False
                ham(*args)
                if not self._o_co_du_lieu:
                    self._khung_ghep.text(0.5, 0.5, "Không có dữ liệu phù hợp cho ô này",
                                          ha="center", color=MAU_CHU_PHU, fontsize=11)
                co_du_lieu |= self._o_co_du_lieu
        finally:
            self._khung_ghep = None
        d = self.pt.df
        cuoi.text(0.035, 0.70,
                 f"{self.pt.ch.san_bay} | {d.Year.min()}–{d.Year.max()} | BTS × IEM   •   "
                 f"Trễ ≥ {self.pt.a['tre_phut']} phút / chuyến không hủy có độ trễ; "
                 "hủy / toàn bộ lịch bay.", fontsize=10, color=MAU_CHU_PHU)
        note = (f"Gạch chéo: mẫu trễ < {self.pt.a['mau_nho']} chuyến. "
                "Ô trắng ma trận: thiếu/ít mẫu. So sánh mô tả, không suy ra nhân quả.")
        if ten == "insight_09_doi_chieu_cung_lich":
            note = ("Chỉ ô 1–2 đối chiếu cùng lịch; ô 3–4 so sánh trong hãng/giờ. "
                    "Đpt = điểm phần trăm. Đối chiếu mô tả, không phải tác động nhân quả.")
        elif ten == "insight_10_quanh_dot_bat_loi":
            note = ("Số mốc thay đổi theo độ lệch giờ; các ngày được chọn có mức bất lợi cao. "
                    "Không có nhóm chứng và chưa tách ảnh hưởng của lịch bay.")
        cuoi.text(0.035, 0.30, note, fontsize=10, color=MAU_CHU_PHU)
        if co_du_lieu:
            self._luu(fig, ten)
        else:
            fig.clear()
'''

# ========================================================================================
# bieu_do.BoBieuDo._ve_ghep.cot | Duy | src/flight_weather/bieu_do.py:728
SO_TAY['bieu_do.BoBieuDo._ve_ghep.cot'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 728,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Hàm lồng đóng gói một công việc vẽ, chưa thực hiện vẽ ngay.',
 'dau_vao': 'tep, khoa, chi_so, tieu_de, truc, don_vi; dùng b/self của hàm ngoài khi cần.',
 'dau_ra': 'tuple (bound method self._cot, tuple đối số).',
 'tai_sao_chon': 'Gom định nghĩa ô ngắn gọn; hàm là đối tượng có thể lưu trong list và gọi sau bằng '
                 'ham(*args).',
 'neu_thieu': 'Danh sách ô không đóng gói được nếu còn lời gọi helper này; phải viết tuple bằng tay để '
              'thay thế.',
 'diem_can_nho': 'Phân biệt return mô tả công việc với gọi helper vẽ ngay; tuple này không phải Figure hay '
                 'đường dẫn PNG.'}
SO_TAY['bieu_do.BoBieuDo._ve_ghep.cot']["source"] = r'''
def cot(tep, khoa, chi_so, tieu_de, truc, don_vi="Tỷ lệ trễ (%)"):
    return (self._cot, ("", b.get(tep), khoa, chi_so,
                        tieu_de, truc, don_vi, don_vi))
'''

# ========================================================================================
# bieu_do.BoBieuDo._ve_ghep.duong | Duy | src/flight_weather/bieu_do.py:732
SO_TAY['bieu_do.BoBieuDo._ve_ghep.duong'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 732,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Hàm lồng đóng gói một công việc vẽ, chưa thực hiện vẽ ngay.',
 'dau_vao': 'tep, khoa, tieu_de, truc, nhom; dùng b/self của hàm ngoài khi cần.',
 'dau_ra': 'tuple (bound method self._duong, tuple đối số).',
 'tai_sao_chon': 'Gom định nghĩa ô ngắn gọn; hàm là đối tượng có thể lưu trong list và gọi sau bằng '
                 'ham(*args).',
 'neu_thieu': 'Danh sách ô không đóng gói được nếu còn lời gọi helper này; phải viết tuple bằng tay để '
              'thay thế.',
 'diem_can_nho': 'Phân biệt return mô tả công việc với gọi helper vẽ ngay; tuple này không phải Figure hay '
                 'đường dẫn PNG.'}
SO_TAY['bieu_do.BoBieuDo._ve_ghep.duong']["source"] = r'''
def duong(tep, khoa, tieu_de, truc, nhom=None):
    return (self._duong, ("", b.get(tep), khoa, tieu_de, truc, nhom))
'''

# ========================================================================================
# bieu_do.BoBieuDo._ve_ghep.ngang | Duy | src/flight_weather/bieu_do.py:735
SO_TAY['bieu_do.BoBieuDo._ve_ghep.ngang'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 735,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Hàm lồng đóng gói một công việc vẽ, chưa thực hiện vẽ ngay.',
 'dau_vao': 't, khoa, chi_so, tieu_de, don_vi; dùng b/self của hàm ngoài khi cần.',
 'dau_ra': 'tuple (bound method self._ngang, tuple đối số).',
 'tai_sao_chon': 'Gom định nghĩa ô ngắn gọn; hàm là đối tượng có thể lưu trong list và gọi sau bằng '
                 'ham(*args).',
 'neu_thieu': 'Danh sách ô không đóng gói được nếu còn lời gọi helper này; phải viết tuple bằng tay để '
              'thay thế.',
 'diem_can_nho': 'Phân biệt return mô tả công việc với gọi helper vẽ ngay; tuple này không phải Figure hay '
                 'đường dẫn PNG.'}
SO_TAY['bieu_do.BoBieuDo._ve_ghep.ngang']["source"] = r'''
def ngang(t, khoa, chi_so, tieu_de, don_vi):
    return (self._ngang, ("", t, khoa, chi_so, tieu_de, don_vi))
'''

# ========================================================================================
# bieu_do.BoBieuDo.ve | Duy | src/flight_weather/bieu_do.py:904
SO_TAY['bieu_do.BoBieuDo.ve'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 904,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Tạo thư mục/danh sách tệp, lấy bảng phân tích và chọn chế độ ghep, don hoặc tat-ca.',
 'dau_vao': 'thu_muc_ra: str | Path; cấu hình bieu_do.kieu_xuat.',
 'dau_ra': 'list[Path] các PNG đã tạo; có tác dụng phụ ghi tệp.',
 'tai_sao_chon': 'Một điểm vào cho toàn bộ bộ vẽ; cache tao_bang giúp giữ cùng số liệu với CSV.',
 'neu_thieu': 'QuyTrinh._bieu_do và wrapper không gọi được chức năng xuất hình.',
 'diem_can_nho': 've đặt self.thu_muc và self.tep trước khi helper _luu dùng. Ghép return sớm; don không '
                 'gọi _ve_ghep; tat-ca chạy cả hai.'}
SO_TAY['bieu_do.BoBieuDo.ve']["source"] = r'''
def ve(self, thu_muc_ra: str | Path) -> list[Path]:
    """Xuất PNG có dữ liệu, cùng mẫu số với các CSV.

    Tham so:
        thu_muc_ra: thư mục duy nhất nhận hình.
    Tra ve:
        Danh sách đường dẫn đã tạo.
    Ngoai le:
        DuLieuError: không thể tổng hợp dữ liệu.
        OSError: đích không ghi được.
    """
    b = self.pt.tao_bang()
    self.thu_muc = Path(thu_muc_ra)
    self.thu_muc.mkdir(parents=True, exist_ok=True)
    self.tep = []
    kieu = self.cfg.get("kieu_xuat", "ghep")
    if kieu == "ghep":
        self._ve_ghep(b)
        return self.tep
    self._so_sanh(b.get("03_thoi_tiet/bat_loi"))
    for ten, cot, nhan, truc_y, chu_giai in [
        ("01_tre", "ty_le_cham_pct", "Tỷ lệ trễ khởi hành", "Tỷ lệ trễ (%)", self.nhan_tre),
        (
            "02_huy",
            "ty_le_huy_pct",
            "Tỷ lệ hủy chuyến",
            "Tỷ lệ hủy (%)",
            "Hủy trên tổng lịch bay",
        ),
        (
            "03_phut",
            "phut_cham_tb",
            "Số phút trễ trung bình",
            "Phút / chuyến",
            "Tính cả chuyến sớm hoặc đúng giờ",
        ),
    ]:
        self._cot(
            ten,
            b.get("03_thoi_tiet/hien_tuong"),
            "hien_tuong",
            cot,
            nhan + " theo hiện tượng thời tiết",
            "Hiện tượng chính",
            truc_y,
            chu_giai,
        )
    for ten, tep, cot, nhan, truc in [
        (
            "04_mua",
            "luong_mua",
            "muc_p01i",
            "lượng giáng thủy",
            "Giáng thủy trong giờ qua (inch)",
        ),
        ("05_tam_nhin", "tam_nhin", "muc_vsby", "tầm nhìn", "Tầm nhìn (dặm)"),
        ("06_gio", "toc_do_gio", "muc_sknt", "tốc độ gió", "Tốc độ gió (knot)"),
        (
            "07_bat_loi",
            "so_yeu_to",
            "so_yeu_to",
            "số yếu tố bất lợi",
            "Số ngưỡng bất lợi đồng thời",
        ),
    ]:
        self._cot(
            ten,
            b.get("03_thoi_tiet/" + tep),
            cot,
            "ty_le_cham_pct",
            "Tỷ lệ trễ theo " + nhan,
            truc,
            "Tỷ lệ trễ (%)",
            self.nhan_tre,
        )
    self._duong(
        "08_dien_bien",
        b["02_thoi_gian/nam_thang"],
        "nam_thang",
        "Tỷ lệ trễ khởi hành qua các tháng",
        "Năm và tháng",
    )
    self._ma_tran(b["02_thoi_gian/gio_thang"])
    self._duong(
        "10_thang_thoi_tiet",
        b.get("03_thoi_tiet/thang_bat_loi"),
        "Month",
        "Tỷ lệ trễ theo tháng và điều kiện thời tiết",
        "Tháng trong năm",
        "bat_loi",
    )
    self._duong(
        "11_gio_khoi_hanh",
        b["02_thoi_gian/gio"],
        "local_hour",
        "Tỷ lệ trễ theo giờ khởi hành dự kiến",
        "Giờ địa phương",
    )
    self._cot(
        "12_hang",
        b["05_hang_bay/tong_hop"].sort_values("ty_le_cham_pct"),
        "Reporting_Airline",
        "ty_le_cham_pct",
        "Tỷ lệ trễ của từng hãng bay",
        "Mã hãng báo cáo",
        "Tỷ lệ trễ (%)",
        self.nhan_tre,
    )
    self._cot(
        "13_nguyen_nhan",
        b.get("08_nguyen_nhan_bts/co_cau"),
        "nguyen_nhan",
        "ty_trong_phut_pct",
        "Cơ cấu số phút trễ khi đến theo BTS",
        "Nguyên nhân",
        "Tỷ trọng (%)",
        "Tỷ trọng trong tổng số phút được phân bổ",
    )
    self._duong(
        "14_quanh_gio_bat_loi",
        b.get("10_ngay/quanh_gio_bat_loi"),
        "lech_gio",
        "Tỷ lệ trễ quanh giờ có thời tiết bất lợi",
        "Số giờ so với mốc bất lợi",
    )
    self._bo_sung(b)
    if kieu == "tat-ca":
        self._ve_ghep(b)
    return self.tep
'''

# ========================================================================================
# bieu_do.ve_bieu_do | Duy | src/flight_weather/bieu_do.py:1035
SO_TAY['bieu_do.ve_bieu_do'] = {'tep': 'src/flight_weather/bieu_do.py',
 'dong': 1035,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Wrapper công khai tạo PhanTichJFK và BoBieuDo rồi gọi ve.',
 'dau_vao': 'df ghép; thu_muc_ra.',
 'dau_ra': 'list[Path] PNG.',
 'tai_sao_chon': 'Cho notebook/test gọi một hàm từ DataFrame tới hình.',
 'neu_thieu': 'Mất API công khai; pipeline đang truyền đối tượng PhanTichJFK trực tiếp cho BoBieuDo.',
 'diem_can_nho': 'Wrapper dùng CauHinh() mặc định và có tính phân tích lại; pipeline tái sử dụng self.pt '
                 'để tránh tạo đối tượng phân tích mới.'}
SO_TAY['bieu_do.ve_bieu_do']["source"] = r'''
def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Vẽ các hình phân tích từ bảng chuyến bay đã ghép.

    Tham so:
        df: bảng chuyến bay đã ghép IEM.
        thu_muc_ra: nơi lưu PNG.
    Tra ve:
        Đường dẫn các hình vừa tạo.
    Ngoai le:
        DuLieuError: không có dữ liệu phân tích.
        ThieuCotError: thiếu cột bắt buộc.
    """
    return BoBieuDo(PhanTichJFK(df, CauHinh())).ve(thu_muc_ra)
'''

# ========================================================================================
# cau_hinh.CauHinh | Duy | src/flight_weather/cau_hinh.py:11
SO_TAY['cau_hinh.CauHinh'] = {'tep': 'src/flight_weather/cau_hinh.py',
 'dong': 11,
 'loai': 'lop',
 'nguoi': 'Duy',
 'tac_dung': 'Đọc, kiểm tra và cung cấp cấu hình thống nhất cho mọi giai đoạn.',
 'dau_vao': 'Đường dẫn YAML, mặc định cau_hinh.yaml.',
 'dau_ra': 'Đối tượng cấu hình; không phải dict dù hỗ trợ ch[ten].',
 'tai_sao_chon': 'Đưa đường dẫn, ngưỡng và màu ra khỏi thuật toán, tránh các bước dùng tham số lệch nhau.',
 'neu_thieu': 'Mọi bộ xử lý hiện nhận/truy cập CauHinh; bỏ lớp phải thay cơ chế cấu hình trong toàn dự án.',
 'diem_can_nho': ''}
SO_TAY['cau_hinh.CauHinh']["source"] = r'''
class CauHinh:
    """Thống nhất tham số giữa các giai đoạn.

    Tham so:
        tep: tệp YAML, mặc định ở gốc kho.
    Tra ve:
        Đối tượng truy cập từng mục theo tên.
    Ngoai le:
        CauHinhError: thiếu tệp, khóa hoặc giá trị sai miền.
    """
'''

# ========================================================================================
# cau_hinh.CauHinh.__init__ | Duy | src/flight_weather/cau_hinh.py:22
SO_TAY['cau_hinh.CauHinh.__init__'] = {'tep': 'src/flight_weather/cau_hinh.py',
 'dong': 22,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Tìm gốc kho từ __file__, đọc yaml.safe_load rồi kiểm tra.',
 'dau_vao': 'tep: str | Path.',
 'dau_ra': 'None; gán goc, tep, _muc; lỗi được bọc thành CauHinhError.',
 'tai_sao_chon': 'safe_load đọc dữ liệu YAML; gốc theo file giúp chạy độc lập cwd.',
 'neu_thieu': 'Đối tượng không có dữ liệu/đường dẫn cấu hình để các bước tiếp theo dùng.',
 'diem_can_nho': 'Đường dẫn đầu vào/đầu ra TRONG YAML bị giới hạn trong kho; bản thân file YAML có thể '
                 'truyền bằng đường dẫn tuyệt đối.'}
SO_TAY['cau_hinh.CauHinh.__init__']["source"] = r'''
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
'''

# ========================================================================================
# cau_hinh.CauHinh.__getitem__ | Duy | src/flight_weather/cau_hinh.py:40
SO_TAY['cau_hinh.CauHinh.__getitem__'] = {'tep': 'src/flight_weather/cau_hinh.py',
 'dong': 40,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': "Cho phép dùng ch['phan_tich'] như truy cập từ điển.",
 'dau_vao': 'ten: tên mục YAML.',
 'dau_ra': 'Giá trị mục tương ứng; có thể là dict, int hoặc kiểu khác thực tế trong YAML.',
 'tai_sao_chon': 'Gói việc báo thiếu mục thành CauHinhError tại một nơi.',
 'neu_thieu': 'Cú pháp ch[...] hiện tại sẽ TypeError nếu bỏ phương thức.',
 'diem_can_nho': ''}
SO_TAY['cau_hinh.CauHinh.__getitem__']["source"] = r'''
def __getitem__(self, ten: str) -> dict | int:
    try:
        return self._muc[ten]
    except KeyError as exc:
        raise CauHinhError(f"Thiếu mục {ten}") from exc
'''

# ========================================================================================
# cau_hinh.CauHinh.san_bay | Duy | src/flight_weather/cau_hinh.py:47
SO_TAY['cau_hinh.CauHinh.san_bay'] = {'tep': 'src/flight_weather/cau_hinh.py',
 'dong': 47,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Lấy và chuẩn hóa mã sân bay bằng strip, upper và bảng ma_san_bay.',
 'dau_vao': 'pham_vi.san_bay và ma_san_bay.',
 'dau_ra': 'str, mặc định JFK; truy cập qua ch.san_bay vì @property.',
 'tai_sao_chon': 'Một quy tắc mã chung cho BTS và IEM, ánh xạ KJFK về JFK.',
 'neu_thieu': 'Các nơi lọc và ghi nhãn đang truy cập ch.san_bay sẽ thiếu thuộc tính; bỏ chuẩn hóa có thể '
              'làm hai mã cùng sân bay không khớp.',
 'diem_can_nho': ''}
SO_TAY['cau_hinh.CauHinh.san_bay']["source"] = r'''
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
'''

# ========================================================================================
# cau_hinh.CauHinh.duong_dan | Duy | src/flight_weather/cau_hinh.py:60
SO_TAY['cau_hinh.CauHinh.duong_dan'] = {'tep': 'src/flight_weather/cau_hinh.py',
 'dong': 60,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': "Giải tên đường dẫn YAML theo gốc kho, chặn đường tuyệt đối, '..' và đường resolve ra ngoài.",
 'dau_vao': 'ten: khóa trong duong_dan.',
 'dau_ra': 'Path; không tạo tệp/thư mục tại đây.',
 'tai_sao_chon': 'Tập trung cách tìm tệp và giới hạn nơi đọc/ghi theo cấu trúc dự án.',
 'neu_thieu': 'Nếu chỉ bỏ kiểm tra, đường dẫn sai có thể ra ngoài kho; nếu bỏ hàm, QuyTrinh không tìm được '
              'nguồn/đích theo giao diện hiện tại.',
 'diem_can_nho': ''}
SO_TAY['cau_hinh.CauHinh.duong_dan']["source"] = r'''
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
'''

# ========================================================================================
# cau_hinh.CauHinh._kiem_tra | Duy | src/flight_weather/cau_hinh.py:79
SO_TAY['cau_hinh.CauHinh._kiem_tra'] = {'tep': 'src/flight_weather/cau_hinh.py',
 'dong': 79,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Kiểm tra cột bắt buộc, múi giờ, năm, seed, DPI, màu, ngưỡng, mốc tăng dần và các đích ghi.',
 'dau_vao': 'self._muc đã đọc từ YAML.',
 'dau_ra': 'None khi đạt; CauHinhError hoặc lỗi được __init__ bọc lại khi sai.',
 'tai_sao_chon': 'Báo tham số sai trước khi đọc dữ liệu lớn hoặc ghi kết quả; ngăn đích trùng/ghi vào '
                 'nguồn.',
 'neu_thieu': 'Cấu hình sai có thể lọt xuống pd.cut, timezone, phép tính hoặc ghi tệp; không có nghĩa mọi '
              'YAML đều hỏng khi bỏ kiểm tra.',
 'diem_can_nho': 'Các mốc điều kiện bay phải có 3 phần tử; khung giờ phải bắt đầu 0 và kết thúc 24; DPI >= '
                 '150.'}
SO_TAY['cau_hinh.CauHinh._kiem_tra']["source"] = r'''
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
'''

# ========================================================================================
# lam_sach.BoLamSach | Tri | src/flight_weather/lam_sach.py:10
SO_TAY['lam_sach.BoLamSach'] = {'tep': 'src/flight_weather/lam_sach.py',
 'dong': 10,
 'loai': 'lop',
 'nguoi': 'Tri',
 'tac_dung': 'Đóng gói chuẩn hóa BTS/IEM, ghi thống kê lỗi tại lúc sửa và ghép thời tiết.',
 'dau_vao': 'Đối tượng CauHinh.',
 'dau_ra': 'Đối tượng; xu_ly trả bảng sạch, ghep trả bảng hợp nhất.',
 'tai_sao_chon': 'Các helper dùng chung cấu hình và bộ đếm; tách làm sạch khỏi I/O.',
 'neu_thieu': 'Không còn quy tắc chuẩn hóa/ghép mà pipeline và API đang dùng.',
 'diem_can_nho': ''}
SO_TAY['lam_sach.BoLamSach']["source"] = r'''
class BoLamSach:
    """Xử lý lỗi và lưu số đếm tại thời điểm sửa từng ô.

    Tham so:
        cau_hinh: quy tắc cho hai nguồn.
    Tra ve:
        Đối tượng làm sạch và ghép.
    Ngoai le:
        DuLieuError: khi nguồn không có dữ liệu hợp lệ.
    """
'''

# ========================================================================================
# lam_sach.BoLamSach.__init__ | Tri | src/flight_weather/lam_sach.py:21
SO_TAY['lam_sach.BoLamSach.__init__'] = {'tep': 'src/flight_weather/lam_sach.py',
 'dong': 21,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Lưu cấu hình cho mọi helper làm sạch.',
 'dau_vao': 'cau_hinh: CauHinh.',
 'dau_ra': 'None; self.ch.',
 'tai_sao_chon': 'Truyền cùng cấu hình giúp mã, định dạng ngày và phạm vi nhất quán.',
 'neu_thieu': 'Các helper truy cập self.ch sẽ thiếu thuộc tính.',
 'diem_can_nho': ''}
SO_TAY['lam_sach.BoLamSach.__init__']["source"] = r'''
def __init__(self, cau_hinh: CauHinh) -> None:
    self.ch = cau_hinh
'''

# ========================================================================================
# lam_sach.BoLamSach._ma | Tri | src/flight_weather/lam_sach.py:24
SO_TAY['lam_sach.BoLamSach._ma'] = {'tep': 'src/flight_weather/lam_sach.py',
 'dong': 24,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Chuẩn hóa giá trị mã: bỏ khoảng trắng, viết hoa, ánh xạ mã sân bay rồi đếm ô thay đổi.',
 'dau_vao': 'bang: DataFrame đang làm sạch; ten: tên cột; dem: dict bộ đếm.',
 'dau_ra': 'None; sửa bang[ten] và dem tại chỗ.',
 'tai_sao_chon': 'Chuẩn hóa tập giá trị duy nhất rồi map lại giảm số thao tác chuỗi lặp trên mã xuất hiện '
                 'nhiều lần.',
 'neu_thieu': "Cùng mã có thể bị tách nhóm hoặc không ghép được do ' jfk ', 'KJFK'; bộ đếm danh mục không "
              'đầy đủ.',
 'diem_can_nho': ''}
SO_TAY['lam_sach.BoLamSach._ma']["source"] = r'''
def _ma(self, bang, ten, dem):
    goc = bang[ten].astype("string")
    # Tối ưu: chuẩn hóa trên tập giá trị duy nhất rồi map lại
    duy_nhat = goc.dropna().unique()
    bang_anh_xa = {
        v: v.strip().upper() for v in duy_nhat
    }
    if ten in ("Origin", "Dest", "station"):
        ma_sb = self.ch["ma_san_bay"]
        bang_anh_xa = {k: ma_sb.get(v, v) for k, v in bang_anh_xa.items()}
    sach = goc.map(bang_anh_xa).astype("string")
    dem["danh_muc_chuan_hoa"] += int((goc != sach).sum())
    bang[ten] = sach
'''

# ========================================================================================
# lam_sach.BoLamSach._gan_gia_tri | Tri | src/flight_weather/lam_sach.py:39
SO_TAY['lam_sach.BoLamSach._gan_gia_tri'] = {'tep': 'src/flight_weather/lam_sach.py',
 'dong': 39,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Đếm ô ban đầu có dữ liệu nhưng chuyển thành NA, rồi thay bằng cột sạch.',
 'dau_vao': 'bang, ten, sach: Series mới, dem.',
 'dau_ra': 'None; thay cột và tăng kieu_sai.',
 'tai_sao_chon': 'Một điểm cập nhật giúp đếm lỗi kiểu nhất quán cho số/ngày/mã lỗi.',
 'neu_thieu': 'Nếu chỉ gán thẳng, dữ liệu vẫn có thể sạch nhưng mất số đếm lỗi; bỏ cả bước gán sẽ giữ giá '
              'trị hỏng.',
 'diem_can_nho': '@staticmethod vì không dùng self/ch; vẫn được gọi qua self._gan_gia_tri.'}
SO_TAY['lam_sach.BoLamSach._gan_gia_tri']["source"] = r'''
@staticmethod
def _gan_gia_tri(bang, ten, sach, dem):
    dem["kieu_sai"] += int((bang[ten].notna() & sach.isna()).sum())
    bang[ten] = sach
'''

# ========================================================================================
# lam_sach.BoLamSach._chuan_hoa | Tri | src/flight_weather/lam_sach.py:43
SO_TAY['lam_sach.BoLamSach._chuan_hoa'] = {'tep': 'src/flight_weather/lam_sach.py',
 'dong': 43,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Chuẩn hóa ký hiệu thiếu, mã, wxcodes hỏng; tách mưa vết và ép số với điều kiện miền.',
 'dau_vao': 'bang là bản sao; qt là quy tắc nguồn; dem là bộ đếm.',
 'dau_ra': 'None; cập nhật DataFrame và bộ đếm tại chỗ.',
 'tai_sao_chon': "pd.to_numeric(errors='coerce') biến giá trị không đọc được thành NA; np.isfinite loại vô "
                 'cực; không thay thiếu bằng 0.',
 'neu_thieu': 'M/T, #NAME?, số âm sai miền hoặc số không hữu hạn đi vào phép tính, gây lỗi hoặc sai phân '
              'nhóm.',
 'diem_can_nho': 'Không chặn DepDelay âm: số âm biểu diễn khởi hành sớm. Mưa T thành mua_vet=True và '
                 'p01i=NA, không phải 0 inch.'}
SO_TAY['lam_sach.BoLamSach._chuan_hoa']["source"] = r'''
def _chuan_hoa(self, bang, qt, dem):
    tap_thieu = set(qt["thieu"])
    for ten in bang:
        goc = bang[ten]
        if not pd.api.types.is_numeric_dtype(goc):
            duy_nhat = goc.dropna().unique()
            la_thieu = {
                v for v in duy_nhat if str(v).strip().upper() in tap_thieu
            }
            if la_thieu:
                thieu = goc.isin(la_thieu)
                dem["gia_tri_thieu"] += int(thieu.sum())
                bang[ten] = goc.mask(thieu)
        if ten in qt["ma"]:
            self._ma(bang, ten, dem)
        if ten == "wxcodes":
            ma_loi = bang[ten].isin(qt["ma_loi"])
            self._gan_gia_tri(bang, ten, bang[ten].mask(ma_loi), dem)
        if ten == "p01i":
            vet = bang[ten].astype("string").str.strip().str.upper().eq(qt["mua_vet"])
            bang["mua_vet"] = vet.fillna(False)
            bang[ten] = bang[ten].mask(vet.fillna(False))
        if ten in qt["so"]:
            so = pd.to_numeric(bang[ten], errors="coerce").astype(float)
            so = so.where(np.isfinite(so))
            if ten in qt["khong_am"]:
                so = so.where(so.ge(0))
            if ten in ("Cancelled", "Diverted"):
                so = so.where(so.isin([0, 1]))
            if ten == "relh":
                so = so.where(so.between(0, 100))
            self._gan_gia_tri(bang, ten, so, dem)
'''

# ========================================================================================
# lam_sach.BoLamSach._bts | Tri | src/flight_weather/lam_sach.py:76
SO_TAY['lam_sach.BoLamSach._bts'] = {'tep': 'src/flight_weather/lam_sach.py',
 'dong': 76,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Đọc ngày, kiểm tra HHMM, đổi lịch địa phương sang UTC, tạo local_hour và DepDelayMinutes.',
 'dau_vao': 'bang BTS đã chuẩn hóa; dem.',
 'dau_ra': 'None; thêm scheduled_departure_utc, local_hour, DepDelayMinutes và sửa cột ngày/giờ.',
 'tai_sao_chon': 'Dùng lịch khởi hành dự kiến và timezone America/New_York; clip(lower=0) tính phút trễ, '
                 'giữ DepDelay gốc để phân biệt sớm.',
 'neu_thieu': 'Không có khóa UTC để ghép; dùng giờ thô có thể lệch múi giờ và DST, hoặc tính chuyến hủy là '
              'đúng giờ.',
 'diem_can_nho': "2400 là 00:00 ngày kế tiếp; 2360 sai. ambiguous/nonexistent='NaT' làm dòng có giờ DST "
                 'không xác định mất khóa và bị loại ở xu_ly.'}
SO_TAY['lam_sach.BoLamSach._bts']["source"] = r'''
def _bts(self, bang, dem):
    ngay = pd.to_datetime(
        bang.FlightDate, format=self.ch["bts"]["dinh_dang"], errors="coerce"
    )
    self._gan_gia_tri(bang, "FlightDate", ngay, dem)
    gio = pd.to_numeric(bang.CRSDepTime, errors="coerce").astype(float)
    hop_le = (gio.between(0, 2359) & (gio % 1 == 0) & (gio % 100 < 60)) | gio.eq(2400)
    gio = gio.where(hop_le)
    self._gan_gia_tri(bang, "CRSDepTime", gio, dem)
    # 2400 là 00:00 ngày kế tiếp. DST không xác định thì bỏ khóa và ghi nhật ký.
    dia_phuong = ngay.dt.normalize() + pd.to_timedelta(
        gio // 100 * 60 + gio % 100, unit="min"
    )
    utc = dia_phuong.dt.tz_localize(
        self.ch["pham_vi"]["mui_gio"], ambiguous="NaT", nonexistent="NaT"
    ).dt.tz_convert("UTC")
    dem["kieu_sai"] += int((dia_phuong.notna() & utc.isna()).sum())
    bang["scheduled_departure_utc"] = utc.astype("datetime64[ns, UTC]")
    bang["local_hour"] = dia_phuong.dt.hour
    bang["DepDelayMinutes"] = bang.DepDelay.clip(lower=0).where(bang.Cancelled.eq(0))
'''

# ========================================================================================
# lam_sach.BoLamSach._iem | Tri | src/flight_weather/lam_sach.py:97
SO_TAY['lam_sach.BoLamSach._iem'] = {'tep': 'src/flight_weather/lam_sach.py',
 'dong': 97,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Chuẩn hóa valid sang UTC, lấy trần mây thấp nhất và suy ra hiện tượng từ wxcodes hoặc METAR.',
 'dau_vao': 'bang IEM đã chuẩn hóa; dem.',
 'dau_ra': 'None; sửa valid, thêm tran_may_ft, khong_tran, hien_tuong.',
 'tai_sao_chon': 'BKN/OVC/VV mới là lớp trần; METAR cứu phần hiện tượng khi wxcodes thiếu/hỏng; bỏ phần '
                 'RMK để tránh đọc nhầm ghi chú.',
 'neu_thieu': 'Thiếu khóa thời gian đúng kiểu và các cột hiện tượng/trần mây; mã #NAME? có thể bị hiểu sai '
              'là thời tiết bình thường nếu xử lý tùy tiện.',
 'diem_can_nho': 'Vòng reversed giữ ưu tiên nhãn theo thứ tự YAML: Dông có ưu tiên cao. Không ghi nhận '
                 'hiện tượng khác với không có thông tin.'}
SO_TAY['lam_sach.BoLamSach._iem']["source"] = r'''
def _iem(self, bang, dem):
    gio = pd.to_datetime(
        bang.valid,
        format=self.ch["iem"]["dinh_dang"],
        utc=True,
        errors="coerce",
        dayfirst=False,
    )
    self._gan_gia_tri(bang, "valid", gio.astype("datetime64[ns, UTC]"), dem)
    qt = self.ch["iem"]
    cac_tang = []
    co_tran = pd.Series(False, index=bang.index)
    co_tin = co_tran.copy()
    for i in range(1, 5):
        ma = bang[f"skyc{i}"]
        la_tran = ma.isin(qt["ma_tran_may"])
        co_tran |= la_tran
        co_tin |= ma.isin(qt["khong_tran"])
        cac_tang.append(bang[f"skyl{i}"].where(la_tran))
    bang["tran_may_ft"] = pd.concat(cac_tang, axis=1).min(axis=1)
    bang["khong_tran"] = co_tin & ~co_tran
    # Chỉ xem phần trước RMK, không dùng ghi chú về hiện tượng đã kết thúc.
    metar = bang.metar.astype("string").str.upper().str.split(r"\bRMK\b", n=1).str[0]
    mau = (
        r"(?:^|\s)((?:\+|-|VC)?(?:MI|PR|BC|DR|BL|SH|TS|FZ)?"
        r"(?:DZ|RA|SN|SG|IC|PL|GR|GS|UP|BR|FG|FU|VA|DU|SA|HZ|PY|PO|SQ|FC|SS|DS)+"
        r"|(?:VC)?TS)(?=\s|$)"
    )
    wx = bang.wxcodes.fillna(metar.str.findall(mau).str.join(" "))
    hien_tuong = pd.Series("Khác", index=bang.index, dtype="string").where(wx.notna())
    hien_tuong.loc[wx.eq("")] = "Không ghi nhận hiện tượng"
    for nhan, mau_nhom in reversed(qt["hien_tuong"].items()):
        hien_tuong.loc[wx.str.contains(mau_nhom, na=False)] = nhan
    bang["hien_tuong"] = hien_tuong
'''

# ========================================================================================
# lam_sach.BoLamSach.xu_ly | Tri | src/flight_weather/lam_sach.py:132
SO_TAY['lam_sach.BoLamSach.xu_ly'] = {'tep': 'src/flight_weather/lam_sach.py',
 'dong': 132,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Nhận diện nguồn, kiểm tra cột, tạo bản sao, chuẩn hóa, loại thiếu khóa/trùng/ngoài phạm vi '
             'và gắn attrs.',
 'dau_vao': 'df thô của một nguồn BTS hoặc IEM; nguồn IEM nhận diện khi có station hoặc valid.',
 'dau_ra': 'DataFrame sạch mới; IEM đổi valid thành weather_time_utc, bỏ mã thô đã diễn giải; attrs chứa '
           'thống kê và số dòng.',
 'tai_sao_chon': 'Giữ đầu vào nguyên vẹn để đối chiếu; IEM ưu tiên bản tin đầy đủ khi trùng trạm-thời '
                 'gian; BTS chỉ bỏ dòng giống trên các cột nạp.',
 'neu_thieu': 'Pipeline không có hai bảng sạch đúng hợp đồng trước khi ghép; bỏ từng bước có thể giữ '
              'trùng, sai khóa hoặc ngoài phạm vi.',
 'diem_can_nho': 'Không loại BTS chỉ vì cùng Origin/Dest/giờ: hai chuyến khác số hiệu vẫn có thể hợp lệ. '
                 'attrs không được giữ qua CSV, nên audit được ghi riêng vào JSON.'}
SO_TAY['lam_sach.BoLamSach.xu_ly']["source"] = r'''
def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
    """Làm sạch bản sao và ghi riêng số dòng bị loại theo lý do.

    Tham so:
        df: một bảng BTS hoặc IEM chưa làm sạch.
    Tra ve:
        Bảng sạch có thống kê trong attrs.
    Ngoai le:
        ThieuCotError: thiếu cột bắt buộc.
        DuLieuError: bảng rỗng hoặc không còn khóa hợp lệ.
    """
    if df.empty:
        raise DuLieuError("Bảng dữ liệu rỗng")
    iem = "station" in df or "valid" in df
    ten = "iem" if iem else "bts"
    qt = self.ch[ten]
    _kiem_tra_cot(df, qt["bat_buoc"], ten)
    cot = qt["ma"] + qt["so"] + qt["khac"]
    bang = df.reindex(columns=cot).copy().reset_index(drop=True)
    dem = dict.fromkeys(
        ["gia_tri_thieu", "ban_ghi_trung", "kieu_sai", "danh_muc_chuan_hoa"], 0
    )
    self._chuan_hoa(bang, qt, dem)
    if iem:
        self._iem(bang, dem)
        khoa = ["station", "valid"]
    else:
        self._bts(bang, dem)
        khoa = [
            "Origin",
            "Dest",
            "Reporting_Airline",
            "scheduled_departure_utc",
            "Cancelled",
        ]
    # Đếm ô vốn trống ở các khóa bị loại, tránh đếm lại giá trị sai kiểu.
    nguon_khoa = ["station", "valid"] if iem else qt["bat_buoc"]
    for c in nguon_khoa:
        if c != "DepDelay":
            dem["gia_tri_thieu"] += int(df[c].isna().sum())
    thieu = bang[khoa].isna().any(axis=1)
    hop_le = bang.loc[~thieu].copy()
    if iem:
        du = hop_le[qt["so"]].notna()
        du["p01i"] |= hop_le.mua_vet
        du["metar"] = hop_le.metar.notna()
        hop_le = hop_le.loc[
            du.sum(axis=1).sort_values(ascending=False, kind="stable").index
        ]
        trung = hop_le.duplicated(khoa)
        pham_vi = hop_le.station.eq(self.ch.san_bay)
    else:
        nam = hop_le.FlightDate.dt.year.between(*self.ch["pham_vi"]["nam"])
        pham_vi = hop_le.Origin.eq(self.ch.san_bay) & nam
        # Chỉ dò trùng sau khi đã lọc phạm vi để tiết kiệm thời gian & RAM
        trung = pd.Series(False, index=hop_le.index)
        trong_pham_vi = hop_le.loc[pham_vi]
        trung.loc[trong_pham_vi.index] = trong_pham_vi.duplicated(cot)
    dem["ban_ghi_trung"] = int(trung.sum())
    sach = hop_le.loc[~trung & pham_vi].sort_index().reset_index(drop=True)
    if sach.empty:
        raise DuLieuError(
            f"{ten} không còn dòng hợp lệ, kiểm tra {', '.join(khoa)} và phạm vi"
        )
    if iem:
        sach = sach.rename(columns={"valid": "weather_time_utc"})
        sach = sach.drop(
            columns=["wxcodes", "metar", *[f"sky{c}{i}" for c in "cl" for i in range(1, 5)]]
        )
    sach.attrs.update(
        thong_ke_lam_sach=dem,
        so_dong_tho=len(df),
        thieu_khoa=int(thieu.sum()),
        ngoai_pham_vi=int((~trung & ~pham_vi).sum()),
    )
    return sach
'''

# ========================================================================================
# lam_sach.BoLamSach.ghep | Tri | src/flight_weather/lam_sach.py:209
SO_TAY['lam_sach.BoLamSach.ghep'] = {'tep': 'src/flight_weather/lam_sach.py',
 'dong': 209,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Ghép trái từng chuyến với quan trắc cùng trạm gần nhất không sau lịch khởi hành, trong giới '
             'hạn phút.',
 'dau_vao': 'bts sạch có Origin/scheduled_departure_utc; iem sạch có station/weather_time_utc, khóa phải '
            'duy nhất.',
 'dau_ra': 'DataFrame giữ số dòng BTS, thêm cột IEM và weather_age_min; chuyến không khớp vẫn còn với thời '
           'tiết thiếu.',
 'tai_sao_chon': "merge_asof(direction='backward', tolerance=60 phút mặc định) phù hợp hai nguồn không ghi "
                 'đúng cùng thời điểm; sort trước vì asof yêu cầu thứ tự thời gian.',
 'neu_thieu': 'Không có bảng chuyến-thời tiết; exact merge có thể mất phần lớn cặp, inner join mất chuyến '
              'không khớp, nearest có thể lấy bản tin tương lai.',
 'diem_can_nho': '14:00 với tin 13:00 được ghép ở biên 60 phút; tin 14:05 không hợp lệ cho chuyến 14:00. '
                 'Kiểm tra len giữ đơn vị phân tích một dòng/chuyến.'}
SO_TAY['lam_sach.BoLamSach.ghep']["source"] = r'''
def ghep(self, bts: pd.DataFrame, iem: pd.DataFrame) -> pd.DataFrame:
    """Ghép trái với quan trắc cùng trạm gần nhất tại hoặc trước giờ bay.

    Tham so:
        bts: bảng chuyến bay sạch.
        iem: bảng quan trắc sạch.
    Tra ve:
        Một dòng cho mỗi chuyến, gồm tuổi quan trắc theo phút.
    Ngoai le:
        DuLieuError: trùng khóa phải hoặc thay đổi số chuyến.
    """
    trai, phai = "scheduled_departure_utc", "weather_time_utc"
    _kiem_tra_cot(bts, ["Origin", trai])
    _kiem_tra_cot(iem, ["station", phai])
    if iem.duplicated(["station", phai]).any():
        raise DuLieuError("IEM trùng station, weather_time_utc")
    if bts[trai].isna().any() or iem[phai].isna().any():
        raise DuLieuError(f"Thiếu {trai} hoặc {phai}")
    ket_qua = pd.merge_asof(
        bts.sort_values(trai, kind="stable"),
        iem.sort_values(phai, kind="stable"),
        left_by="Origin",
        right_by="station",
        left_on=trai,
        right_on=phai,
        direction="backward",
        tolerance=pd.Timedelta(minutes=self.ch["pham_vi"]["lech_toi_da_phut"]),
    )
    if len(ket_qua) != len(bts):
        raise DuLieuError("Ghép làm thay đổi số chuyến")
    ket_qua["weather_age_min"] = (ket_qua[trai] - ket_qua[phai]).dt.total_seconds() / 60
    return ket_qua
'''

# ========================================================================================
# lam_sach.ThongKeLamSach | Tri | src/flight_weather/lam_sach.py:243
SO_TAY['lam_sach.ThongKeLamSach'] = {'tep': 'src/flight_weather/lam_sach.py',
 'dong': 243,
 'loai': 'lop',
 'nguoi': 'Tri',
 'tac_dung': 'Đọc và kiểm tra dấu vết của một lần làm sạch.',
 'dau_vao': 'truoc: bảng gốc; sau: bảng sạch có attrs.',
 'dau_ra': 'Đối tượng kiểm tra thống kê.',
 'tai_sao_chon': 'Đếm lúc sửa chính xác hơn suy ngược từ hai bảng khi đã xóa dòng.',
 'neu_thieu': 'Mất lớp đứng sau API thống kê, còn phép làm sạch có thể được thiết kế để chạy riêng.',
 'diem_can_nho': ''}
SO_TAY['lam_sach.ThongKeLamSach']["source"] = r'''
class ThongKeLamSach:
    """Đọc số đếm ghi trong quá trình xử lý.

    Tham so:
        truoc: bảng gốc.
        sau: bảng do lam_sach trả về.
    Tra ve:
        Bộ kiểm tra thống kê.
    Ngoai le:
        DuLieuError: thiếu thông tin khi lấy kết quả.
    """
'''

# ========================================================================================
# lam_sach.ThongKeLamSach.__init__ | Tri | src/flight_weather/lam_sach.py:255
SO_TAY['lam_sach.ThongKeLamSach.__init__'] = {'tep': 'src/flight_weather/lam_sach.py',
 'dong': 255,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Lưu hai bảng để kiểm tra bộ đếm.',
 'dau_vao': 'truoc và sau: DataFrame.',
 'dau_ra': 'None; lưu tham chiếu, không tự làm sạch.',
 'tai_sao_chon': 'Tách thu thập lỗi và đọc kết quả thống kê.',
 'neu_thieu': 'ket_qua không có hai bảng để đối chiếu.',
 'diem_can_nho': ''}
SO_TAY['lam_sach.ThongKeLamSach.__init__']["source"] = r'''
def __init__(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> None:
    self.truoc, self.sau = truoc, sau
'''

# ========================================================================================
# lam_sach.ThongKeLamSach.ket_qua | Tri | src/flight_weather/lam_sach.py:258
SO_TAY['lam_sach.ThongKeLamSach.ket_qua'] = {'tep': 'src/flight_weather/lam_sach.py',
 'dong': 258,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Kiểm tra số dòng thô và khóa metadata, trả bản sao bốn bộ đếm.',
 'dau_vao': 'attrs của self.sau và len(self.truoc).',
 'dau_ra': 'dict[str, int]: gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.',
 'tai_sao_chon': 'Tránh trả trực tiếp dict trong attrs khiến người gọi sửa nhầm metadata.',
 'neu_thieu': 'Không đọc được audit đã ghi; bỏ kiểm tra có thể dùng bảng sau không có dấu vết phù hợp.',
 'diem_can_nho': 'Chỉ xác nhận số dòng và metadata, chưa chứng minh hai bảng đúng là cùng nguồn bằng nội '
                 'dung; không nói đây là kiểm chứng nguồn gốc tuyệt đối.'}
SO_TAY['lam_sach.ThongKeLamSach.ket_qua']["source"] = r'''
def ket_qua(self) -> dict[str, int]:
    """Đọc bốn số đếm của lần làm sạch.

    Tham so:
        Không có.
    Tra ve:
        Từ điển bốn số nguyên.
    Ngoai le:
        DuLieuError: số dòng không khớp hoặc thiếu thống kê.
    """
    meta = self.sau.attrs
    if meta.get("so_dong_tho") != len(self.truoc) or "thong_ke_lam_sach" not in meta:
        raise DuLieuError("Bảng sau cần được tạo bằng lam_sach từ bảng trước")
    return dict(meta["thong_ke_lam_sach"])
'''

# ========================================================================================
# lam_sach.lam_sach | Tri | src/flight_weather/lam_sach.py:274
SO_TAY['lam_sach.lam_sach'] = {'tep': 'src/flight_weather/lam_sach.py',
 'dong': 274,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'API tiện dụng tạo BoLamSach với cấu hình mặc định rồi gọi xu_ly.',
 'dau_vao': 'df thô.',
 'dau_ra': 'DataFrame sạch mới.',
 'tai_sao_chon': 'Đơn giản hóa notebook và test; giữ lớp có cấu hình cho pipeline.',
 'neu_thieu': 'Mất API công khai; pipeline dùng BoLamSach trực tiếp vẫn có thể chạy.',
 'diem_can_nho': ''}
SO_TAY['lam_sach.lam_sach']["source"] = r'''
def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Chuẩn hóa BTS hoặc IEM mà không sửa dữ liệu truyền vào.

    Tham so:
        df: nguồn thô.
    Tra ve:
        Bảng mới đã làm sạch.
    Ngoai le:
        ThieuCotError: thiếu cột bắt buộc.
        DuLieuError: không có dữ liệu hợp lệ.
    """
    return BoLamSach(CauHinh()).xu_ly(df)
'''

# ========================================================================================
# lam_sach.thong_ke_lam_sach | Tri | src/flight_weather/lam_sach.py:288
SO_TAY['lam_sach.thong_ke_lam_sach'] = {'tep': 'src/flight_weather/lam_sach.py',
 'dong': 288,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'API lấy bộ đếm qua ThongKeLamSach.ket_qua.',
 'dau_vao': 'truoc và sau của một lần làm sạch.',
 'dau_ra': 'dict bốn số nguyên.',
 'tai_sao_chon': 'Tách phép làm sạch trả DataFrame khỏi phép hỏi thống kê.',
 'neu_thieu': 'QuyTrinh._lam_sach và người dùng API cần cách đọc bộ đếm thay thế.',
 'diem_can_nho': ''}
SO_TAY['lam_sach.thong_ke_lam_sach']["source"] = r'''
def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Trả số lỗi được xử lý.

    Tham so:
        truoc: bảng ban đầu.
        sau: kết quả lam_sach(truoc).
    Tra ve:
        Từ điển bốn khóa thống kê.
    Ngoai le:
        DuLieuError: thiếu dấu vết làm sạch.
    """
    return ThongKeLamSach(truoc, sau).ket_qua()
'''

# ========================================================================================
# lop_co_so.DuAnError | Duy | src/flight_weather/lop_co_so.py:9
SO_TAY['lop_co_so.DuAnError'] = {'tep': 'src/flight_weather/lop_co_so.py',
 'dong': 9,
 'loai': 'lop',
 'nguoi': 'Duy',
 'tac_dung': 'Biểu diễn gốc chung cho lỗi nghiệp vụ của dự án; kế thừa Exception.',
 'dau_vao': 'Thông báo lỗi qua args của Exception.',
 'dau_ra': 'Đối tượng ngoại lệ DuAnError; chỉ dừng luồng khi được raise.',
 'tai_sao_chon': 'Phân biệt nguyên nhân và bắt lỗi theo nhóm qua kế thừa; không phải lớp xử lý dữ liệu.',
 'neu_thieu': 'Bỏ lớp khi import/raise còn dùng sẽ gây lỗi tên/import. Nếu thay toàn bộ bằng Exception vẫn '
              'có thể chạy, nhưng mất phân loại lỗi.',
 'diem_can_nho': 'Lớp chỉ có docstring vẫn hợp lệ; nhận __init__ của lớp cha. _main hiện bắt Exception, '
                 'không chỉ bắt DuAnError.'}
SO_TAY['lop_co_so.DuAnError']["source"] = r'''
class DuAnError(Exception):
    """Lỗi cơ sở của dự án.

    Tham so:
        args: mô tả bước xử lý gặp sự cố.
    Tra ve:
        Ngoại lệ DuAnError chứa thông báo cho người dùng.
    Ngoai le:
        Không phát sinh thêm ngoại lệ khi khởi tạo.
    """
'''

# ========================================================================================
# lop_co_so.CauHinhError | Duy | src/flight_weather/lop_co_so.py:21
SO_TAY['lop_co_so.CauHinhError'] = {'tep': 'src/flight_weather/lop_co_so.py',
 'dong': 21,
 'loai': 'lop',
 'nguoi': 'Duy',
 'tac_dung': 'Biểu diễn lỗi cấu hình YAML, ngưỡng hoặc đường dẫn; kế thừa DuAnError.',
 'dau_vao': 'Thông báo lỗi qua args của Exception.',
 'dau_ra': 'Đối tượng ngoại lệ CauHinhError; chỉ dừng luồng khi được raise.',
 'tai_sao_chon': 'Phân biệt nguyên nhân và bắt lỗi theo nhóm qua kế thừa; không phải lớp xử lý dữ liệu.',
 'neu_thieu': 'Bỏ lớp khi import/raise còn dùng sẽ gây lỗi tên/import. Nếu thay toàn bộ bằng Exception vẫn '
              'có thể chạy, nhưng mất phân loại lỗi.',
 'diem_can_nho': 'Lớp chỉ có docstring vẫn hợp lệ; nhận __init__ của lớp cha. _main hiện bắt Exception, '
                 'không chỉ bắt DuAnError.'}
SO_TAY['lop_co_so.CauHinhError']["source"] = r'''
class CauHinhError(DuAnError):
    """Cấu hình thiếu, sai miền hoặc có đường dẫn không an toàn.

    Tham so:
        args: khóa hoặc giá trị YAML không hợp lệ.
    Tra ve:
        Ngoại lệ CauHinhError chứa thông báo cho người dùng.
    Ngoai le:
        Không phát sinh thêm ngoại lệ khi khởi tạo.
    """
'''

# ========================================================================================
# lop_co_so.DuLieuError | Duy | src/flight_weather/lop_co_so.py:33
SO_TAY['lop_co_so.DuLieuError'] = {'tep': 'src/flight_weather/lop_co_so.py',
 'dong': 33,
 'loai': 'lop',
 'nguoi': 'Duy',
 'tac_dung': 'Biểu diễn lỗi dữ liệu rỗng, sai điều kiện hoặc không còn mẫu hợp lệ; kế thừa DuAnError.',
 'dau_vao': 'Thông báo lỗi qua args của Exception.',
 'dau_ra': 'Đối tượng ngoại lệ DuLieuError; chỉ dừng luồng khi được raise.',
 'tai_sao_chon': 'Phân biệt nguyên nhân và bắt lỗi theo nhóm qua kế thừa; không phải lớp xử lý dữ liệu.',
 'neu_thieu': 'Bỏ lớp khi import/raise còn dùng sẽ gây lỗi tên/import. Nếu thay toàn bộ bằng Exception vẫn '
              'có thể chạy, nhưng mất phân loại lỗi.',
 'diem_can_nho': 'Lớp chỉ có docstring vẫn hợp lệ; nhận __init__ của lớp cha. _main hiện bắt Exception, '
                 'không chỉ bắt DuAnError.'}
SO_TAY['lop_co_so.DuLieuError']["source"] = r'''
class DuLieuError(DuAnError):
    """Bảng rỗng hoặc không có dữ liệu hợp lệ.

    Tham so:
        args: mô tả điều kiện dữ liệu chưa đạt.
    Tra ve:
        Ngoại lệ DuLieuError chứa thông báo cho người dùng.
    Ngoai le:
        Không phát sinh thêm ngoại lệ khi khởi tạo.
    """
'''

# ========================================================================================
# lop_co_so.TepDuLieuError | Duy | src/flight_weather/lop_co_so.py:45
SO_TAY['lop_co_so.TepDuLieuError'] = {'tep': 'src/flight_weather/lop_co_so.py',
 'dong': 45,
 'loai': 'lop',
 'nguoi': 'Duy',
 'tac_dung': 'Biểu diễn lỗi đọc nguồn, thiếu tệp, ZIP hỏng hoặc CSV rỗng; kế thừa DuLieuError.',
 'dau_vao': 'Thông báo lỗi qua args của Exception.',
 'dau_ra': 'Đối tượng ngoại lệ TepDuLieuError; chỉ dừng luồng khi được raise.',
 'tai_sao_chon': 'Phân biệt nguyên nhân và bắt lỗi theo nhóm qua kế thừa; không phải lớp xử lý dữ liệu.',
 'neu_thieu': 'Bỏ lớp khi import/raise còn dùng sẽ gây lỗi tên/import. Nếu thay toàn bộ bằng Exception vẫn '
              'có thể chạy, nhưng mất phân loại lỗi.',
 'diem_can_nho': 'Lớp chỉ có docstring vẫn hợp lệ; nhận __init__ của lớp cha. _main hiện bắt Exception, '
                 'không chỉ bắt DuAnError.'}
SO_TAY['lop_co_so.TepDuLieuError']["source"] = r'''
class TepDuLieuError(DuLieuError):
    """Không thể đọc tệp đầu vào.

    Tham so:
        args: tên tệp và nguyên nhân không đọc được.
    Tra ve:
        Ngoại lệ TepDuLieuError chứa thông báo cho người dùng.
    Ngoai le:
        Không phát sinh thêm ngoại lệ khi khởi tạo.
    """
'''

# ========================================================================================
# lop_co_so.ThieuCotError | Duy | src/flight_weather/lop_co_so.py:57
SO_TAY['lop_co_so.ThieuCotError'] = {'tep': 'src/flight_weather/lop_co_so.py',
 'dong': 57,
 'loai': 'lop',
 'nguoi': 'Duy',
 'tac_dung': 'Biểu diễn lỗi bảng thiếu tên cột bắt buộc; kế thừa DuLieuError.',
 'dau_vao': 'Thông báo lỗi qua args của Exception.',
 'dau_ra': 'Đối tượng ngoại lệ ThieuCotError; chỉ dừng luồng khi được raise.',
 'tai_sao_chon': 'Phân biệt nguyên nhân và bắt lỗi theo nhóm qua kế thừa; không phải lớp xử lý dữ liệu.',
 'neu_thieu': 'Bỏ lớp khi import/raise còn dùng sẽ gây lỗi tên/import. Nếu thay toàn bộ bằng Exception vẫn '
              'có thể chạy, nhưng mất phân loại lỗi.',
 'diem_can_nho': 'Lớp chỉ có docstring vẫn hợp lệ; nhận __init__ của lớp cha. _main hiện bắt Exception, '
                 'không chỉ bắt DuAnError.'}
SO_TAY['lop_co_so.ThieuCotError']["source"] = r'''
class ThieuCotError(DuLieuError):
    """Thiếu cột bắt buộc của nguồn hoặc bảng kết quả.

    Tham so:
        args: tên bảng và danh sách cột thiếu.
    Tra ve:
        Ngoại lệ ThieuCotError chứa thông báo cho người dùng.
    Ngoai le:
        Không phát sinh thêm ngoại lệ khi khởi tạo.
    """
'''

# ========================================================================================
# lop_co_so._kiem_tra_cot | Duy | src/flight_weather/lop_co_so.py:69
SO_TAY['lop_co_so._kiem_tra_cot'] = {'tep': 'src/flight_weather/lop_co_so.py',
 'dong': 69,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'So sánh cột yêu cầu với df.columns, báo danh sách thiếu đã sắp xếp.',
 'dau_vao': 'df: DataFrame; cot: list[str]; ten: nhãn nguồn để đưa vào thông báo.',
 'dau_ra': 'None nếu đủ cột; raise ThieuCotError nếu thiếu.',
 'tai_sao_chon': 'Kiểm tra sớm giúp thông báo rõ hơn KeyError ở phép tính phía sau.',
 'neu_thieu': 'Nếu bỏ kiểm tra nhưng giữ phép xử lý, bảng sai lược đồ có thể phát sinh KeyError muộn hơn.',
 'diem_can_nho': ''}
SO_TAY['lop_co_so._kiem_tra_cot']["source"] = r'''
def _kiem_tra_cot(df: pd.DataFrame, cot: list[str], ten: str = "Bảng") -> None:
    thieu = sorted(set(cot) - set(df.columns))
    if thieu:
        raise ThieuCotError(f"{ten} thiếu cột {', '.join(thieu)}")
'''

# ========================================================================================
# lop_co_so.NguonDuLieu | Duy | src/flight_weather/lop_co_so.py:75
SO_TAY['lop_co_so.NguonDuLieu'] = {'tep': 'src/flight_weather/lop_co_so.py',
 'dong': 75,
 'loai': 'lop',
 'nguoi': 'Duy',
 'tac_dung': 'Lớp trừu tượng quy định hợp đồng nạp nguồn và theo dõi số dòng.',
 'dau_vao': 'Đường dẫn nguồn; lớp con triển khai nap().',
 'dau_ra': 'Đối tượng lớp con có duong_dan, _so_dong, len và repr.',
 'tai_sao_chon': 'ABC và abstractmethod buộc lớp con có nap; vòng lặp có thể dùng chung giao diện cho '
                 'BTS/IEM.',
 'neu_thieu': 'Nếu đổi sang các lớp độc lập vẫn có thể thiết kế lại được, nhưng các lớp con hiện phụ thuộc '
              'khởi tạo và tiện ích của lớp nền.',
 'diem_can_nho': 'Không thể khởi tạo trực tiếp NguonDuLieu vì nap còn trừu tượng; bỏ ABC không tự làm sai '
                 'số liệu.'}
SO_TAY['lop_co_so.NguonDuLieu']["source"] = r'''
class NguonDuLieu(ABC):
    """Giao diện đọc bảng và theo dõi quy mô từng nguồn.

    Tham so:
        duong_dan: tệp hoặc thư mục nguồn.
    Tra ve:
        Đối tượng do lớp con triển khai.
    Ngoai le:
        TepDuLieuError: nguồn không đọc được khi nạp.
    """
'''

# ========================================================================================
# lop_co_so.NguonDuLieu.__init__ | Duy | src/flight_weather/lop_co_so.py:86
SO_TAY['lop_co_so.NguonDuLieu.__init__'] = {'tep': 'src/flight_weather/lop_co_so.py',
 'dong': 86,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Chuyển đường dẫn thành Path và đặt bộ đếm ban đầu bằng 0.',
 'dau_vao': 'duong_dan: str hoặc Path.',
 'dau_ra': 'None; tạo self.duong_dan và self._so_dong.',
 'tai_sao_chon': 'Dùng chung trạng thái nền cho hai bộ đọc qua super().__init__.',
 'neu_thieu': 'Lớp con thiếu các thuộc tính mà nap, len và repr đang dùng.',
 'diem_can_nho': ''}
SO_TAY['lop_co_so.NguonDuLieu.__init__']["source"] = r'''
def __init__(self, duong_dan: str | Path) -> None:
    self.duong_dan = Path(duong_dan)
    self._so_dong = 0
'''

# ========================================================================================
# lop_co_so.NguonDuLieu.nap | Duy | src/flight_weather/lop_co_so.py:91
SO_TAY['lop_co_so.NguonDuLieu.nap'] = {'tep': 'src/flight_weather/lop_co_so.py',
 'dong': 91,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Khai báo phương thức đọc nguồn mà lớp con phải định nghĩa.',
 'dau_vao': 'self là nguồn cụ thể.',
 'dau_ra': 'Hợp đồng là DataFrame; phần khai báo này không thực hiện đọc tệp.',
 'tai_sao_chon': '@abstractmethod kiểm tra hợp đồng ở lúc khởi tạo lớp con.',
 'neu_thieu': 'Bỏ abstractmethod làm mất ràng buộc; không nên gọi thân hàm nền để lấy dữ liệu.',
 'diem_can_nho': ''}
SO_TAY['lop_co_so.NguonDuLieu.nap']["source"] = r'''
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
'''

# ========================================================================================
# lop_co_so.NguonDuLieu.__len__ | Duy | src/flight_weather/lop_co_so.py:102
SO_TAY['lop_co_so.NguonDuLieu.__len__'] = {'tep': 'src/flight_weather/lop_co_so.py',
 'dong': 102,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Cho phép gọi len(nguon).',
 'dau_vao': 'self._so_dong sau khi nạp.',
 'dau_ra': 'int số dòng được bộ đọc giữ lại.',
 'tai_sao_chon': 'Dunder tích hợp đối tượng với cú pháp len, dùng cho nhật ký.',
 'neu_thieu': 'len(nguon) trong QuyTrinh._nap sẽ TypeError; nếu sửa log tương ứng, phép đọc dữ liệu vẫn có '
              'thể chạy.',
 'diem_can_nho': 'Đây là số dòng sau lọc sớm JFK, không phải tổng dòng của toàn bộ sân bay trong các ZIP.'}
SO_TAY['lop_co_so.NguonDuLieu.__len__']["source"] = r'''
def __len__(self) -> int:
    return self._so_dong
'''

# ========================================================================================
# lop_co_so.NguonDuLieu.__repr__ | Duy | src/flight_weather/lop_co_so.py:105
SO_TAY['lop_co_so.NguonDuLieu.__repr__'] = {'tep': 'src/flight_weather/lop_co_so.py',
 'dong': 105,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Tạo chuỗi mô tả tên lớp, tên nguồn và số dòng.',
 'dau_vao': 'Đối tượng nguồn.',
 'dau_ra': 'str để log bằng %r.',
 'tai_sao_chon': 'Giúp chẩn đoán nguồn mà không in toàn bộ DataFrame.',
 'neu_thieu': 'Python dùng repr mặc định; dữ liệu vẫn nạp nhưng log ít thông tin hơn.',
 'diem_can_nho': ''}
SO_TAY['lop_co_so.NguonDuLieu.__repr__']["source"] = r'''
def __repr__(self) -> str:
    return f"{type(self).__name__}({self.duong_dan.name!r}, so_dong={len(self)})"
'''

# ========================================================================================
# nap.NguonBTS | Duy | src/flight_weather/nap.py:12
SO_TAY['nap.NguonBTS'] = {'tep': 'src/flight_weather/nap.py',
 'dong': 12,
 'loai': 'lop',
 'nguoi': 'Duy',
 'tac_dung': 'Bộ đọc CSV trong ZIP BTS; có thể nối nhiều ZIP và lọc sớm sân bay đi.',
 'dau_vao': 'Path nguồn, quy tắc cột và mã sân bay.',
 'dau_ra': 'Đối tượng nguồn; nap() mới trả DataFrame.',
 'tai_sao_chon': 'Chuyên biệt cách đọc ZIP, đồng thời giữ giao diện NguonDuLieu.',
 'neu_thieu': 'Factory _nguon không còn bộ đọc ZIP; phải có triển khai tương đương.',
 'diem_can_nho': ''}
SO_TAY['nap.NguonBTS']["source"] = r'''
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
'''

# ========================================================================================
# nap.NguonBTS.__init__ | Duy | src/flight_weather/nap.py:26
SO_TAY['nap.NguonBTS.__init__'] = {'tep': 'src/flight_weather/nap.py',
 'dong': 26,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Khởi tạo trạng thái nền và lưu quy tắc cột, sân bay, ánh xạ mã.',
 'dau_vao': 'duong_dan, quy_tac; san_bay và ma_san_bay tùy chọn.',
 'dau_ra': 'None; thuộc tính qt, san_bay, ma_san_bay.',
 'tai_sao_chon': 'Truyền phụ thuộc qua đối số giúp bộ đọc không tự chứa ngưỡng/đường dẫn cố định.',
 'neu_thieu': '_doc_zip thiếu quy tắc usecols và mã lọc.',
 'diem_can_nho': ''}
SO_TAY['nap.NguonBTS.__init__']["source"] = r'''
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
'''

# ========================================================================================
# nap.NguonBTS._doc_zip | Duy | src/flight_weather/nap.py:38
SO_TAY['nap.NguonBTS._doc_zip'] = {'tep': 'src/flight_weather/nap.py',
 'dong': 38,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Mở ZIP, yêu cầu đúng một CSV, chỉ đọc cột cần thiết, kiểm tra và lọc Origin đã chuẩn hóa.',
 'dau_vao': 'tep: Path tới một ZIP.',
 'dau_ra': 'DataFrame các cột được chọn, có thể rỗng sau lọc sân bay; không giải nén ra đĩa.',
 'tai_sao_chon': 'ZipFile dùng context manager để đóng tài nguyên; usecols và lọc sớm giảm RAM cho dữ liệu '
                 'nhiều sân bay.',
 'neu_thieu': 'nap() mất thao tác đọc từng ZIP; bỏ usecols/lọc sớm sẽ tăng lượng dữ liệu đọc/giữ, chưa '
              'chắc đổi kết quả cuối vì còn lọc ở làm sạch.',
 'diem_can_nho': 'lambda c: c in cot chọn cột thực sự có; _kiem_tra_cot mới xác nhận cột bắt buộc. Không '
                 'khẳng định bộ đọc dùng chunksize vì code không dùng.'}
SO_TAY['nap.NguonBTS._doc_zip']["source"] = r'''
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
'''

# ========================================================================================
# nap.NguonBTS.nap | Duy | src/flight_weather/nap.py:65
SO_TAY['nap.NguonBTS.nap'] = {'tep': 'src/flight_weather/nap.py',
 'dong': 65,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Lấy các ZIP theo thứ tự tên, đọc từng bảng, bỏ bảng không có JFK và concat dọc.',
 'dau_vao': 'Đường dẫn đã lưu trên self.',
 'dau_ra': 'DataFrame nối với index mới; cập nhật _so_dong; báo lỗi khi không có bảng phù hợp.',
 'tai_sao_chon': 'pd.concat một lần tránh nối lặp từng dòng; sorted cho thứ tự ổn định.',
 'neu_thieu': 'Không có bảng BTS hợp nhất cho bước làm sạch.',
 'diem_can_nho': 'Toán tử := gán b ngay trong điều kiện; vẫn đọc mỗi ZIP một lần, chưa phải streaming toàn '
                 'pipeline.'}
SO_TAY['nap.NguonBTS.nap']["source"] = r'''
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
'''

# ========================================================================================
# nap.NguonIEM | Duy | src/flight_weather/nap.py:88
SO_TAY['nap.NguonIEM'] = {'tep': 'src/flight_weather/nap.py',
 'dong': 88,
 'loai': 'lop',
 'nguoi': 'Duy',
 'tac_dung': 'Bộ đọc CSV quan trắc thời tiết, lọc trạm nhưng để ký hiệu M/T cho bước sau.',
 'dau_vao': 'Path CSV, tram và ma_san_bay tùy chọn.',
 'dau_ra': 'Đối tượng nguồn IEM.',
 'tai_sao_chon': 'CSV và ZIP có cơ chế đọc riêng, nhưng dùng chung nap/len/repr.',
 'neu_thieu': 'Factory _nguon mất nhánh đọc CSV IEM.',
 'diem_can_nho': ''}
SO_TAY['nap.NguonIEM']["source"] = r'''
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
'''

# ========================================================================================
# nap.NguonIEM.__init__ | Duy | src/flight_weather/nap.py:101
SO_TAY['nap.NguonIEM.__init__'] = {'tep': 'src/flight_weather/nap.py',
 'dong': 101,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Khởi tạo đường dẫn/bộ đếm và mã trạm chuẩn hóa.',
 'dau_vao': 'duong_dan; tram; ma_san_bay.',
 'dau_ra': 'None; lưu tram và ma_san_bay.',
 'tai_sao_chon': 'Dùng super để tái sử dụng trạng thái nguồn và cho phép lọc trạm tùy cấu hình.',
 'neu_thieu': 'nap() thiếu trạng thái dùng để đọc/lọc.',
 'diem_can_nho': ''}
SO_TAY['nap.NguonIEM.__init__']["source"] = r'''
def __init__(
    self,
    duong_dan: str | Path,
    tram: str | None = None,
    ma_san_bay: dict | None = None,
) -> None:
    super().__init__(duong_dan)
    self.tram = tram.strip().upper() if tram else None
    self.ma_san_bay = ma_san_bay or {}
'''

# ========================================================================================
# nap.NguonIEM.nap | Duy | src/flight_weather/nap.py:111
SO_TAY['nap.NguonIEM.nap'] = {'tep': 'src/flight_weather/nap.py',
 'dong': 111,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'read_csv, kiểm tra rỗng, chuẩn hóa mã trạm để lọc và lưu số dòng.',
 'dau_vao': 'CSV từ self.duong_dan.',
 'dau_ra': 'DataFrame thô của trạm đã chọn; lỗi đọc được bọc thành TepDuLieuError.',
 'tai_sao_chon': 'Giữ ký hiệu thiếu và mưa vết cho logic làm sạch thay vì biến tất cả thành số 0.',
 'neu_thieu': 'Không có bảng quan trắc; nếu bỏ lọc trạm có thể tăng RAM và dữ liệu thừa, bước làm sạch vẫn '
              'có lọc trạm.',
 'diem_can_nho': ''}
SO_TAY['nap.NguonIEM.nap']["source"] = r'''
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
'''

# ========================================================================================
# nap._nguon | Duy | src/flight_weather/nap.py:146
SO_TAY['nap._nguon'] = {'tep': 'src/flight_weather/nap.py',
 'dong': 146,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Factory chọn lớp nguồn theo thư mục/phần mở rộng.',
 'dau_vao': 'duong_dan và ch: CauHinh.',
 'dau_ra': 'NguonBTS cho thư mục/ZIP, NguonIEM cho CSV; loại khác báo TepDuLieuError.',
 'tai_sao_chon': 'Điều phối chỉ cần gọi nguon.nap, không lặp if ZIP/CSV ở mọi nơi.',
 'neu_thieu': 'Cả nap_du_lieu và QuyTrinh._nap phải tự quyết định loại bộ đọc.',
 'diem_can_nho': 'CSV ở nhánh này được hiểu là IEM; factory không tự suy luận nội dung CSV BTS.'}
SO_TAY['nap._nguon']["source"] = r'''
def _nguon(duong_dan: str | Path, ch: CauHinh) -> NguonDuLieu:
    p = Path(duong_dan)
    if p.is_dir() or p.suffix.lower() == ".zip":
        return NguonBTS(p, ch["bts"], san_bay=ch.san_bay, ma_san_bay=ch["ma_san_bay"])
    if p.suffix.lower() == ".csv":
        return NguonIEM(p, tram=ch.san_bay, ma_san_bay=ch["ma_san_bay"])
    raise TepDuLieuError(f"Định dạng nguồn không hỗ trợ {p}")
'''

# ========================================================================================
# nap.nap_du_lieu | Duy | src/flight_weather/nap.py:155
SO_TAY['nap.nap_du_lieu'] = {'tep': 'src/flight_weather/nap.py',
 'dong': 155,
 'loai': 'ham',
 'nguoi': 'Duy',
 'tac_dung': 'Hàm công khai tạo cấu hình mặc định, chọn nguồn rồi nạp.',
 'dau_vao': 'duong_dan: str | Path.',
 'dau_ra': 'DataFrame thô đã lọc sân bay/trạm.',
 'tai_sao_chon': 'Cho notebook/tests một lời gọi gọn theo API của gói.',
 'neu_thieu': 'API xuất qua __init__ và các test/notebook gọi hàm bị mất; pipeline chay.py đang dùng '
              '_nguon trực tiếp.',
 'diem_can_nho': 'Wrapper luôn tạo CauHinh() mặc định; muốn dùng YAML riêng trong pipeline cần đối tượng '
                 'CauHinh và các lớp tương ứng.'}
SO_TAY['nap.nap_du_lieu']["source"] = r'''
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
'''

# ========================================================================================
# phan_tich._phan_tram | Tri | src/flight_weather/phan_tich.py:13
SO_TAY['phan_tich._phan_tram'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 13,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Tính tỷ lệ phần trăm có bảo vệ mẫu số 0.',
 'dau_vao': 'tu và mau: số vô hướng.',
 'dau_ra': '100*tu/mau; np.nan nếu mau bằng 0.',
 'tai_sao_chon': 'Không biến tỷ lệ không xác định thành 0%; tránh chia 0 ở thống kê sự kiện.',
 'neu_thieu': 'Phải lặp kiểm tra chia 0 tại từng nơi gọi hoặc có thể phát sinh lỗi/kết quả vô cực.',
 'diem_can_nho': ''}
SO_TAY['phan_tich._phan_tram']["source"] = r'''
def _phan_tram(tu, mau):
    return 100 * tu / mau if mau else np.nan
'''

# ========================================================================================
# phan_tich._khoang | Tri | src/flight_weather/phan_tich.py:17
SO_TAY['phan_tich._khoang'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 17,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Chia Series số thành các khoảng có nhãn từ các mốc tăng dần.',
 'dau_vao': 'so: Series; moc: list ngưỡng.',
 'dau_ra': 'Series categorical; các khoảng [a,b), gồm hai đầu vô cực.',
 'tai_sao_chon': 'pd.cut và right=False thống nhất cách xử lý đúng ngưỡng.',
 'neu_thieu': 'Không có các mức thời tiết/độ trễ để tổng hợp theo khoảng.',
 'diem_can_nho': "Với mốc [5,10], giá trị 5 vào '5 – < 10', 10 vào '≥ 10'."}
SO_TAY['phan_tich._khoang']["source"] = r'''
def _khoang(so, moc):
    nhan = [f"< {moc[0]}"] + [f"{a} – < {b}" for a, b in zip(moc, moc[1:])] + [f"≥ {moc[-1]}"]
    return pd.cut(so, [-np.inf, *moc, np.inf], labels=nhan, right=False)
'''

# ========================================================================================
# phan_tich.BoTongHop | Tri | src/flight_weather/phan_tich.py:22
SO_TAY['phan_tich.BoTongHop'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 22,
 'loai': 'lop',
 'nguoi': 'Tri',
 'tac_dung': 'Dùng chung định nghĩa chỉ tiêu và groupby cho mọi bảng nhóm.',
 'dau_vao': 'CauHinh có phan_tich.',
 'dau_ra': 'Đối tượng tổng hợp; tong_hop mới trả bảng.',
 'tai_sao_chon': 'Tránh mỗi biểu đồ hoặc mỗi bảng tính một mẫu số khác nhau.',
 'neu_thieu': 'Các bảng phân tích không còn bộ công thức dùng chung.',
 'diem_can_nho': ''}
SO_TAY['phan_tich.BoTongHop']["source"] = r'''
class BoTongHop:
    """Tính cùng một bộ chỉ số cho mọi nhóm chuyến.

    Tham so:
        cau_hinh: ngưỡng trễ và cỡ mẫu.
    Tra ve:
        Bộ tổng hợp chỉ số.
    Ngoai le:
        DuLieuError: dữ liệu không hợp lệ khi tổng hợp.
    """
'''

# ========================================================================================
# phan_tich.BoTongHop.__init__ | Tri | src/flight_weather/phan_tich.py:33
SO_TAY['phan_tich.BoTongHop.__init__'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 33,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Lưu phần cấu hình ngưỡng trễ và cỡ mẫu.',
 'dau_vao': 'cau_hinh.',
 'dau_ra': 'None; self.a.',
 'tai_sao_chon': 'Một nguồn ngưỡng cho tre, tre_dai và cờ mẫu nhỏ.',
 'neu_thieu': 'Các phép tính chỉ tiêu không đọc được ngưỡng.',
 'diem_can_nho': ''}
SO_TAY['phan_tich.BoTongHop.__init__']["source"] = r'''
def __init__(self, cau_hinh: CauHinh) -> None:
    self.a = cau_hinh["phan_tich"]
'''

# ========================================================================================
# phan_tich.BoTongHop._chi_so | Tri | src/flight_weather/phan_tich.py:36
SO_TAY['phan_tich.BoTongHop._chi_so'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 36,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Tạo Year/Month, phut, tre, tre_dai, phut_khi_tre và khong_huy.',
 'dau_vao': 'df có Cancelled và DepDelayMinutes, tùy chọn FlightDate.',
 'dau_ra': 'DataFrame chuẩn bị chỉ tiêu; chuyến hủy hoặc thiếu phút có tre=NA.',
 'tai_sao_chon': 'where(Cancelled.eq(0)) giữ riêng mẫu số; kiểu Float64 chứa được NA và các giá trị 0/1.',
 'neu_thieu': 'Các hàm tổng hợp thiếu cột trung gian; nếu điền tre=0 cho chuyến hủy/thiếu dữ liệu sẽ kéo '
              'tỷ lệ trễ xuống sai.',
 'diem_can_nho': 'copy(deep=False) là sao chép nông; code gán cột mới/thay cột trên d. Không được mô tả '
                 'thành deep copy. Chuyến đúng giờ có phut=0 vẫn tham gia trung bình phút trễ.'}
SO_TAY['phan_tich.BoTongHop._chi_so']["source"] = r'''
def _chi_so(self, df):
    if df.empty:
        raise DuLieuError("Không có chuyến bay")
    _kiem_tra_cot(df, ["Cancelled", "DepDelayMinutes"])
    d = df.copy(deep=False)
    if "FlightDate" in d:
        ngay = pd.to_datetime(d.FlightDate, errors="coerce")
        d["Year"], d["Month"] = ngay.dt.year, ngay.dt.month
    phut = pd.to_numeric(d.DepDelayMinutes, errors="coerce").where(d.Cancelled.eq(0))
    d["phut"] = phut
    d["tre"] = phut.ge(self.a["tre_phut"]).astype("Float64").where(phut.notna())
    d["tre_dai"] = phut.ge(self.a["tre_dai_phut"]).where(phut.notna()).astype(float)
    d["phut_khi_tre"] = phut.where(d.tre.eq(1))
    d["khong_huy"] = d.Cancelled.eq(0)
    return d
'''

# ========================================================================================
# phan_tich.BoTongHop._nhom | Tri | src/flight_weather/phan_tich.py:52
SO_TAY['phan_tich.BoTongHop._nhom'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 52,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Groupby các cột theo, agg số chuyến/phút, P90 rồi tính tỷ lệ trễ, hủy và cờ mẫu nhỏ.',
 'dau_vao': 'd đã có chỉ tiêu từ _chi_so; theo: list tên cột khác nhau, không rỗng.',
 'dau_ra': 'DataFrame mỗi dòng một nhóm, có mẫu số và chỉ tiêu; reset_index đưa khóa nhóm thành cột.',
 'tai_sao_chon': 'size đếm lịch bay, count(phut) đếm chuyến có dữ liệu trễ, sum(Cancelled) đếm hủy; '
                 'observed=True tránh nhóm categorical không xuất hiện.',
 'neu_thieu': 'Không có bảng chỉ tiêu theo nhóm; dùng cùng mẫu số cho trễ và hủy sẽ sai ý nghĩa.',
 'diem_can_nho': 'ty_le_cham_pct=100*so_chuyen_cham/co_du_lieu_tre; '
                 'ty_le_huy_pct=100*so_huy/so_chuyen_lich. mau_tre_nho chỉ đánh dấu, không tự loại nhóm.'}
SO_TAY['phan_tich.BoTongHop._nhom']["source"] = r'''
def _nhom(self, d, theo):
    if not theo or len(set(theo)) != len(theo):
        raise DuLieuError("Cần cột nhóm khác nhau và không rỗng")
    _kiem_tra_cot(d, theo)
    nhom = d.groupby(theo, observed=True, dropna=False)
    t = nhom.agg(
        so_chuyen_lich=("Cancelled", "size"),
        so_huy=("Cancelled", "sum"),
        so_chuyen=("khong_huy", "sum"),
        co_du_lieu_tre=("phut", "count"),
        so_chuyen_cham=("tre", "sum"),
        so_tre_dai=("tre_dai", "sum"),
        phut_cham_tb=("phut", "mean"),
        trung_vi_phut=("phut", "median"),
        phut_tb_khi_tre=("phut_khi_tre", "mean"),
        tong_phut_tre=("phut", "sum"),
    )
    t["p90_phut"] = nhom.phut.quantile(0.9)
    for c in ("so_huy", "so_chuyen_cham", "so_tre_dai"):
        t[c] = t[c].astype(int)
    n = t.co_du_lieu_tre.replace(0, np.nan)
    t["ty_le_cham_pct"] = 100 * t.so_chuyen_cham.astype(float) / n
    t["ty_le_tre_dai_pct"] = 100 * t.so_tre_dai / n
    t["ty_le_huy_pct"] = 100 * t.so_huy / t.so_chuyen_lich
    t["mau_tre_nho"] = t.co_du_lieu_tre.lt(self.a["mau_nho"])
    return t.reset_index()
'''

# ========================================================================================
# phan_tich.BoTongHop.tong_hop | Tri | src/flight_weather/phan_tich.py:79
SO_TAY['phan_tich.BoTongHop.tong_hop'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 79,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Ghép hai thao tác chuẩn bị chỉ tiêu rồi nhóm.',
 'dau_vao': 'df sạch; theo: list[str].',
 'dau_ra': 'DataFrame tổng hợp.',
 'tai_sao_chon': 'Điểm vào của lớp bảo đảm _nhom nhận đủ cột chỉ tiêu.',
 'neu_thieu': 'Người gọi lớp phải tự gọi _chi_so rồi _nhom đúng thứ tự.',
 'diem_can_nho': ''}
SO_TAY['phan_tich.BoTongHop.tong_hop']["source"] = r'''
def tong_hop(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tính số chuyến, tỷ lệ và phân vị theo nhóm.

    Tham so:
        df: bảng sạch.
        theo: các cột nhóm.
    Tra ve:
        Bảng có mẫu số trễ và hủy riêng biệt.
    Ngoai le:
        ThieuCotError: thiếu cột.
        DuLieuError: bảng hoặc danh sách nhóm rỗng.
    """
    return self._nhom(self._chi_so(df), theo)
'''

# ========================================================================================
# phan_tich.tong_hop | Tri | src/flight_weather/phan_tich.py:94
SO_TAY['phan_tich.tong_hop'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 94,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Wrapper công khai tổng hợp với cấu hình mặc định.',
 'dau_vao': 'df sạch; theo: list cột.',
 'dau_ra': 'DataFrame tổng hợp mới.',
 'tai_sao_chon': 'API ngắn cho notebook/test.',
 'neu_thieu': 'Mất hàm import từ flight_weather; các lớp phân tích có thể vẫn gọi BoTongHop trực tiếp.',
 'diem_can_nho': ''}
SO_TAY['phan_tich.tong_hop']["source"] = r'''
def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tổng hợp số liệu theo các cột được chỉ định.

    Tham so:
        df: bảng dữ liệu đã làm sạch.
        theo: danh sách tên cột dùng để nhóm.
    Tra ve:
        Bảng mới, mỗi dòng là một nhóm kèm thống kê mô tả.
    Ngoai le:
        ThieuCotError: thiếu cột phân tích hoặc cột nhóm.
        DuLieuError: bảng hoặc danh sách nhóm rỗng.
    """
    return BoTongHop(CauHinh()).tong_hop(df, theo)
'''

# ========================================================================================
# phan_tich.PhanTichJFK | Tri + Quy | src/flight_weather/phan_tich.py:109
SO_TAY['phan_tich.PhanTichJFK'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 109,
 'loai': 'lop',
 'nguoi': 'Tri + Quy',
 'tac_dung': 'Tạo đặc trưng thời gian/thời tiết, các bảng phân tích và tóm tắt từ bảng ghép.',
 'dau_vao': 'df đã ghép IEM; CauHinh.',
 'dau_ra': 'Đối tượng có df, bang, mo_ta; tao_bang trả dict bảng, tra_loi trả dict số liệu.',
 'tai_sao_chon': 'Giữ cùng DataFrame và bộ nhớ đệm để CSV và hình dùng chung số liệu; đây là thống kê mô '
                 'tả, không phải mô hình dự đoán.',
 'neu_thieu': 'Pipeline không có bảng trả lời câu hỏi và BoBieuDo không có đối tượng đầu vào.',
 'diem_can_nho': 'Lớp được chia theo phương thức cho Trí/Quý học sâu; cả hai phải hiểu __init__, tao_bang '
                 'và cấu trúc self.df.'}
SO_TAY['phan_tich.PhanTichJFK']["source"] = r'''
class PhanTichJFK:
    """Xây dựng các bảng trả lời câu hỏi nghiên cứu từ cùng một bảng ghép.

    Tham so:
        df: chuyến bay đã ghép IEM.
        cau_hinh: tham số phân nhóm.
    Tra ve:
        Đối tượng phân tích có bộ nhớ đệm bảng cho khâu vẽ.
    Ngoai le:
        DuLieuError: không có chuyến đủ dữ liệu trễ.
        ThieuCotError: thiếu trường bắt buộc.
    """
'''

# ========================================================================================
# phan_tich.PhanTichJFK.__init__ | Tri | src/flight_weather/phan_tich.py:122
SO_TAY['phan_tich.PhanTichJFK.__init__'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 122,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Lưu cấu hình, chuẩn bị chỉ tiêu, yêu cầu ít nhất một chuyến có độ trễ, kiểm tra cột và tạo '
             'đặc trưng.',
 'dau_vao': 'df hợp nhất; cau_hinh.',
 'dau_ra': 'None; self.bo, self.df, self.bang={}, self.mo_ta={}.',
 'tai_sao_chon': 'Kiểm tra sớm hợp đồng đầu vào, tạo đặc trưng trước khi tổng hợp/vẽ.',
 'neu_thieu': 'Các phương thức không có cột và trạng thái cần thiết.',
 'diem_can_nho': ''}
SO_TAY['phan_tich.PhanTichJFK.__init__']["source"] = r'''
def __init__(self, df: pd.DataFrame, cau_hinh: CauHinh) -> None:
    self.ch = cau_hinh
    self.a = cau_hinh["phan_tich"]
    self.bo = BoTongHop(cau_hinh)
    self.df = self.bo._chi_so(df)
    if not self.df.tre.notna().any():
        raise DuLieuError("Không có DepDelayMinutes hợp lệ của chuyến không hủy")
    _kiem_tra_cot(
        df,
        [
            "FlightDate",
            "Reporting_Airline",
            "Dest",
            "local_hour",
            "weather_time_utc",
            "p01i",
            "sknt",
            "vsby",
        ],
    )
    self._thoi_gian()
    self._thoi_tiet()
    self.bang = {}
    self.mo_ta = {}
'''

# ========================================================================================
# phan_tich.PhanTichJFK._thoi_gian | Tri | src/flight_weather/phan_tich.py:147
SO_TAY['phan_tich.PhanTichJFK._thoi_gian'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 147,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Tạo năm-tháng, thứ, mùa, khung giờ, tải chuyến theo giờ và nhãn nghỉ liên bang; bổ sung cột '
             'tùy chọn thiếu.',
 'dau_vao': 'self.df có FlightDate/local_hour và self.a.',
 'dau_ra': 'None; cập nhật self.df.',
 'tai_sao_chon': 'Dùng vector hóa dt, pd.cut, groupby.transform để giữ một dòng/chuyến và thêm đặc trưng.',
 'neu_thieu': 'Các bảng theo mùa/khung giờ/lịch mất khóa; các phân tích cột tùy chọn có thể KeyError.',
 'diem_can_nho': 'thu=day_of_week+1 nên 1=thứ Hai; mùa dùng month%12//3. USFederalHolidayCalendar chỉ nhãn '
                 'lịch liên bang, không đại diện mọi kỳ cao điểm bay.'}
SO_TAY['phan_tich.PhanTichJFK._thoi_gian']["source"] = r'''
def _thoi_gian(self):
    d = self.df
    ngay = pd.to_datetime(d.FlightDate, errors="coerce")
    if ngay.isna().any():
        raise DuLieuError("FlightDate thiếu hoặc không hợp lệ")
    d["FlightDate"] = ngay
    d["nam_thang"] = ngay.dt.strftime("%Y-%m")
    d["thu"] = ngay.dt.day_of_week + 1
    mua = self.a["mua"]
    d["mua_nam"] = pd.Categorical((ngay.dt.month % 12 // 3).map(dict(enumerate(mua))), mua)
    moc = self.a["khung_gio"]
    d["khung_gio"] = pd.cut(
        d.local_hour,
        moc,
        right=False,
        labels=[f"{a:02d} – < {b:02d}" for a, b in zip(moc, moc[1:])],
    )
    d["tai_gio"] = d.groupby(["FlightDate", "local_hour"]).Cancelled.transform("size")
    le = USFederalHolidayCalendar().holidays(ngay.min(), ngay.max(), return_name=True)
    d["dip_le"] = ngay.map(le).astype("string").fillna("Ngoài ngày nghỉ liên bang")
    for c in (
        "TaxiOut",
        "Distance",
        "ArrDelay",
        "DepDelay",
        "tran_may_ft",
        "tmpf",
        "gust",
        "relh",
    ):
        if c not in d:
            d[c] = np.nan
'''

# ========================================================================================
# phan_tich.PhanTichJFK._thoi_tiet | Tri | src/flight_weather/phan_tich.py:180
SO_TAY['phan_tich.PhanTichJFK._thoi_tiet'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 180,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Đánh dấu khớp, xử lý vết, phân mức số đo, điều kiện bay, ba ngưỡng bất lợi và tổ hợp.',
 'dau_vao': 'self.df đã ghép; ngưỡng YAML.',
 'dau_ra': 'None; thêm giang_thuy, muc_*, dieu_kien_bay, so_yeu_to, bat_loi, to_hop, khop, gap_bat_loi, '
           'du_so_do.',
 'tai_sao_chon': 'Chỉ xác định nhóm bất lợi/tham chiếu khi đủ cả ba chỉ báo; giữ dữ liệu thiếu ngoài phép '
                 'so sánh thay vì gán thành thời tiết tốt.',
 'neu_thieu': 'Không có nhóm thời tiết nhất quán; nếu mặc định thiếu=False có thể xếp nhầm chuyến thiếu dữ '
              'liệu vào tham chiếu.',
 'diem_can_nho': 'Bất lợi mặc định: p01i>=0.1 inch HOẶC sknt>=20 knot HOẶC vsby<3 dặm. Vết được coi là '
                 'biết lượng mưa dưới ngưỡng, không thay p01i bằng 0. Tổ hợp dùng trọng số 1,2,4 tạo mã '
                 '0..7.'}
SO_TAY['phan_tich.PhanTichJFK._thoi_tiet']["source"] = r'''
def _thoi_tiet(self):
    d = self.df
    khop = d.weather_time_utc.notna()
    # Sau ghép trái, cờ có thể là boolean chứa NA hoặc object khi đọc lại CSV.
    vet = pd.Series(False, index=d.index)
    if "mua_vet" in d:
        vet = d.mua_vet.eq(True).fillna(False).astype(bool)
    for c in ("p01i", "sknt", "vsby", "tran_may_ft"):
        d[c] = pd.to_numeric(d[c], errors="coerce").astype(float).where(khop)
    if "hien_tuong" not in d:
        d["hien_tuong"] = pd.NA
    d["hien_tuong"] = d.hien_tuong.astype("string").fillna("Thiếu thông tin").where(khop)
    d["giang_thuy"] = np.select(
        [d.p01i.eq(0), d.p01i.gt(0), vet], ["Khô", "Đo được", "Vết"], default="Thiếu số đo"
    )
    d["giang_thuy"] = d.giang_thuy.where(khop)
    for c, moc in self.a["moc"].items():
        d["muc_" + c] = _khoang(d[c], moc)
    mua = d.muc_p01i.cat.rename_categories(
        {d.muc_p01i.cat.categories[0]: f"> 0 – < {self.a['moc']['p01i'][0]}"}
    )
    d["muc_p01i"] = mua.cat.add_categories(["Khô", "Vết"]).cat.reorder_categories(
        ["Khô", "Vết", *mua.cat.categories]
    )
    d.loc[d.p01i.eq(0), "muc_p01i"] = "Khô"
    d.loc[vet, "muc_p01i"] = "Vết"
    d["muc_gust"] = d.muc_gust.cat.add_categories(["Không có số đo"]).fillna(
        "Không có số đo"
    )
    tran = d.tran_may_ft
    if "khong_tran" in d:
        trong = d.khong_tran.eq(True).fillna(False).astype(bool)
        tran = tran.mask(trong, np.inf)
        d["muc_tran_may_ft"] = d.muc_tran_may_ft.cat.add_categories(["Không có trần"])
        d.loc[trong, "muc_tran_may_ft"] = "Không có trần"
    c1, c2, c3 = self.a["dieu_kien_bay"]["tran_ft"]
    v1, v2, v3 = self.a["dieu_kien_bay"]["tam_nhin_dam"]
    dk = np.select(
        [
            (tran < c1) | (d.vsby < v1),
            (tran < c2) | (d.vsby < v2),
            (tran <= c3) | (d.vsby <= v3),
        ],
        ["LIFR", "IFR", "MVFR"],
        default="VFR",
    )
    d["dieu_kien_bay"] = pd.Categorical(dk, ["VFR", "MVFR", "IFR", "LIFR"])
    d.loc[tran.isna() | d.vsby.isna() | ~khop, "dieu_kien_bay"] = np.nan
    # Cả ba số đo phải biết để mẫu so sánh dùng cùng định nghĩa.
    n = self.a["bat_loi"]
    du = khop & (d.p01i.notna() | vet) & d.sknt.notna() & d.vsby.notna()
    yeu_to = pd.DataFrame(
        {
            "Mưa": d.p01i.ge(n["mua_in"]),
            "Gió": d.sknt.ge(n["gio_kt"]),
            "Tầm nhìn": d.vsby.lt(n["tam_nhin_dam"]),
        }
    )
    d["so_yeu_to"] = yeu_to.sum(axis=1).where(du).astype("Int64")
    d["bat_loi"] = d.so_yeu_to.gt(0).map({True: "Bất lợi", False: "Tham chiếu"})
    d["to_hop"] = (
        (yeu_to.astype(int) * [1, 2, 4])
        .sum(axis=1)
        .where(du)
        .map(
            {
                0: "Tham chiếu",
                1: "Mưa",
                2: "Gió",
                3: "Mưa + gió",
                4: "Tầm nhìn",
                5: "Mưa + tầm nhìn",
                6: "Gió + tầm nhìn",
                7: "Cả ba",
            }
        )
    )
    d["khop"] = khop
    d["gap_bat_loi"] = d.so_yeu_to.gt(0).fillna(False)
    d["du_so_do"] = du
'''

# ========================================================================================
# phan_tich.PhanTichJFK._them | Tri | src/flight_weather/phan_tich.py:261
SO_TAY['phan_tich.PhanTichJFK._them'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 261,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Lưu bảng không rỗng và mô tả vào hai dict.',
 'dau_vao': 'ten: khóa tương đối; bang: DataFrame; mo_ta: str.',
 'dau_ra': 'None; cập nhật self.bang và self.mo_ta.',
 'tai_sao_chon': 'Không xuất bảng rỗng; reset_index chuẩn hóa định dạng lưu.',
 'neu_thieu': 'Các hàm tính có thể chạy nhưng không đăng ký bảng/mục lục cho xuất CSV và vẽ.',
 'diem_can_nho': ''}
SO_TAY['phan_tich.PhanTichJFK._them']["source"] = r'''
def _them(self, ten, bang, mo_ta):
    if not bang.empty:
        self.bang[ten] = bang.reset_index(drop=True)
        self.mo_ta[ten] = mo_ta
'''

# ========================================================================================
# phan_tich.PhanTichJFK._nhom | Tri | src/flight_weather/phan_tich.py:266
SO_TAY['phan_tich.PhanTichJFK._nhom'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 266,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Lặp danh sách bảng cần nhóm, bỏ dòng thiếu khóa nhóm rồi dùng BoTongHop._nhom.',
 'dau_vao': 'muc: tiền tố; bang: bảng có chỉ tiêu; danh_sach ánh xạ tên sang (chuỗi cột, mô tả).',
 'dau_ra': 'None; đăng ký các bảng có dữ liệu.',
 'tai_sao_chon': 'Khai báo nhiều bảng bằng dữ liệu cấu hình ngắn thay vì lặp code groupby.',
 'neu_thieu': 'Nhiều bảng thời gian, thời tiết, hãng và tuyến không được tạo.',
 'diem_can_nho': 'Khác BoTongHop._nhom: helper này đăng ký nhiều bảng và chủ động bỏ NA ở khóa; '
                 'BoTongHop._nhom tính chỉ số một bảng nhóm.'}
SO_TAY['phan_tich.PhanTichJFK._nhom']["source"] = r'''
def _nhom(self, muc, bang, danh_sach):
    for ten, (cot, mo_ta) in danh_sach.items():
        khoa = cot.split()
        da_biet = bang.dropna(subset=khoa)
        if not da_biet.empty:
            self._them(muc + "/" + ten, self.bo._nhom(da_biet, khoa), mo_ta)
'''

# ========================================================================================
# phan_tich.PhanTichJFK._tong_quan | Tri | src/flight_weather/phan_tich.py:273
SO_TAY['phan_tich.PhanTichJFK._tong_quan'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 273,
 'loai': 'ham',
 'nguoi': 'Tri',
 'tac_dung': 'Tạo bảng chất lượng ghép, phân bố độ trễ, các bảng thời gian và thời tiết.',
 'dau_vao': 'self.df đã có chỉ tiêu/đặc trưng.',
 'dau_ra': 'None; ghi nhóm 01_tong_quan, 02_thoi_gian và 03_thoi_tiet vào self.bang.',
 'tai_sao_chon': 'Cho biết quy mô/mẫu số trước khi đọc khác biệt; nhóm hiện tượng theo tháng giữ cả chuyến '
                 'chưa ghép.',
 'neu_thieu': 'Mất các bảng nền mà phần vẽ đang truy cập, có nơi dùng b[key] sẽ KeyError nếu vẫn gọi vẽ.',
 'diem_can_nho': 'hien_tuong_theo_thang tính % trên toàn bộ lịch bay trong tháng, không phải % ngày có '
                 'hiện tượng; tháng không xuất hiện trong dữ liệu không được tự tạo ở bảng phân tích.'}
SO_TAY['phan_tich.PhanTichJFK._tong_quan']["source"] = r'''
def _tong_quan(self):
    d = self.df
    t = (
        d.groupby("nam_thang")
        .agg(
            so_chuyen=("khop", "size"),
            da_ghep=("khop", "sum"),
            du_ba_so_do=("du_so_do", "sum"),
        )
        .reset_index()
    )
    t["chua_ghep"] = t.so_chuyen - t.da_ghep
    t["ty_le_ghep_pct"] = 100 * t.da_ghep / t.so_chuyen
    self._them("01_tong_quan/chat_luong_ghep", t, "Độ phủ IEM và số chuyến đủ ba số đo")
    moc = sorted(set([self.a["tre_phut"], self.a["tre_dai_phut"], *self.a["moc_tre"]]))
    phut = d.phut.dropna()
    t = phut.groupby(_khoang(phut, moc), observed=True).agg(["size", "sum"])
    t.columns = ["so_chuyen", "tong_phut_tre"]
    t["ty_trong_chuyen_pct"] = 100 * t.so_chuyen / len(phut)
    t["ty_trong_phut_pct"] = 100 * t.tong_phut_tre / (phut.sum() or np.nan)
    self._them(
        "01_tong_quan/phan_phoi_muc_tre",
        t.rename_axis("muc_phut").reset_index(),
        "Tỷ trọng số chuyến và tổng số phút theo độ dài trễ",
    )
    self._nhom(
        "02_thoi_gian",
        d,
        {
            "nam": ("Year", "So sánh các năm"),
            "nam_thang": ("nam_thang", "Diễn biến từng tháng"),
            "thang": ("Month", "Tháng trong năm"),
            "thu": ("thu", "Thứ trong tuần, 1 là thứ Hai"),
            "gio": ("local_hour", "Giờ dự kiến tại sân bay"),
            "khung_gio": ("khung_gio", "Khung giờ địa phương"),
            "mua": ("mua_nam", "Mùa trong năm"),
            "mua_va_nam": ("mua_nam Year", "Mùa theo năm lịch"),
            "gio_thu": ("thu local_hour", "Giờ và thứ"),
            "gio_thang": ("Month local_hour", "Giờ và tháng"),
            "dip_le": ("dip_le", "Ngày nghỉ liên bang theo lịch Hoa Kỳ"),
            "mat_do": (
                "khung_gio muc_tai_gio",
                "Số chuyến theo lịch mỗi giờ trong từng khung giờ",
            ),
        },
    )
    # Theo yêu cầu hình 2: phân bố hiện tượng theo tháng, giữ cả phần thiếu.
    thang = d[["Month", "hien_tuong"]].copy()
    thang["hien_tuong"] = thang.hien_tuong.fillna("Chưa ghép IEM")
    t = thang.groupby(["Month", "hien_tuong"], observed=True).size()
    t = t.rename("so_chuyen_lich").reset_index()
    t["tong_chuyen_thang"] = t.groupby("Month").so_chuyen_lich.transform("sum")
    t["ty_trong_chuyen_pct"] = 100 * t.so_chuyen_lich / t.tong_chuyen_thang
    self._them(
        "03_thoi_tiet/hien_tuong_theo_thang", t,
        "Hiện tượng chính của chuyến theo tháng; mẫu số là toàn bộ lịch bay trong tháng",
    )
    w = d.loc[d.khop]
    self._nhom(
        "03_thoi_tiet",
        w,
        {
            "bat_loi": ("bat_loi", "Đối chiếu trễ và hủy theo ba ngưỡng thời tiết"),
            "so_yeu_to": ("so_yeu_to", "Số ngưỡng bất lợi đồng thời"),
            "to_hop": ("to_hop", "Tổ hợp mưa, gió và tầm nhìn bất lợi"),
            "hien_tuong": ("hien_tuong", "Hiện tượng ưu tiên từ mã IEM và METAR"),
            "giang_thuy": ("giang_thuy", "Khô, vết, đo được hoặc thiếu số đo"),
            "luong_mua": ("muc_p01i", "Lượng giáng thủy trong giờ qua (inch)"),
            "tam_nhin": ("muc_vsby", "Tầm nhìn (dặm)"),
            "toc_do_gio": ("muc_sknt", "Tốc độ gió (kt)"),
            "gio_giat": ("muc_gust", "Gió giật (kt)"),
            "nhiet_do": ("muc_tmpf", "Nhiệt độ (°F)"),
            "do_am": ("muc_relh", "Độ ẩm (%)"),
            "tran_may": ("muc_tran_may_ft", "Trần mây (ft)"),
            "dieu_kien_bay": ("dieu_kien_bay", "Nhóm tầm nhìn và trần mây"),
            "gio_dieu_kien": ("local_hour dieu_kien_bay", "Điều kiện bay theo giờ"),
            "nam_dieu_kien": ("Year dieu_kien_bay", "Điều kiện bay theo năm"),
            "mua_luong_mua": ("mua_nam muc_p01i", "Lượng giáng thủy (inch) theo mùa"),
            "gio_mua": ("local_hour giang_thuy", "Giờ dự kiến theo tình trạng giáng thủy"),
            "thang_bat_loi": ("Month bat_loi", "So sánh hai nhóm trong từng tháng"),
            "gio_bat_loi": ("local_hour bat_loi", "So sánh hai nhóm trong từng giờ"),
            "thang_nam_bat_loi": (
                "nam_thang bat_loi",
                "Diễn biến theo tháng và mức bất lợi",
            ),
        },
    )
'''

# ========================================================================================
# phan_tich.PhanTichJFK._doi_chieu | Quy | src/flight_weather/phan_tich.py:361
SO_TAY['phan_tich.PhanTichJFK._doi_chieu'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 361,
 'loai': 'ham',
 'nguoi': 'Quy',
 'tac_dung': 'So sánh các cặp điều kiện; tạo nền cùng năm-tháng/giờ và chênh lệch theo '
             'hãng/đích/tháng/giờ.',
 'dau_vao': 'self.df với tre, khop, các nhãn thời tiết và khóa nam_thang/local_hour.',
 'dau_ra': 'None; nhóm bảng 04_so_sanh.',
 'tai_sao_chon': 'Tỷ lệ nền được gán cho từng chuyến nhóm xét bằng join theo lịch; giảm khác biệt cơ cấu '
                 'lịch so với chỉ trừ hai trung bình toàn mẫu.',
 'neu_thieu': 'Không có bảng đối chiếu lịch và các ô giải thích chênh lệch; chỉ còn so sánh thô.',
 'diem_can_nho': 'Nền cùng lịch lấy mean(tre) của nhóm nền trong từng ô; sau inner join, '
                 'mean(chung.tre-chung.nen)*100. Chuyến xét không có nền bị loại khỏi so sánh cùng lịch. '
                 'Vẫn chưa kiểm soát hết hãng/tuyến, không chứng minh nhân quả.'}
SO_TAY['phan_tich.PhanTichJFK._doi_chieu']["source"] = r'''
def _doi_chieu(self):
    d = self.df
    n = self.a["bat_loi"]
    cac_cap = {
        "Bất lợi so với tham chiếu": (d.bat_loi.eq("Bất lợi"), d.bat_loi.eq("Tham chiếu")),
        "Có giáng thủy đo được so với khô": (d.p01i.gt(0), d.p01i.eq(0)),
        f"Gió ≥ {n['gio_kt']} kt so với thấp hơn": (
            d.sknt.ge(n["gio_kt"]),
            d.sknt.lt(n["gio_kt"]),
        ),
        f"Tầm nhìn < {n['tam_nhin_dam']} dặm so với cao hơn hoặc bằng": (
            d.vsby.lt(n["tam_nhin_dam"]),
            d.vsby.ge(n["tam_nhin_dam"]),
        ),
        "IFR/LIFR so với VFR": (
            d.dieu_kien_bay.isin(["IFR", "LIFR"]),
            d.dieu_kien_bay.eq("VFR"),
        ),
    }
    dong = []
    khoa = ["nam_thang", "local_hour"]
    for ten, (co, khong) in cac_cap.items():
        a = d.loc[co & d.khop & d.tre.notna(), [*khoa, "tre"]]
        b = d.loc[khong & d.khop & d.tre.notna(), [*khoa, "tre"]]
        nen = b.groupby(khoa).tre.mean().rename("nen")
        chung = a.join(nen, on=khoa, how="inner")
        if len(chung):
            dong.append(
                [
                    ten,
                    len(a),
                    len(b),
                    len(chung),
                    100 * (a.tre.mean() - b.tre.mean()),
                    100 * chung.tre.mean(),
                    100 * chung.nen.mean(),
                    100 * (chung.tre - chung.nen).mean(),
                ]
            )
    t = pd.DataFrame(
        dong,
        columns=[
            "so_sanh",
            "n_nhom_xet",
            "n_nhom_nen",
            "n_xet_co_doi_chieu",
            "chenh_tho_diem_pct",
            "tre_nhom_xet_pct",
            "tre_nen_cung_lich_pct",
            "chenh_cung_lich_diem_pct",
        ],
    )
    self._them(
        "04_so_sanh/cung_thang_gio", t, "Chênh lệch trong cùng năm-tháng và giờ dự kiến"
    )
    for cot, ten in [
        ("Reporting_Airline", "hang"),
        ("Dest", "diem_den"),
        ("Month", "thang"),
        ("local_hour", "gio"),
    ]:
        da_biet = d.dropna(subset=["bat_loi", "tre"])
        if da_biet.empty:
            continue
        t = da_biet.groupby([cot, "bat_loi"]).tre.agg(["mean", "size"]).unstack()
        if not {"Tham chiếu", "Bất lợi"}.issubset(t["mean"].columns):
            continue
        t = t.dropna()
        x = pd.DataFrame(
            {
                "n_tham_chieu": t["size"]["Tham chiếu"],
                "n_bat_loi": t["size"]["Bất lợi"],
                "tre_tham_chieu_pct": 100 * t["mean"]["Tham chiếu"],
                "tre_bat_loi_pct": 100 * t["mean"]["Bất lợi"],
            }
        )
        x["chenh_diem_pct"] = x.tre_bat_loi_pct - x.tre_tham_chieu_pct
        x["mau_nho"] = x[["n_tham_chieu", "n_bat_loi"]].min(axis=1) < self.a["mau_nho"]
        self._them(
            "04_so_sanh/chenh_lech_" + ten,
            x.reset_index(),
            "Chênh lệch tỷ lệ trễ giữa hai nhóm thời tiết (điểm phần trăm)",
        )
'''

# ========================================================================================
# phan_tich.PhanTichJFK._hang_va_tuyen | Quy | src/flight_weather/phan_tich.py:445
SO_TAY['phan_tich.PhanTichJFK._hang_va_tuyen'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 445,
 'loai': 'ham',
 'nguoi': 'Quy',
 'tac_dung': 'Tổng hợp theo hãng/tuyến, thị phần và so sánh hãng với các hãng còn lại cùng lịch.',
 'dau_vao': 'self.df có Reporting_Airline, Dest, tre và các đặc trưng.',
 'dau_ra': 'None; nhóm bảng 05_hang_bay và 06_diem_den.',
 'tai_sao_chon': 'Nền hãng khác loại chính hãng đang xét khỏi tổng; số trễ kỳ vọng được cân theo lịch của '
                 'hãng xét.',
 'neu_thieu': 'Thiếu bảng hãng/tuyến và đối chiếu nền hãng khác; hình tương ứng không có dữ liệu.',
 'diem_can_nho': 'tre_nen=count_hang*(sum_tre_khac/count_khac); mẫu không có hãng khác làm nền thành NA '
                 'rồi bị bỏ. Top tuyến chọn theo số lịch bay, không chọn theo tỷ lệ trễ cao nhất.'}
SO_TAY['phan_tich.PhanTichJFK._hang_va_tuyen']["source"] = r'''
def _hang_va_tuyen(self):
    d = self.df
    h = "Reporting_Airline"
    self._nhom(
        "05_hang_bay",
        d,
        {
            "tong_hop": (h, "Tỷ lệ trễ và hủy từng hãng"),
            "theo_nam": (h + " Year", "Hãng và năm"),
            "theo_mua": (h + " mua_nam", "Hãng và mùa"),
            "theo_mua_do": (h + " giang_thuy", "Hãng và giáng thủy"),
            "theo_dieu_kien": (h + " dieu_kien_bay", "Hãng theo điều kiện bay"),
            "theo_bat_loi": (h + " bat_loi", "Hãng theo nhóm thời tiết"),
            "theo_hien_tuong": (h + " hien_tuong", "Hãng theo hiện tượng chính"),
        },
    )
    t = d.groupby(["Year", h]).size().reset_index(name="so_chuyen_lich")
    t["thi_phan_pct"] = (
        100 * t.so_chuyen_lich / t.groupby("Year").so_chuyen_lich.transform("sum")
    )
    self._them("05_hang_bay/thi_phan", t, "Tỷ trọng chuyến theo lịch trong từng năm")
    khoa = ["nam_thang", "local_hour"]
    g = d.dropna(subset=["tre"]).groupby([*khoa, h]).tre.agg(["sum", "count"]).reset_index()
    tong = g.groupby(khoa)[["sum", "count"]].transform("sum")
    khac = tong - g[["sum", "count"]]
    g["tre_nen"] = g["count"] * khac["sum"] / khac["count"].replace(0, np.nan)
    t = (
        g.dropna(subset=["tre_nen"])
        .groupby(h)
        .agg(
            so_chuyen=("count", "sum"),
            so_tre=("sum", "sum"),
            so_tre_theo_nen=("tre_nen", "sum"),
        )
    )
    t["ty_le_cham_pct"] = 100 * t.so_tre / t.so_chuyen
    t["nen_hang_khac_pct"] = 100 * t.so_tre_theo_nen / t.so_chuyen
    t["chenh_diem_pct"] = t.ty_le_cham_pct - t.nen_hang_khac_pct
    self._them(
        "05_hang_bay/so_voi_hang_khac",
        t.reset_index(),
        "Đối chiếu với các hãng khác cùng năm-tháng và giờ, theo lịch của hãng xét",
    )
    self._nhom(
        "06_diem_den",
        d,
        {
            "tong_hop": ("Dest", "Tất cả điểm đến"),
            "cu_ly": ("muc_Distance", "Khoảng cách (dặm)"),
        },
    )
    top = d.Dest.value_counts().head(self.a["top_diem_den"]).index
    self._nhom(
        "06_diem_den",
        d.loc[d.Dest.isin(top)],
        {
            "top_theo_mua": ("Dest mua_nam", "Tuyến nhiều chuyến theo mùa"),
            "top_dieu_kien": (
                "Dest dieu_kien_bay",
                "Tuyến nhiều chuyến theo điều kiện bay",
            ),
            "top_bat_loi": ("Dest bat_loi", "Tuyến nhiều chuyến theo nhóm thời tiết"),
        },
    )
'''

# ========================================================================================
# phan_tich.PhanTichJFK._nguyen_nhan | Quy | src/flight_weather/phan_tich.py:510
SO_TAY['phan_tich.PhanTichJFK._nguyen_nhan'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 510,
 'loai': 'ham',
 'nguoi': 'Quy',
 'tac_dung': 'Tách cơ cấu lý do hủy và phân bổ phút trễ khi đến; tính cặp nguyên nhân cùng xuất hiện.',
 'dau_vao': 'self.df có Cancelled, CancellationCode và các cột nguyên nhân nếu có.',
 'dau_ra': 'None; nhóm 07_huy và 08_nguyen_nhan_bts khi đủ dữ liệu.',
 'tai_sao_chon': 'Hai loại kết quả có mẫu số khác nhau: lý do trong chuyến hủy và phút trong bản ghi đủ '
                 'năm nguyên nhân.',
 'neu_thieu': 'Không có bảng lý do hủy/nguyên nhân; không làm mất định nghĩa trễ khởi hành ở các bảng '
              'khác.',
 'diem_can_nho': 'WeatherDelay là phút trễ khi ĐẾN được BTS phân bổ, không bằng toàn bộ trễ đi có liên '
                 'quan thời tiết IEM. Một chuyến có thể có nhiều nguyên nhân nên số chuyến theo nguyên '
                 'nhân có thể chồng nhau.'}
SO_TAY['phan_tich.PhanTichJFK._nguyen_nhan']["source"] = r'''
def _nguyen_nhan(self):
    d = self.df
    huy = d.loc[d.Cancelled.eq(1)].copy()
    if not huy.empty and "CancellationCode" in d:
        huy["bat_loi"] = huy.bat_loi.astype("string").fillna("Thiếu số đo")
        huy["ly_do"] = (
            huy.CancellationCode.map(self.ch["bts"]["ly_do_huy"])
            .astype("string")
            .fillna("Chưa rõ")
        )
        for cot in ["Year", "Reporting_Airline", "bat_loi", "Month"]:
            t = (
                huy.groupby([cot, "ly_do"], dropna=False)
                .size()
                .reset_index(name="so_chuyen_huy")
            )
            tong = t.groupby(cot, dropna=False).so_chuyen_huy.transform("sum")
            t["ty_trong_pct"] = 100 * t.so_chuyen_huy / tong
            self._them("07_huy/ly_do_theo_" + cot, t, "Cơ cấu lý do trong các chuyến hủy")
    ma = self.a["nguyen_nhan"]
    cot = list(ma)
    if not set(cot).issubset(d):
        return
    hop_le = d.khong_huy & d[cot].notna().all(axis=1) & d[cot].sum(axis=1).gt(0)
    x = d.loc[hop_le, cot]
    if x.empty:
        return
    co = x.gt(0)
    t = pd.DataFrame(
        {"nguyen_nhan": pd.Series(ma), "so_chuyen_co": co.sum(), "phut": x.sum()}
    )
    t["ty_trong_phut_pct"] = 100 * t.phut / t.phut.sum()
    t["phut_tb_khi_co"] = t.phut / t.so_chuyen_co.replace(0, np.nan)
    self._them(
        "08_nguyen_nhan_bts/co_cau",
        t.sort_values("phut", ascending=False),
        "Phân bổ phút trễ khi đến theo BTS trên bản ghi đủ năm nguyên nhân",
    )
    cap = [[ma[i], ma[j], int((co[i] & co[j]).sum())] for i, j in combinations(cot, 2)]
    t = pd.DataFrame(cap, columns=["nguyen_nhan_1", "nguyen_nhan_2", "so_chuyen_cung_co"])
    t["ty_le_trong_mau_pct"] = 100 * t.so_chuyen_cung_co / len(x)
    self._them("08_nguyen_nhan_bts/cung_xuat_hien", t, "Hai nguyên nhân cùng có phút dương")
    for ten, c in {
        "nam": "Year",
        "thang": "Month",
        "gio": "local_hour",
        "hang": "Reporting_Airline",
        "dieu_kien": "dieu_kien_bay",
        "bat_loi": "bat_loi",
        "mua": "mua_nam",
        "nam_thang": "nam_thang",
        "hien_tuong": "hien_tuong",
    }.items():
        nhom = d.loc[hop_le].groupby(c, observed=True)
        t = nhom[cot].sum()
        tong = t.sum(axis=1)
        for k in cot:
            t[k + "_pct"] = 100 * t[k] / tong
        t["tong_phut"] = tong
        t["so_chuyen_phan_bo"] = nhom.size()
        self._them(
            "08_nguyen_nhan_bts/theo_" + ten,
            t.reset_index(),
            "Số phút và tỷ trọng theo nguyên nhân trễ khi đến",
        )
'''

# ========================================================================================
# phan_tich.PhanTichJFK._van_hanh | Quy | src/flight_weather/phan_tich.py:576
SO_TAY['phan_tich.PhanTichJFK._van_hanh'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 576,
 'loai': 'ham',
 'nguoi': 'Quy',
 'tac_dung': 'Phân tích TaxiOut, chênh lệch trễ đi-đến và thứ tự chuyến cùng máy bay tại JFK trong ngày.',
 'dau_vao': 'self.df; các cột tùy chọn TaxiOut, ArrDelay, DepDelay, Tail_Number, scheduled_departure_utc.',
 'dau_ra': 'None; nhóm bảng 09_van_hanh.',
 'tai_sao_chon': 'groupby/cumcount/shift khai thác thứ tự thời gian đã quan sát thay vì tự xây mô hình.',
 'neu_thieu': 'Mất phân tích vận hành bổ sung; bảng trễ/thời tiết chính vẫn có thể tính.',
 'diem_can_nho': "phut_giam=DepDelay-ArrDelay có thể âm. 'Chuyến trước' chỉ là chuyến khởi hành JFK trước "
                 'đó của cùng Tail_Number trong dữ liệu ngày đó, không phải toàn bộ hành trình máy bay qua '
                 'mọi sân bay.'}
SO_TAY['phan_tich.PhanTichJFK._van_hanh']["source"] = r'''
def _van_hanh(self):
    d = self.df
    lan = d.loc[d.khong_huy & d.TaxiOut.notna()]
    for c in (
        "local_hour",
        "Month",
        "Reporting_Airline",
        "dieu_kien_bay",
        "hien_tuong",
        "bat_loi",
    ):
        t = lan.groupby(c, observed=True).TaxiOut.agg(
            so_chuyen="size", trung_binh_phut="mean", trung_vi_phut="median"
        )
        self._them(
            "09_van_hanh/lan_banh_" + c,
            t.reset_index(),
            "Thời gian lăn bánh trước cất cánh",
        )
    bu = d.loc[d.tre.eq(1) & d.ArrDelay.notna() & d.DepDelay.notna()].copy()
    if not bu.empty:
        bu["phut_giam"] = bu.DepDelay - bu.ArrDelay
        bu["den_duoi_nguong"] = bu.ArrDelay.lt(self.a["tre_phut"]) * 100
        t = bu.groupby("Reporting_Airline").agg(
            so_chuyen=("phut_giam", "size"),
            phut_giam_tb=("phut_giam", "mean"),
            den_duoi_nguong_pct=("den_duoi_nguong", "mean"),
        )
        self._them(
            "09_van_hanh/bu_gio",
            t.reset_index(),
            "Chênh lệch trễ đi và đến trên chuyến trễ đi",
        )
    if "Tail_Number" in d and "scheduled_departure_utc" in d:
        x = d.loc[d.khong_huy & d.Tail_Number.notna()].sort_values(
            "scheduled_departure_utc"
        )
        g = x.groupby(["Tail_Number", "FlightDate"])
        x["thu_tu"] = g.cumcount() + 1
        x["chuyen_truoc"] = g.tre.shift().map({1: "Trễ", 0: "Dưới ngưỡng"})
        self._nhom(
            "09_van_hanh",
            x,
            {
                "thu_tu": ("thu_tu", "Thứ tự khởi hành cùng máy bay trong ngày"),
                "chuyen_truoc": (
                    "chuyen_truoc khung_gio",
                    "Chuyến trước của cùng máy bay tại sân bay đi",
                ),
            },
        )
'''

# ========================================================================================
# phan_tich.PhanTichJFK._su_kien | Quy | src/flight_weather/phan_tich.py:628
SO_TAY['phan_tich.PhanTichJFK._su_kien'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 628,
 'loai': 'ham',
 'nguoi': 'Quy',
 'tac_dung': 'Tổng hợp theo ngày, chọn ngày đủ mẫu trễ cao, độ tập trung phút trễ, tương quan và cửa sổ '
             'ngày bất lợi.',
 'dau_vao': 'self.df và cấu hình top_ngay, ty_trong_ngay, cua_so_ngay, so_su_kien.',
 'dau_ra': 'None; nhóm bảng 10_ngay, gọi _theo_gio nếu có thời điểm UTC.',
 'tai_sao_chon': "Tách thang ngày khỏi chuyến; validate='one_to_one' bảo vệ phép ghép hai bảng ngày, cửa "
                 'sổ không chồng giúp tránh lặp sự kiện.',
 'neu_thieu': 'Không có bảng ngày/sự kiện; _theo_gio không được gọi từ luồng này nên mất cả bảng quanh giờ '
              'bất lợi.',
 'diem_can_nho': 'Mưa/gió/tầm nhìn ngày được tóm tắt trên các chuyến đã ghép, không phải mọi giờ quan trắc '
                 'trong ngày. Tương quan dùng Pearson mặc định, không suy ra tác động.'}
SO_TAY['phan_tich.PhanTichJFK._su_kien']["source"] = r'''
def _su_kien(self):
    d = self.df
    ngay = self.bo._nhom(d, ["FlightDate"])
    thoi_tiet = (
        d.groupby("FlightDate")
        .agg(
            du_so_do=("du_so_do", "sum"),
            so_bat_loi=("gap_bat_loi", "sum"),
            gio_max_kt=("sknt", "max"),
            tam_nhin_min_dam=("vsby", "min"),
            mua_max_in=("p01i", "max"),
        )
        .reset_index()
    )
    t = ngay.merge(thoi_tiet, on="FlightDate", validate="one_to_one")
    t["bat_loi_pct"] = t.so_bat_loi * 100 / t.du_so_do.replace(0, np.nan)
    self._them("10_ngay/tung_ngay", t, "Lịch bay và thời tiết quan sát ở các giờ có chuyến")
    du = t.loc[~t.mau_tre_nho]
    self._them(
        "10_ngay/nhieu_tre",
        du.nlargest(self.a["top_ngay"], "ty_le_cham_pct"),
        "Ngày có tỷ lệ trễ cao nhất trong các ngày đủ mẫu",
    )
    tong = t.tong_phut_tre.sum()
    ds = []
    for pct in self.a["ty_trong_ngay"]:
        nhom = t.nlargest(int(np.ceil(len(t) * pct / 100)), "tong_phut_tre")
        ds.append(
            [
                pct,
                len(nhom),
                nhom.tong_phut_tre.sum(),
                _phan_tram(nhom.tong_phut_tre.sum(), tong),
            ]
        )
    self._them(
        "10_ngay/tap_trung",
        pd.DataFrame(
            ds, columns=["top_ngay_pct", "so_ngay", "phut_tre", "ty_trong_phut_pct"]
        ),
        "Tỷ trọng tổng phút trễ ở nhóm ngày có nhiều phút trễ nhất",
    )
    cot = ["bat_loi_pct", "gio_max_kt", "tam_nhin_min_dam", "mua_max_in"]
    corr = t[cot + ["ty_le_cham_pct", "ty_le_huy_pct"]].corr()
    self._them(
        "10_ngay/tuong_quan",
        corr.loc[cot, ["ty_le_cham_pct", "ty_le_huy_pct"]]
        .rename_axis("chi_tieu")
        .reset_index()
        .dropna(how="all", subset=["ty_le_cham_pct", "ty_le_huy_pct"]),
        "Tương quan Pearson theo ngày với tỷ lệ trễ và hủy",
    )
    ban_kinh = self.a["cua_so_ngay"]
    moc = []
    ds = []
    for ngay in (
        du.loc[du.so_bat_loi.gt(0)].sort_values("bat_loi_pct", ascending=False).FlightDate
    ):
        if any(abs((ngay - n).days) <= 2 * ban_kinh for n in moc):
            continue
        moc.append(ngay)
        x = t.loc[(t.FlightDate - ngay).dt.days.abs().le(ban_kinh)].copy()
        x["ngay_moc"] = ngay
        x["lech_ngay"] = (x.FlightDate - ngay).dt.days
        ds.append(x)
        if len(ds) >= self.a["so_su_kien"]:
            break
    if ds:
        self._them(
            "10_ngay/truoc_trong_sau",
            pd.concat(ds),
            "Quanh các ngày có tỷ lệ chuyến gặp bất lợi cao nhất, cửa sổ không chồng nhau",
        )
    if "scheduled_departure_utc" in d:
        self._theo_gio()
'''

# ========================================================================================
# phan_tich.PhanTichJFK._theo_gio | Quy | src/flight_weather/phan_tich.py:704
SO_TAY['phan_tich.PhanTichJFK._theo_gio'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 704,
 'loai': 'ham',
 'nguoi': 'Quy',
 'tac_dung': 'Gom theo giờ UTC, chọn mốc đủ mẫu và đủ tỷ lệ bất lợi, tổng hợp quanh các mốc tách nhau.',
 'dau_vao': 'self.df có scheduled_departure_utc; ngưỡng giờ YAML.',
 'dau_ra': 'None; thêm 10_ngay/quanh_gio_bat_loi nếu có mốc.',
 'tai_sao_chon': 'Tỷ lệ gộp lấy tổng tử/tổng mẫu ở mỗi độ lệch, tránh trung bình không trọng số của các tỷ '
                 'lệ giờ.',
 'neu_thieu': 'Không có diễn biến quanh mốc giờ; không ảnh hưởng khả năng lập bảng theo năm/tháng.',
 'diem_can_nho': 'Mặc định ít nhất 10 chuyến đủ số đo, >=50% gặp bất lợi; cửa sổ -3..+6 giờ. So sánh giờ '
                 'UTC thực, tránh trùng giờ địa phương lúc đổi DST; so_moc có thể đổi theo độ lệch.'}
SO_TAY['phan_tich.PhanTichJFK._theo_gio']["source"] = r'''
def _theo_gio(self):
    d = self.df
    gio = pd.to_datetime(d.scheduled_departure_utc, utc=True).dt.floor("h")
    t = d.groupby(gio).agg(
        so_chuyen=("khop", "size"),
        du=("du_so_do", "sum"),
        so_bat_loi=("gap_bat_loi", "sum"),
        tre=("tre", "sum"),
        co_tre=("tre", "count"),
        huy=("Cancelled", "sum"),
    )
    nguong = self.a["ty_le_bat_loi_gio_pct"]
    bat_loi = t.du.ge(self.a["gio_toi_thieu"]) & (t.so_bat_loi * 100 >= t.du * nguong)
    truoc, sau = self.a["gio_truoc"], self.a["gio_sau"]
    moc = []
    for g in t.index[bat_loi]:
        if not moc or g - moc[-1] > pd.Timedelta(hours=truoc + sau):
            moc.append(g)
    if not moc:
        return
    ds = []
    for buoc in range(-truoc, sau + 1):
        x = t.reindex(pd.DatetimeIndex(moc) + pd.Timedelta(hours=buoc)).dropna()
        if not x.empty:
            ds.append(
                [
                    buoc,
                    len(x),
                    x.so_chuyen.sum(),
                    _phan_tram(x.tre.sum(), x.co_tre.sum()),
                    _phan_tram(x.huy.sum(), x.so_chuyen.sum()),
                    _phan_tram(x.so_bat_loi.sum(), x.du.sum()),
                ]
            )
    self._them(
        "10_ngay/quanh_gio_bat_loi",
        pd.DataFrame(
            ds,
            columns=[
                "lech_gio",
                "so_moc",
                "so_chuyen_lich",
                "ty_le_cham_pct",
                "ty_le_huy_pct",
                "bat_loi_pct",
            ],
        ),
        f"Quanh giờ có ít nhất {nguong}% số chuyến đủ số đo gặp bất lợi",
    )
'''

# ========================================================================================
# phan_tich.PhanTichJFK.tao_bang | Quy | src/flight_weather/phan_tich.py:754
SO_TAY['phan_tich.PhanTichJFK.tao_bang'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 754,
 'loai': 'ham',
 'nguoi': 'Quy',
 'tac_dung': 'Điều phối các nhóm phân tích, tạo MUC_LUC và dùng cache ở những lần gọi sau.',
 'dau_vao': 'Trạng thái self.df và self.bang.',
 'dau_ra': 'dict[str, DataFrame], tên tương đối chưa có đuôi .csv; không ghi tệp.',
 'tai_sao_chon': 'Chỉ tính một lần để bước xuất CSV và bước vẽ dùng cùng bảng; I/O do QuyTrinh đảm nhiệm.',
 'neu_thieu': 'Pipeline không nhận được dict để xuất và vẽ; bỏ cache thì tính lại tốn thời gian.',
 'diem_can_nho': 'Nếu sửa self.df sau lần tao_bang đầu, cache có thể cũ: cần tạo đối tượng mới hoặc chủ '
                 'động xóa cache trước khi tính lại.'}
SO_TAY['phan_tich.PhanTichJFK.tao_bang']["source"] = r'''
def tao_bang(self) -> dict[str, pd.DataFrame]:
    """Lập các bảng có dữ liệu và mục lục kèm câu hỏi.

    Tham so:
        Không có.
    Tra ve:
        Ánh xạ tên tương đối chưa kèm đuôi CSV tới bảng.
    Ngoai le:
        DuLieuError: nhóm không hợp lệ.
    """
    if not self.bang:
        self._tong_quan()
        self._doi_chieu()
        self._hang_va_tuyen()
        self._nguyen_nhan()
        self._van_hanh()
        self._su_kien()
        self.bang["MUC_LUC"] = pd.DataFrame(
            [
                [ten + ".csv", self.mo_ta[ten], len(t)]
                for ten, t in sorted(self.bang.items())
            ],
            columns=["tep", "noi_dung", "so_dong"],
        )
    return self.bang
'''

# ========================================================================================
# phan_tich.PhanTichJFK.tra_loi | Quy | src/flight_weather/phan_tich.py:780
SO_TAY['phan_tich.PhanTichJFK.tra_loi'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 780,
 'loai': 'ham',
 'nguoi': 'Quy',
 'tac_dung': 'Tính các số tổng thể, tỷ lệ theo nhóm, chênh lệch điểm phần trăm và tỷ số.',
 'dau_vao': 'self.df đã tạo chỉ tiêu và nhãn nhóm.',
 'dau_ra': 'dict[str, object] số/chuỗi; float làm tròn 3 chữ số; bỏ tỷ lệ không xác định.',
 'tai_sao_chon': 'Một đầu ra nhỏ cho JSON và các chỉ số trên hình, dùng cùng định nghĩa tre/phut/bat_loi.',
 'neu_thieu': 'JSON tóm tắt và hình tổng quan thiếu chỉ số; các bảng chi tiết vẫn có thể được tính bằng '
              'tao_bang.',
 'diem_can_nho': 'Chênh lệch 30%-20%=10 điểm phần trăm; tỷ số=1.5. Không tự điền 0 khi nhóm không đủ dữ '
                 'liệu; không chia tỷ số cho nền bằng 0.'}
SO_TAY['phan_tich.PhanTichJFK.tra_loi']["source"] = r'''
def tra_loi(self) -> dict[str, object]:
    """Tính chỉ số toàn mẫu và chênh lệch giữa hai nhóm có đủ số đo.

    Tham so:
        Không có.
    Tra ve:
        Từ điển số hoặc chuỗi, bỏ qua tỷ lệ không xác định.
    Ngoai le:
        DuLieuError: mẫu trễ rỗng khi khởi tạo.
    """
    d = self.df
    kq = {
        "so_chuyen_lich": len(d),
        "so_chuyen_cham": int(d.tre.sum()),
        "so_chuyen_huy": int(d.Cancelled.sum()),
        "so_chuyen_chua_ghep": int((~d.khop).sum()),
        "so_chuyen_du_so_do": int(d.du_so_do.sum()),
        "so_chuyen_co_do_tre": int(d.tre.count()),
        "nguong_tre_phut": self.a["tre_phut"],
    }
    for ten, x in [
        ("", d),
        ("_tham_chieu", d.loc[d.bat_loi.eq("Tham chiếu")]),
        ("_bat_loi", d.loc[d.bat_loi.eq("Bất lợi")]),
        ("_kho", d.loc[d.giang_thuy.eq("Khô")]),
        ("_mua", d.loc[d.giang_thuy.eq("Đo được")]),
    ]:
        if len(x):
            kq["ty_le_huy" + ten + "_pct"] = float(100 * x.Cancelled.mean())
            if x.tre.count():
                kq["ty_le_cham" + ten + "_pct"] = float(100 * x.tre.mean())
                kq["phut_cham_tb" + ten] = float(x.phut.mean())
    for chi_tieu in ["ty_le_huy", "ty_le_cham"]:
        a, b = (kq.get(chi_tieu + s) for s in ("_bat_loi_pct", "_tham_chieu_pct"))
        if a is not None and b is not None:
            kq["chenh_" + chi_tieu + "_diem_pct"] = a - b
            if b:
                kq["ty_so_" + chi_tieu] = a / b
    if not d.du_so_do.any():
        kq["ghi_chu"] = "Không đủ số đo để so sánh thời tiết"
    return {k: round(v, 3) if isinstance(v, float) else v for k, v in kq.items()}
'''

# ========================================================================================
# phan_tich.tra_loi_cau_hoi | Quy | src/flight_weather/phan_tich.py:823
SO_TAY['phan_tich.tra_loi_cau_hoi'] = {'tep': 'src/flight_weather/phan_tich.py',
 'dong': 823,
 'loai': 'ham',
 'nguoi': 'Quy',
 'tac_dung': 'Wrapper công khai tạo PhanTichJFK mặc định rồi gọi tra_loi.',
 'dau_vao': 'df ghép.',
 'dau_ra': 'dict số liệu tóm tắt.',
 'tai_sao_chon': 'API ngắn để lấy câu trả lời mà không thao tác trực tiếp lớp.',
 'neu_thieu': 'Mất API xuất của gói; pipeline đang gọi self.pt.tra_loi trực tiếp.',
 'diem_can_nho': ''}
SO_TAY['phan_tich.tra_loi_cau_hoi']["source"] = r'''
def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tóm tắt tỷ lệ, độ trễ và chênh lệch liên quan tới thời tiết.

    Tham so:
        df: bảng chuyến bay đã ghép IEM.
    Tra ve:
        Các số liệu dùng trong báo cáo.
    Ngoai le:
        DuLieuError: không có dữ liệu phân tích.
        ThieuCotError: thiếu cột.
    """
    return PhanTichJFK(df, CauHinh()).tra_loi()
'''

def _chuan_chu(chu):
    return "".join(c for c in unicodedata.normalize("NFD", chu.casefold())
                   if unicodedata.category(c) != "Mn").replace("đ", "d")


def _kiem_tra_source():
    goc = Path(__file__).resolve().parents[1]
    loi = []
    thay = set()
    for tep, dau_vet in DAU_VET_SOURCE.items():
        p = goc / tep
        if not p.is_file():
            loi.append("Thiếu: " + tep)
            continue
        if hashlib.sha256(p.read_bytes()).hexdigest() != dau_vet:
            loi.append("Source đã đổi: " + tep)
        tree = ast.parse(p.read_text(encoding="utf-8-sig"))
        def walk(node, pre=""):
            for child in ast.iter_child_nodes(node):
                if isinstance(child, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                    q = pre + child.name
                    thay.add(p.stem + "." + q)
                    walk(child, q + ".")
        walk(tree)
    for q in sorted(thay - set(SO_TAY)):
        loi.append("Chưa có giải thích: " + q)
    for q in sorted(set(SO_TAY) - thay):
        loi.append("Không còn trong source: " + q)
    if loi:
        print("\n".join(loi))
        print("Cần đối chiếu/cập nhật sổ tay theo source mới trước khi học.")
        return 1
    print(f"Đã đối chiếu đủ {len(SO_TAY)} hàm/lớp; {len(DAU_VET_SOURCE)} tệp source khớp bản chụp.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Tra cứu chức năng và cách bảo vệ code JFK")
    parser.add_argument("--phan-cong", action="store_true", help="In phân công và bài tập chung")
    parser.add_argument("--nguoi", choices=["Duy", "Tri", "Quy"], help="Lọc người học sâu")
    parser.add_argument("--tim", help="Tìm theo tên hàm/lớp hoặc tên tệp; không phân biệt dấu/hoa")
    parser.add_argument("--code", action="store_true", help="In cả source gốc khi dùng --tim/--tat-ca")
    parser.add_argument("--tat-ca", action="store_true", help="In toàn bộ câu trả lời (dài)")
    parser.add_argument("--kiem-tra", action="store_true", help="Đối chiếu đủ định nghĩa và source hiện tại")
    args = parser.parse_args(argv)
    if args.kiem_tra:
        return _kiem_tra_source()
    if args.phan_cong or not any((args.nguoi, args.tim, args.tat_ca)):
        print(PHAN_CONG)
        if not any((args.nguoi, args.tim, args.tat_ca)):
            return 0
    found = []
    for key, r in SO_TAY.items():
        if args.nguoi and args.nguoi not in r["nguoi"]:
            continue
        if args.tim and _chuan_chu(args.tim) not in _chuan_chu(key + " " + r["tep"]):
            continue
        found.append((key, r))
    if not found:
        print("Không tìm thấy mục phù hợp. Dùng --nguoi hoặc một phần tên như ghep, _nhom, __init__.")
        return 1
    detail = args.tim is not None or args.tat_ca
    labels = [("tac_dung", "TÁC DỤNG"), ("dau_vao", "ĐẦU VÀO"), ("dau_ra", "ĐẦU RA / TÁC DỤNG PHỤ"),
              ("tai_sao_chon", "TẠI SAO CHỌN"), ("neu_thieu", "NẾU THIẾU"), ("diem_can_nho", "ĐIỂM CẦN NHỚ")]
    for key, r in found:
        print(f"\n{key} | {r['nguoi']} | {r['tep']}:{r['dong']}")
        if detail:
            for field, title in labels:
                if r[field]:
                    print(f"{title}: {r[field]}")
            if args.code:
                print("CODE GỐC:" + r["source"])
        else:
            print("  " + r["tac_dung"])
    print(f"\n{len(found)}/{len(SO_TAY)} mục. Dùng --tim <tên> --code để xem chi tiết.")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
