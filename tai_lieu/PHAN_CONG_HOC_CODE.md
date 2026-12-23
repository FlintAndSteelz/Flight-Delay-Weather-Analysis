# Phân công học code để bảo vệ — nhóm 26

Đây là phân công học sâu và thực hành đề xuất, không phải xác nhận người đã viết
từng phần hoặc lịch sử commit. Tên theo PHAN_CONG.md hiện tại. Chia tới phương thức
vì phan_tich.py và bieu_do.py dài hơn nhiều so với các mô-đun còn lại.

| Thành viên | Phần học sâu, chịu trách nhiệm giải thích và thao tác |
|---|---|
| Vũ Khánh Duy — 25280004 | Toàn bộ chay.py, lop_co_so.py, cau_hinh.py, nap.py và __init__.py; trong BoBieuDo: _ve_ghep cùng ba hàm lồng, _bo_sung, ve; hàm ve_bieu_do. Nắm rõ cách chọn giai đoạn, I/O, xử lý lỗi và cách truyền hàm để dựng hình ghép/hình đơn. |
| Trương Đình Trí — 25280048 | Toàn bộ lam_sach.py; trong phan_tich.py: _phan_tram, _khoang, BoTongHop và wrapper tong_hop; PhanTichJFK.__init__, _thoi_gian, _thoi_tiet, _them, _nhom, _tong_quan. Trong BoBieuDo: __init__, _mau_cot, _khung, _luu, _cot, _duong, _so_sanh, _ma_tran, _ngang, _co_cau, _so_dep, _thoi_tiet_thang, _gio_tung_gio, _hang_cung_lich. |
| Doãn Trọng Quý — 25280122 | Trong PhanTichJFK: _doi_chieu, _hang_va_tuyen, _nguyen_nhan, _van_hanh, _su_kien, _theo_gio, tao_bang, tra_loi; wrapper tra_loi_cau_hoi. Trong BoBieuDo: _tong_quan_bat_loi cùng hàm lồng ngang, _doi_chieu_cung_lich, _thoi_tiet_tung_hang, _chenh_theo_gio, _quanh_moc_gio, _truoc_trong_sau. |

Khối lượng tham khảo (dòng không trống, không comment/docstring; mỗi dòng chỉ đếm
một lần ở định nghĩa cụ thể nhất): Duy **786**, Trí **786**, Quý **769**.
Số dòng chỉ là một chỉ báo; độ khó của làm sạch/ghép và đối chiếu cao hơn phần
khai báo bố cục hình. Phân công xen kẽ phần tính và phần dựng hình để chia cả hai.
Các khai báo lớp chung PhanTichJFK/BoBieuDo được học chung, không cộng vào phần riêng.
Quý có ít tên hàm hơn nhưng nhiều hàm dài và công thức đối chiếu; không chia chỉ
theo số tên hàm. Cả ba có một bài thực hành và cùng số lượt hỏi/đáp/thao tác.

## Các điểm nối phải dạy chéo

- Duy → Trí: _nguon(...).nap() trả DataFrame đã chọn cột/lọc JFK nhưng chưa làm sạch sâu.
  Trí giải thích lại vì sao bước sau vẫn cần xu_ly.
- Trí → Quý: bảng ghép giữ số dòng BTS; tre có thể NA; du_so_do quyết định mẫu so sánh
  thời tiết. Quý tự tính lại một nhóm bằng tay trên dữ liệu mẫu.
- Quý → Duy: tao_bang trả dict bảng, không ghi tệp; tra_loi trả dict chỉ số.
  Duy chỉ ra nơi xuất CSV/JSON và nơi gọi từng helper trong hình ghép.
- Cả ba: hiểu PhanTichJFK/BoBieuDo là lớp chứa trạng thái; học từng phương thức là
  phân công ôn tập, không tách lớp thành ba bản source khi chạy.

## Những gì cả ba phải tự làm được

1. Chỉ luồng gọi: __main__ → _main → CauHinh → QuyTrinh.chay → _nap → _lam_sach
   → _phan_tich → _bieu_do. Khi chạy bieu-do riêng, pt=None nên tự phân tích lại.
2. Nói chính xác đầu ra: nap/xu_ly/ghep/tong_hop trả DataFrame;
   tao_bang trả dict[str, DataFrame]; tra_loi trả dict; ve trả list[Path];
   QuyTrinh.chay và các bước của nó trả None nhưng ghi tệp/thay trạng thái.
3. Chỉ ra mẫu số: trễ / chuyến không hủy có số phút; hủy / tổng lịch bay.
   Ví dụ bốn chuyến: [4,25,55] phút của ba chuyến không hủy và một chuyến hủy:
   tỷ lệ trễ ngưỡng 15 là 2/3, tỷ lệ hủy là 1/4, phút TB là 84/3=28.
4. Giải thích merge_asof, backward, tolerance, UTC, 2400, mưa T, thiếu M,
   vì sao không điền thiếu bằng 0 và vì sao giữ chuyến không khớp thời tiết.
5. Giải thích self, __init__, super, ABC/abstractmethod, property, staticmethod,
   __getitem__/__len__/__repr__, wrapper, exception và bound method.
6. Tìm một hàm bằng Ctrl+F trong SO_TAY_BAO_VE_CODE.py, lần theo bên gọi/bên được gọi,
   nói rõ khác biệt giữa kết quả return, sửa dữ liệu tại chỗ và ghi tệp.

## Thực hành ngang nhau trước buổi bảo vệ

Mỗi người thực hiện đủ ba vai: người thao tác, người đóng vai thầy hỏi, người đối chiếu
source/test. Đổi vai sau mỗi lượt. Mỗi lượt chọn ngẫu nhiên một câu ở phần của người khác;
người phụ trách chỉ giải thích sau khi người đang thao tác đã tự trả lời.

- Duy chuẩn bị một thao tác lỗi đường dẫn/thiếu cột và một lần chạy từng giai đoạn;
  chỉ ra mã thoát, log và tệp mỗi bước. Tìm test_nap_du_lieu_quy_trinh_doc_lap.
- Trí chuẩn bị một ví dụ 2400, một mưa vết T và một phép ghép đúng biên 60 phút;
  giải thích bằng test_lam_sach.py và test_tong_hop_dung_nguong.
- Quý chuẩn bị phép tính nền cùng lịch, thay tre_phut từ 15 sang 30 trong cấu hình
  thử nghiệm, giải thích bảng/hình nào thay đổi; tìm test_tra_loi_cau_hoi_doi_nguong_yaml
  và test_ve_bieu_do_doi_chieu_va_su_kien.

Các thao tác thay dữ liệu/YAML nên làm trên bản sao hoặc cấu hình thử nghiệm và chạy
lại tat-ca khi muốn đầu ra đồng bộ. Chạy toàn bộ trên dữ liệu thật có thể mất vài phút.
Tests dùng dữ liệu mẫu, không cần mạng. Không học thuộc kết quả mẫu thành kết quả dữ liệu thật.

## Lệnh ôn tập (đứng tại gốc dự án)

```powershell
.\.venv\Scripts\python.exe tai_lieu/SO_TAY_BAO_VE_CODE.py --phan-cong
.\.venv\Scripts\python.exe tai_lieu/SO_TAY_BAO_VE_CODE.py --nguoi Duy
.\.venv\Scripts\python.exe tai_lieu/SO_TAY_BAO_VE_CODE.py --nguoi Tri
.\.venv\Scripts\python.exe tai_lieu/SO_TAY_BAO_VE_CODE.py --nguoi Quy
.\.venv\Scripts\python.exe tai_lieu/SO_TAY_BAO_VE_CODE.py --tim BoLamSach.ghep --code
.\.venv\Scripts\python.exe tai_lieu/SO_TAY_BAO_VE_CODE.py --kiem-tra
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

Sổ tay có **104 mục hàm/lớp**, gồm helper private, dunder và hàm lồng của source
chạy chính (chay.py và src/flight_weather), kèm source gốc từng mục. __init__.py chỉ
xuất sáu API, không có định nghĩa hàm/lớp riêng. Không bao gồm giải thích từng cell
notebook khảo sát hay từng hàm test; các tệp đó dùng làm ví dụ đối chiếu.

## Câu dễ trả lời sai

- Dự án hiện tính thống kê mô tả, không có lớp huấn luyện mô hình ML.
- __init__ trả None; gọi CauHinh(...) tạo đối tượng. _ma/_bts/_iem trả None nhưng sửa
  bảng đang xử lý; không được nói không có tác dụng vì không có return.
- Private theo quy ước dấu '_' vẫn được gọi trong Python; không phải cơ chế khóa truy cập.
- Wrapper công khai dùng CauHinh() mặc định; pipeline dùng đối tượng ch đọc từ --cau-hinh.
- Bỏ __repr__ chỉ làm log kém rõ, không tự làm sai dữ liệu; không nói mọi hàm đều bắt buộc
  về mặt toán học. Xóa định nghĩa nhưng giữ import/lời gọi sẽ lỗi trước khi xét nghiệp vụ.
- So sánh cùng lịch là đối chiếu mô tả theo năm-tháng và giờ, không phải hồi quy hay chứng
  minh thời tiết gây trễ. Cột nguyên nhân BTS nói về phân bổ trễ khi đến.
- Cache tao_bang có thể cũ nếu sửa self.df sau khi tính; kiểm tra audit hiện chỉ đối chiếu
  phạm vi và số dòng, không đủ phát hiện mọi thay đổi cấu hình hoặc nội dung.

## Trả lời nhanh về cú pháp, lớp và hàm thư viện đang dùng

| Thầy chỉ vào | Câu trả lời bám đúng code |
|---|---|
| self, __init__, super() | self là đối tượng đang nhận lời gọi; __init__ gán trạng thái sau khi đối tượng được tạo và trả None; super().__init__ dùng khởi tạo lớp cha để có đường dẫn/bộ đếm chung. |
| ABC, abstractmethod | NguonDuLieu khai báo hợp đồng nap; không tạo trực tiếp lớp còn phương thức trừu tượng. NguonBTS và NguonIEM triển khai cách đọc khác nhau. Bỏ ràng buộc không tự đổi dữ liệu, nhưng mất kiểm tra hợp đồng. |
| property, staticmethod | property cho phép ch.san_bay tính giá trị khi đọc thuộc tính; staticmethod như _gan_gia_tri/_so_dep không cần self. Decorator thể hiện cách gọi và phụ thuộc, không phải thuật toán tăng độ chính xác. |
| bound method, ham(*args) | self._nap là hàm đã gắn với đối tượng, chưa chạy; self._nap() mới chạy. _ve_ghep giữ hàm và tuple đối số, rồi *args bung tuple khi gọi. |
| __getitem__, __len__, __repr__ | Lần lượt hỗ trợ ch[ten], len(nguon), repr(nguon)/log %r. Thiếu __repr__ vẫn có biểu diễn mặc định; thiếu hai phương thức kia khiến cú pháp đang dùng không còn hoạt động. |
| pd.DataFrame / pd.Series | DataFrame là bảng nhiều cột; Series là một cột có index. Dự án dùng pandas để đọc CSV, chuẩn hóa và tổng hợp theo cột; bỏ pandas cần thay phần lớn xử lý bảng. |
| pd.to_numeric / to_datetime | Chuyển chuỗi sang số/ngày; errors='coerce' chuyển giá trị không đọc được thành NA/NaT để đánh dấu và xử lý tiếp. Không có nghĩa giá trị sai trở thành 0. |
| groupby.agg / transform | agg thu mỗi nhóm thành dòng kết quả; transform trả Series cùng chiều dài bảng để gắn tổng/tải giờ lên từng chuyến. Nhầm hai cách có thể làm sai số dòng/index. |
| pd.cut / Categorical | Chia số thành mức theo ngưỡng và giữ thứ tự nhóm; right=False dùng biên trái đóng. Thiếu bước này thì các bảng muc_* không có khóa nhóm. |
| pd.merge_asof | Trả bảng ghép theo thời điểm gần nhất đáp ứng cùng trạm, backward và tolerance. Chọn vì giờ quan trắc không bằng chính xác giờ chuyến; không phải nối mọi bản tin vào từng chuyến. |
| np.select / where / isfinite | Lần lượt chọn nhãn theo điều kiện có ưu tiên, giữ/mask giá trị theo điều kiện, nhận diện số hữu hạn. Kết quả vẫn cần quy tắc riêng cho dữ liệu thiếu. |
| Path / ZipFile | Path biểu diễn và thao tác đường dẫn; ZipFile mở thành viên CSV trong ZIP bằng context manager. Path không tự tạo tệp khi khởi tạo; with giúp đóng ZIP/CSV khi xong hoặc có lỗi. |
| Figure / Axes / SubFigure | Figure là toàn hình, Axes là vùng tọa độ vẽ, SubFigure chứa một phần bố cục ghép. Chọn giao diện Figure trực tiếp để xuất PNG mà không mở cửa sổ; savefig ghi tệp, không tính chỉ tiêu chuyến bay. |
| yaml.safe_load / json.dumps | safe_load đọc cấu hình thành cấu trúc Python; dumps chuyển cấu trúc Python sang chuỗi JSON. _ghi_json mới ghi chuỗi ra tệp; allow_nan=False yêu cầu số JSON hợp lệ. |
| __all__, wrapper | __all__ trong gói liệt kê sáu tên API cho import *, không khóa các tên private. Wrapper gọi các lớp với cấu hình mặc định; tách API ngắn khỏi cách điều phối dùng YAML riêng. |
| copy, attrs, cache | xu_ly tạo bản sao để giữ nguồn; attrs chứa audit trong RAM nhưng không đi theo CSV; self.bang là cache nên sửa df sau khi tạo bảng có thể làm cache cũ. Ba khái niệm này phục vụ ba mục đích khác nhau. |
