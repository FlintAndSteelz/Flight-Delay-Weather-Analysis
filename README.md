# Trễ khởi hành và thời tiết tại sân bay JFK

## Câu hỏi phân tích

Tỷ lệ chuyến bay khởi hành trễ từ 15 phút trở lên tại sân bay JFK thay đổi như thế nào theo điều kiện thời tiết, thời gian khởi hành dự kiến, hãng hàng không và thời gian trong giai đoạn 2023–2025?

Đơn vị phân tích là một chuyến theo lịch khởi hành tại JFK. BTS cho biết chuyến có trễ hoặc bị hủy. IEM cho biết điều kiện thời tiết tại sân bay trước giờ khởi hành dự kiến. Cả Project sẽ cần dùng cả hai bảng để so sánh theo thời tiết.

## Nguồn dữ liệu

| Nguồn | Phạm vi của bản dữ liệu nhóm cung cấp | Vị trí trong dự án |
|---|---|---|
| [BTS On-Time Performance](https://www.transtats.bts.gov/PREZIP/) | 36 ZIP tháng Reporting Carrier, từ 01/2023 đến 12/2025, gồm tất cả sân bay trong dữ liệu BTS. | `data/raw/bts/` |
| [Iowa Environmental Mesonet, ASOS](https://mesonet.agron.iastate.edu/request/download.phtml) | 39.924 quan trắc, 30 cột, trạm JFK, từ 2022 đến 2025, giờ UTC | `data/raw/weather/iem_jfk_2022_2025.csv` |

Cấu hình mặc định trỏ `duong_dan.bts` tới thư mục chứa 36 ZIP gốc. Ở bước `nap`, bộ nạp đọc các cột được chọn trong YAML từ từng ZIP, lọc các chuyến có `Origin = JFK` rồi ghi bảng trung gian `data/interim/bts.csv`. Thư mục `data/raw/bts/` chỉ chứa ZIP tháng để mỗi chuyến được đọc một lần. Nếu cần tải lại, lấy ZIP Reporting Carrier của BTS theo từng tháng và chọn trạm JFK, giờ UTC, đơn vị gốc cùng bản tin METAR trên IEM.

Hai nguồn được ghi công ở trên. Khi chuẩn bị hồ sơ nộp, nhóm cần đối chiếu điều kiện sử dụng và ngày tải gốc với nơi cung cấp. Các bản ZIP mã nguồn chưa lưu đủ thông tin này.

## Tải dữ liệu gốc (dataset)

Chỉ cần chọn **một trong hai cách** dưới đây. Dự án phân tích các chuyến khởi hành từ JFK trong giai đoạn 2023–2025. Dữ liệu thời tiết được lưu từ 2022 đến hết 2025.

### Cách 1 — Tải bộ dữ liệu của nhóm từ Google Drive (khuyến nghị)

[Mở thư mục dữ liệu gốc trên Google Drive](https://drive.google.com/drive/folders/1rcirCM06_SSS7WX8mdmfyVUiZjYcAQVN).

1. Mở thư mục [bts](https://drive.google.com/drive/folders/1ynU4rxaSsLT7aRiWlBHkpB4_ZlNwVwpV). Thư mục này chứa 48 tệp ZIP (2022–2025). Chỉ chọn 36 tệp của các năm **2023, 2024, 2025** rồi tải xuống.
2. Mở thư mục [weather](https://drive.google.com/drive/folders/1viOi5Z9yNsxz9YczqjIgMDIC00PpG_3u) và tải tệp `iem_jfk_2022_2025.csv`.
3. Nếu Google Drive đóng gói nhiều tệp tải xuống thành ZIP chung, giải nén lớp ZIP chung. Giữ nguyên từng ZIP tháng của BTS.
4. Đặt các tệp đúng vị trí theo cấu trúc thư mục ở cuối mục này.

Nên sử dụng bộ dữ liệu nhóm đã cung cấp để tái lập kết quả báo cáo.

### Cách 2 — Tải trực tiếp từ các nguồn chính thức

#### 2.1. Dữ liệu chuyến bay BTS (Bureau of Transportation Statistics)

- Nguồn: [BTS PREZIP](https://www.transtats.bts.gov/PREZIP/).
- Bộ dữ liệu: Reporting Carrier On-Time Performance (1987–present).
- Phạm vi: tháng 01/2023 đến tháng 12/2025, đủ 36 tệp ZIP. Dữ liệu thô bao gồm tất cả sân bay, chương trình sẽ lọc `Origin = JFK`.

Tải thủ công các tệp theo mẫu tên:

```text
On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2023_1.zip
...
On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_12.zip
```

Hoặc sử dụng script tải song song có sẵn trong dự án. Mở PowerShell tại thư mục chứa `chay.py`, sau đó chạy:

```powershell
python scripts/tai_bts_6_luong.py --nam 2023 --so-luong 6
python scripts/tai_bts_6_luong.py --nam 2024 --so-luong 6
python scripts/tai_bts_6_luong.py --nam 2025 --so-luong 6
```

Script lưu ZIP tại `data/raw/bts/` và bỏ qua các ZIP đã tồn tại nếu hợp lệ. Không chạy script thiếu tham số `--nam` nếu chỉ muốn tải 36 tháng, vì mặc định script tải cả năm 2022. Không giải nén từng ZIP tháng.

#### 2.2. Dữ liệu thời tiết IEM (Iowa Environmental Mesonet)

Mở [IEM ASOS/AWOS/METAR Data Download](https://mesonet.agron.iastate.edu/request/download.phtml) và chọn các thông số sau.

| Thông số | Giá trị |
|---|---|
| Network | New York ASOS (NY_ASOS) |
| Station | JFK — John F. Kennedy International Airport |
| Data | All available data (bao gồm METAR) |
| Start Date | 01/01/2022 |
| End Date | 01/01/2026 (không bao gồm ngày kết thúc) |
| Timezone | UTC |
| Data Format | CSV, comma-delimited |
| Latitude + Longitude | Không |
| Elevation | Không |
| Missing data | M |
| Trace reports | T |
| Report Types | Routine / Once Hourly và Specials |

Nhấn **Get Data**, lưu tệp CSV và đổi tên thành `iem_jfk_2022_2025.csv`. Đặt tại `data/raw/weather/`. Giữ nguyên đơn vị gốc của IEM (°F, knot, inch, dặm, ft). Không mở rồi lưu lại bằng Excel.

Bản dữ liệu nhóm có 39.924 bản tin IEM và 30 cột. Dữ liệu tải lại từ nguồn có thể có khác biệt do cơ sở dữ liệu được cập nhật. Khi cần tái lập chính xác báo cáo, ưu tiên Cách 1.

### Cấu trúc thư mục sau khi tải

Nếu clone từ GitHub, tự tạo các thư mục dữ liệu nếu chưa có. Đặt chúng ngay dưới thư mục gốc của dự án.

```text
MTH10605_DoAnCuoiKi/
├── chay.py
├── cau_hinh.yaml
├── data/
│   └── raw/
│       ├── bts/
│       │   ├── On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2023_1.zip
│       │   ├── ...
│       │   └── On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_12.zip
│       └── weather/
│           └── iem_jfk_2022_2025.csv
├── notebooks/
├── scripts/
└── src/
```

Kiểm tra nhanh bằng PowerShell:

```powershell
(Get-ChildItem data/raw/bts -File -Filter *.zip).Count
Test-Path data/raw/weather/iem_jfk_2022_2025.csv
```

Kết quả mong đợi lần lượt là `36` và `True`. Đối chiếu thêm mỗi năm có đủ 12 tháng. Không đặt ZIP tổng hợp hoặc ZIP năm 2022 vào thư mục BTS dùng cho lần chạy này. Sau đó thực hiện phần **Cach chay** bên dưới. Các thư mục trung gian và kết quả được chương trình tạo khi chạy.

## Cách chạy

Trong thư mục gốc, dùng PowerShell với Python 3.13. Chuẩn bị ZIP BTS và CSV IEM theo một trong hai cách tải dữ liệu ở trên. Thư mục `data/external/` dành cho bảng tra ngoài, hiện để trống.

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

Xem [mục lục CSV](ket_qua/bang/MUC_LUC.csv), [hình tổng hợp thời tiết](ket_qua/hinh/insight_01_bat_loi.png) và [tóm tắt](ket_qua/tom_tat.json) sau khi chạy. Có thể mở notebook trong Jupyter với kernel Python có các thư viện dự án. Notebook chỉ khảo sát; hình thử lưu ở thư mục tạm rồi xóa. Hai notebook chạy độc lập, ưu tiên CSV trung gian chưa làm sạch để chạy nhanh. Khi thay nguồn hoặc cấu hình nạp, đặt `SU_DUNG_BANG_TAM = False` trong notebook để đọc lại `data/raw/`, hoặc cập nhật bảng trung gian bằng `python chay.py --giai-doan nap`. Mở notebook bằng VS Code/Jupyter với kernel Python đã cài `requirements.txt`.

## Cấu trúc thư mục

- `chay.py` điều phối lệnh. `cau_hinh.yaml` quy định đầu vào, nơi lưu, khóa, mốc phân nhóm và seed.
- `src/flight_weather/` chứa bảy tệp Python, xuất sáu hàm qua `__init__.py`.
- `data/raw/` và `data/external/` dành cho đầu vào. `data/interim/` lưu bảng tạm và thống kê hai nguồn. `data/processed/chuyen_bay_thoi_tiet.csv` là bảng ghép.
- `tests/` có bốn mô-đun kiểm thử. `tests/du_lieu_mau/` chứa mẫu độc lập. `pytest.ini` khai báo đường dẫn import và vùng tạm riêng.
- [EDA trước tiền xử lý](notebooks/1.0-khao-sat-ban-dau.ipynb): khảo sát nguồn, phạm vi, dtype, missing, trùng, giá trị bất hợp lý, phân bố và bộ nhớ trước làm sạch.
- [EDA sau làm sạch](notebooks/2.0-eda-sau-lam-sach.ipynb): chuẩn bị bảng sạch bằng mã nguồn chung, kiểm tra kết quả xử lý và phép ghép, phân tích trễ/hủy, đối chiếu cùng lịch và xem toàn bộ biểu đồ. Hai notebook hợp nhất nội dung của 12 notebook trước đây.
- Mặc định xuất tối đa 8 hình insight; hình 1 có 6 chỉ số nhanh và 6 ô tổng quan, các hình còn lại gộp 3–6 ô cùng chủ đề. Hình 2 có ma trận hiện tượng theo tháng (% lịch bay), hình 4 thể hiện tỷ lệ trễ theo từng giờ địa phương 00h–23h. Đổi `bieu_do.kieu_xuat` trong YAML: `ghep` (mặc định), `don` (31 hình lẻ), `tat-ca` (cả hai). Hình 8 gồm phân bố số chuyến theo mức trễ, tỷ trọng phút trễ theo nhóm ngày và các ngày có tỷ lệ trễ cao. `bieu_do.mau` quy định bảng màu, với xanh lam ngả lục cho nhóm tham chiếu và cam đất cho nhóm bất lợi. Chỉ xuất hình có dữ liệu phù hợp. Cột gạch chéo chỉ nhóm có mẫu trễ nhỏ; ô trắng ở ma trận là thiếu dữ liệu hoặc không đủ mẫu. Hình mới chỉ trình bày lại bảng có sẵn trong `phan_tich.py`.
- [Ghi nhận thay đổi](tai_lieu/THAY_DOI.md) liệt kê thay đổi và các mục còn cần nhóm hoàn thiện trước khi nộp.
- `ket_qua/` có `bang/`, `hinh/`, `nhat_ky.log`, `tom_tat.json`. Git bỏ qua dữ liệu, đầu ra, bộ nhớ đệm và môi trường ảo.
- [Từ điển dữ liệu](tai_lieu/tu_dien_du_lieu.md) mô tả cột, đơn vị và cách đọc bảng. Báo cáo và slide của nhóm đặt trong `tai_lieu/` khi hoàn thành.
- [Phân công](PHAN_CONG.md) cần đối chiếu với lịch sử kho trước khi nộp. `DUONG_DAN_KHO.txt` giữ liên kết từ bản Quy-Doan.

Bản hợp nhất kế thừa quy tắc chuẩn hóa, đếm lỗi và thống kê mức trễ từ KhanhDuy, phép ghép theo thời điểm, phân tích theo nhóm và cấu trúc kiểm thử từ Quy-Doan, mẫu kiểm thử, khôi phục METAR và so sánh hãng cùng lịch từ TRIBACCO29_11. Mã đã được chỉnh sửa và bổ sung với hỗ trợ của Codex.

## Danh sách các lớp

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

## Quyết định làm sạch dữ liệu

| Khuyết tật hoặc tình huống | Xử lý trên bản dữ liệu kèm theo | Lý do |
|---|---|---|
| Ký hiệu thiếu và khóa trống | Chuẩn hóa 224.362 ô thuộc phạm vi đếm. Tách riêng T là vết giáng thủy. | Điền 0 sẽ làm tăng giả tạo số lần khô hoặc lặng gió. |
| Trùng khóa | Bỏ 2 bản tin IEM trùng trạm và thời điểm, ưu tiên bản tin đầy đủ hơn. BTS chỉ loại bản ghi giống nhau trên các cột nạp. | Tránh nhân số chuyến hoặc loại nhầm hai chuyến khác số hiệu. |
| Mã hỏng, số và giờ sai | Có 4.546 mã lỗi `#NAME?`. Đọc phần trước RMK trong METAR để xác định hiện tượng. Kiểm tra giờ HHMM và miền giá trị trước khi ghép. | Tránh suy diễn thời tiết tốt từ một mã bị hỏng. |
| Mã danh mục không thống nhất | Chuẩn hóa 507 ô bằng cách cắt khoảng trắng, viết hoa và ánh xạ theo YAML. | Giữ cùng một mã cho cùng trạm hoặc nhóm. |
| Khác múi giờ | Đổi giờ dự kiến từ America/New_York sang UTC bằng cách tách giờ và phút ra rồi chuyền về UTC bằng thư viện, xử lý giờ mùa hè và 2400. | Lệch giờ có thể gắn sai bản tin. |
| Quan trắc không khớp | Ghép trái theo Origin = station, lấy giờ IEM mới nhất không sau lịch bay và cách tối đa 60 phút. Giữ 70 chuyến không khớp. | Bảo toàn lịch bay và tránh dùng thông tin tương lai. |
| Chuyến hủy hoặc thiếu độ trễ | Tách mẫu tính tỷ lệ hủy và mẫu tính trễ. | Chuyến hủy không được tính là chuyến đúng giờ. |

## Kết quả chính

Có **76.022 trong 353.692 chuyến** có số liệu khởi hành trễ từ 15 phút, tương đương **21,494%**. Số phút trễ trung bình là **17,518**. Trong 361.156 chuyến theo lịch có **7.464 chuyến hủy** (2,067%).

Trong 360.916 chuyến có đủ ba chỉ báo, nhóm bất lợi đạt ít nhất một ngưỡng gồm giáng thủy từ 0,1 inch trong giờ qua, gió từ 20 knot hoặc tầm nhìn dưới 3 dặm. Nhóm tham chiếu không đạt ngưỡng nào.

| Điều kiện | Theo lịch | Đủ dữ liệu trễ | Trễ từ 15 phút | Phút trễ trung bình | Hủy |
|---|---:|---:|---:|---:|---:|
| Tham chiếu | 325.172 | 319.157 | 20,695% | 16,519 | 1,850% |
| Bất lợi | 35.744 | 34.305 | 28,891% | 26,736 | 4,026% |

Tỷ lệ trễ cao hơn **8,196 điểm phần trăm** ở nhóm bất lợi. Khi so với các chuyến tham chiếu cùng năm-tháng và giờ, chênh lệch là **8,461 điểm phần trăm**. Kết quả mô tả mối liên hệ. Sự khác biệt về hãng, điểm đến, lịch bay hoặc tình trạng chuyến trước cũng có thể góp phần vào chênh lệch.

### Bảng kết quả phân tích

Bộ dữ liệu JFK 2023–2025 cho ra **29 bảng phân tích**, một mục lục CSV và 8 hình tổng hợp. Khi chạy lại bước phân tích, chương trình dùng mục lục lần trước để dọn các CSV đã ngừng xuất.

- Muốn đọc diễn biến theo tháng, mở `02_thoi_gian/nam_thang.csv` để thấy số chuyến, tỷ lệ trễ, hủy và độ phủ quan trắc trên cùng một dòng.
- Muốn so ngưỡng thời tiết, mở `03_thoi_tiet/nguong_thoi_tiet.csv` và lọc một `yeu_to` trước khi so các mức. Bảng `03_thoi_tiet/hien_tuong.csv` cho biết thêm thời gian lăn bánh theo hiện tượng.
- Muốn so hãng, mở `05_hang_bay/tong_hop.csv`. Cột `n_cung_lich` cho biết bao nhiêu chuyến có hãng khác để đối chiếu trong cùng năm-tháng và giờ.
- Muốn tra ngày nhiều trễ hoặc diễn biến quanh ngày bất lợi, mở `10_ngay/tung_ngay.csv` và lọc theo `hang_ty_le_tre` hoặc `ngay_moc`.

## Môi trường

Đã chạy thử trên Windows 11, Python 3.13.16. Các phụ thuộc trực tiếp và phụ thuộc kéo theo được chọn từ `pip freeze` của môi trường đã kiểm thử và ghim ở [requirements.txt](requirements.txt). Seed 20262 áp dụng cho mẫu ngẫu nhiên trong notebook. Pipeline chính tính trên toàn bộ dữ liệu.
