# Trễ khởi hành và thời tiết tại sân bay JFK

## Cau hoi phan tich

Tại JFK giai đoạn 2023–2025, tỷ lệ trễ khởi hành, số phút trễ trung bình và tỷ lệ hủy khác nhau thế nào giữa các điều kiện thời tiết?

Đơn vị phân tích là một chuyến theo lịch khởi hành tại JFK. BTS cho biết chuyến có trễ hoặc bị hủy. IEM cho biết điều kiện thời tiết tại sân bay trước giờ khởi hành dự kiến. Cần cả hai bảng để so sánh theo thời tiết.

## Nguon du lieu

| Nguồn | Phạm vi của bản dữ liệu nhóm cung cấp | Vị trí trong dự án |
|---|---|---|
| [BTS On-Time Performance](https://www.transtats.bts.gov/PREZIP/) | ZIP tổng hợp JFK hoặc các ZIP tháng BTS. Bộ nạp chỉ đọc cột trong YAML và lọc sớm Origin = JFK ở từng ZIP; số tháng thực tế được kiểm tra trong notebook. | `data/raw/bts/JFK_Origin_All_36_Months.zip` |
| [Iowa Environmental Mesonet, ASOS](https://mesonet.agron.iastate.edu/request/download.phtml) | 39.924 quan trắc, 30 cột, trạm JFK, từ 2022 đến 2025, giờ UTC | `data/raw/weather/iem_jfk_2022_2025.csv` |

Cấu hình mặc định chọn đích danh ZIP tổng hợp JFK 36 tháng do nhóm cung cấp để đọc nhanh hơn và không đọc lặp các ZIP tháng. Bộ ZIP tháng hiện có 35 tệp, thiếu 10/2024. Nếu muốn dùng ZIP tháng, đổi `duong_dan.bts` thành một thư mục riêng chỉ chứa bộ tháng đầy đủ. Notebook hiển thị bảng tháng thực tế. Tên CSV trong ZIP ghi 48 tháng, nhưng cột `FlightDate` chỉ có 36 tháng. Không mở rồi lưu lại CSV bằng Excel. Nếu cần tải lại, lấy bảng Reporting Carrier của BTS theo tháng, lọc sân bay đi JFK và chọn trạm JFK, giờ UTC, đơn vị gốc cùng bản tin METAR trên IEM. Khi cấu hình đầu vào là thư mục, không trộn ZIP tổng hợp và ZIP tháng vì sẽ đọc trùng. Cấu hình mặc định là đường dẫn tệp cụ thể nên bỏ qua các ZIP tháng còn lưu trong cùng thư mục.

Hai nguồn được ghi công ở trên. Khi chuẩn bị hồ sơ nộp, nhóm cần đối chiếu điều kiện sử dụng và ngày tải gốc với nơi cung cấp. Các bản ZIP mã nguồn chưa lưu đủ thông tin này.

## Cach chay

Trong thư mục gốc, dùng PowerShell với Python 3.13. Bản giao tại máy đã có thư mục ZIP BTS và tệp IEM thô. Nếu tải mã từ GitHub, lấy bộ ZIP BTS và CSV IEM trong bản giao của nhóm và đặt đúng các vị trí trên. Thư mục `data/external/` dành cho bảng tra ngoài, hiện để trống.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\pytest.exe -q
.\.venv\Scripts\python.exe chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

Sau khi kích hoạt môi trường, có thể dùng trực tiếp `pytest -q` và `python chay.py`. Bốn bước độc lập dùng các lệnh sau theo thứ tự.

```powershell
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```

Bước sau đọc dữ liệu của bước trước. Khi chạy riêng, bước vẽ tính lại bảng để đồng bộ với JSON. Sau khi thay cấu hình hoặc đầu vào, chạy lại `tat-ca`. Mỗi lần chạy ghi mới nhật ký. Chạy kiểm thử không yêu cầu dữ liệu thật hoặc mạng.

Xem [mục lục CSV](ket_qua/bang/MUC_LUC.csv), [hình tổng hợp thời tiết](ket_qua/hinh/insight_01_bat_loi.png) và [tóm tắt](ket_qua/tom_tat.json) sau khi chạy. Có thể mở notebook trong Jupyter với kernel Python có các thư viện dự án. Notebook chỉ khảo sát; hình thử lưu ở thư mục tạm rồi xóa. Các notebook kiểm tra ưu tiên đọc CSV trung gian để chạy nhanh. Sau khi đổi dữ liệu hoặc YAML, chạy lại `tat-ca` trước khi mở notebook. Mở notebook bằng VS Code/Jupyter với kernel Python đã cài `requirements.txt`.

## Cau truc thu muc

- `chay.py` điều phối lệnh. `cau_hinh.yaml` quy định đầu vào, nơi lưu, khóa, mốc phân nhóm và seed.
- `src/flight_weather/` chứa bảy tệp Python, xuất sáu hàm qua `__init__.py`.
- `data/raw/` và `data/external/` dành cho đầu vào. `data/interim/` lưu bảng tạm và thống kê hai nguồn. `data/processed/chuyen_bay_thoi_tiet.csv` là bảng ghép.
- `tests/` có bốn mô-đun kiểm thử. `tests/du_lieu_mau/` chứa mẫu độc lập. `pytest.ini` khai báo đường dẫn import và vùng tạm riêng.
- [Notebook khảo sát](notebooks/1.0-khao-sat-ban-dau.ipynb) kiểm tra chất lượng dữ liệu và các mẫu số.
- Các notebook `check_*.ipynb` và `tao_du_lieu_jfk.ipynb` được cập nhật từ notebook cũ: kiểm tra dtype, trùng lặp, missing, phạm vi JFK, thời tiết, tính hợp lệ, cột phân tích và bộ nhớ. [Phân tích](notebooks/check_phan_tich.ipynb) và [biểu đồ](notebooks/check_bieu_do.ipynb) dùng đúng các lớp trong mã nguồn.
- Mặc định xuất tối đa 10 hình insight; hình 1 có 6 chỉ số nhanh và 6 ô tổng quan, các hình còn lại gộp 3–6 ô cùng chủ đề. Hình 2 có ma trận hiện tượng theo tháng (% lịch bay), hình 4 thể hiện tỷ lệ trễ theo từng giờ địa phương 00h–23h. Đổi `bieu_do.kieu_xuat` trong YAML: `ghep` (mặc định), `don` (31 hình lẻ), `tat-ca` (cả hai). Hai hình 9–10 đi sâu vào đối chiếu cùng lịch và diễn biến quanh mốc bất lợi, dùng các bảng phân tích đã có. `bieu_do.mau` quy định bảng màu rực rỡ, nhóm tham chiếu xanh dương và bất lợi hồng. Chỉ xuất hình có dữ liệu phù hợp. Cột gạch chéo chỉ nhóm có mẫu trễ nhỏ; ô trắng ở ma trận là thiếu dữ liệu hoặc không đủ mẫu. Hình mới chỉ trình bày lại bảng có sẵn trong `phan_tich.py`.
- [Ghi nhận thay đổi](tai_lieu/THAY_DOI.md) liệt kê thay đổi và các mục còn cần nhóm hoàn thiện trước khi nộp.
- `ket_qua/` có `bang/`, `hinh/`, `nhat_ky.log`, `tom_tat.json`. Git bỏ qua dữ liệu, đầu ra, bộ nhớ đệm và môi trường ảo.
- [Từ điển dữ liệu](tai_lieu/tu_dien_du_lieu.md) mô tả cột, đơn vị và cách đọc bảng. Báo cáo và slide của nhóm đặt trong `tai_lieu/` khi hoàn thành.
- [Phân công](PHAN_CONG.md) cần đối chiếu với lịch sử kho trước khi nộp. `DUONG_DAN_KHO.txt` giữ liên kết từ bản Quy-Doan.

Bản hợp nhất kế thừa quy tắc chuẩn hóa, đếm lỗi và thống kê mức trễ từ KhanhDuy, phép ghép theo thời điểm, phân tích theo nhóm và cấu trúc kiểm thử từ Quy-Doan, mẫu kiểm thử, khôi phục METAR và so sánh hãng cùng lịch từ TRIBACCO29_11. Mã đã được chỉnh sửa và bổ sung với hỗ trợ của Codex.

## Danh sach lop

| Lớp | Tệp | Trách nhiệm |
|---|---|---|
| DuAnError | lop_co_so.py | Làm gốc cho ngoại lệ của dự án. |
| CauHinhError | lop_co_so.py | Báo lỗi YAML và đường dẫn. |
| DuLieuError | lop_co_so.py | Báo dữ liệu không hợp lệ. |
| TepDuLieuError | lop_co_so.py | Báo lỗi khi đọc tệp. |
| ThieuCotError | lop_co_so.py | Nêu các cột bắt buộc còn thiếu. |
| NguonDuLieu | lop_co_so.py | Định nghĩa phương thức trừu tượng nạp nguồn, số dòng và thông tin ghi log. |
| CauHinh | cau_hinh.py | Kiểm tra cấu hình và quy đổi đường dẫn theo gốc kho. |
| NguonBTS | nap.py | Đọc trực tiếp CSV trong một hoặc nhiều ZIP. |
| NguonIEM | nap.py | Nạp CSV quan trắc. |
| BoLamSach | lam_sach.py | Chuẩn hóa từng nguồn và ghép theo trạm, thời gian. |
| ThongKeLamSach | lam_sach.py | Kiểm tra và trả bốn bộ đếm làm sạch. |
| BoTongHop | phan_tich.py | Tính chỉ tiêu theo các cột nhóm. |
| PhanTichJFK | phan_tich.py | Tạo bảng phân tích và câu trả lời định lượng. |
| BoBieuDo | bieu_do.py | Nhận đối tượng PhanTichJFK và vẽ từ chính bảng đã tính. |
| QuyTrinh | chay.py | Điều phối, ghi dữ liệu trung gian và xuất kết quả. |

## Quyet dinh lam sach du lieu

| Khuyết tật hoặc tình huống | Xử lý trên bản dữ liệu kèm theo | Lý do |
|---|---|---|
| Ký hiệu thiếu và khóa trống | Chuẩn hóa 224.362 ô thuộc phạm vi đếm. Tách riêng T là vết giáng thủy. | Điền 0 sẽ làm tăng giả tạo số lần khô hoặc lặng gió. |
| Trùng khóa | Bỏ 2 bản tin IEM trùng trạm và thời điểm, ưu tiên bản tin đầy đủ hơn. BTS chỉ loại bản ghi giống nhau trên các cột nạp. | Tránh nhân số chuyến hoặc loại nhầm hai chuyến khác số hiệu. |
| Mã hỏng, số và giờ sai | Có 4.546 mã lỗi `#NAME?`. Đọc phần trước RMK trong METAR để xác định hiện tượng. Kiểm tra giờ HHMM và miền giá trị trước khi ghép. | Tránh suy diễn thời tiết tốt từ một mã bị hỏng. |
| Mã danh mục không thống nhất | Chuẩn hóa 507 ô bằng cách cắt khoảng trắng, viết hoa và ánh xạ theo YAML. | Giữ cùng một mã cho cùng trạm hoặc nhóm. |
| Khác múi giờ | Đổi giờ dự kiến từ America/New_York sang UTC, xử lý giờ mùa hè và 2400. | Lệch giờ có thể gắn sai bản tin. |
| Quan trắc không khớp | Ghép trái theo Origin = station, lấy giờ IEM mới nhất không sau lịch bay và cách tối đa 60 phút. Giữ 70 chuyến không khớp. | Bảo toàn lịch bay và tránh dùng thông tin tương lai. |
| Chuyến hủy hoặc thiếu độ trễ | Tách mẫu tính tỷ lệ hủy và mẫu tính trễ. | Chuyến hủy không được tính là chuyến đúng giờ. |

## Ket qua chinh

Có **76.022 trong 353.692 chuyến** có số liệu khởi hành trễ từ 15 phút, tương đương **21,494%**. Số phút trễ trung bình là **17,518**. Trong 361.156 chuyến theo lịch có **7.464 chuyến hủy** (2,067%).

Trong 360.916 chuyến có đủ ba chỉ báo, nhóm bất lợi đạt ít nhất một ngưỡng gồm giáng thủy từ 0,1 inch trong giờ qua, gió từ 20 knot hoặc tầm nhìn dưới 3 dặm. Nhóm tham chiếu không đạt ngưỡng nào.

| Điều kiện | Theo lịch | Đủ dữ liệu trễ | Trễ từ 15 phút | Phút trễ trung bình | Hủy |
|---|---:|---:|---:|---:|---:|
| Tham chiếu | 325.172 | 319.157 | 20,695% | 16,519 | 1,850% |
| Bất lợi | 35.744 | 34.305 | 28,891% | 26,736 | 4,026% |

Tỷ lệ trễ cao hơn **8,196 điểm phần trăm** ở nhóm bất lợi. Khi so với các chuyến tham chiếu cùng năm-tháng và giờ, chênh lệch là **8,461 điểm phần trăm**. Kết quả mô tả mối liên hệ. Sự khác biệt về hãng, điểm đến, lịch bay hoặc tình trạng chuyến trước cũng có thể góp phần vào chênh lệch.

## Moi truong

Đã chạy thử trên Windows 11, Python 3.13.16. Các phụ thuộc trực tiếp và phụ thuộc kéo theo được chọn từ `pip freeze` của môi trường đã kiểm thử và ghim ở [requirements.txt](requirements.txt). Seed 20262 áp dụng cho mẫu ngẫu nhiên trong notebook. Pipeline chính tính trên toàn bộ dữ liệu. Lần kiểm tra `tat-ca` với ZIP tổng hợp hoàn tất trong 126,76 giây, tạo 84 bảng CSV và 31 PNG ở chế độ hình lẻ trước đây; cấu hình hiện tại xuất 8 PNG tổng hợp; thời gian thực tế phụ thuộc máy.
