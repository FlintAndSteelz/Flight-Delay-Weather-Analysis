# Phân tích chậm chuyến bay và điều kiện thời tiết tại sân bay JFK

**Tên repository:** `Flight-Delay-Weather-Analysis`  
**Học phần:** Python cho Khoa học Dữ liệu  
**Nhóm thực hiện:** 03 thành viên  
**Phạm vi nghiên cứu:** Các chuyến bay khởi hành từ sân bay John F. Kennedy (JFK), New York, giai đoạn **2023–2025**.

Dự án sử dụng Python để thu thập, kiểm tra, làm sạch, kết hợp và phân tích **hai nguồn dữ liệu độc lập**: dữ liệu chuyến bay của Cục Thống kê Giao thông Vận tải Hoa Kỳ (BTS) và dữ liệu quan trắc thời tiết từ Iowa Environmental Mesonet (IEM). Mục tiêu là tìm hiểu những điều kiện thời tiết có liên quan đến tình trạng chậm chuyến, mô tả sự khác biệt theo thời gian và hãng hàng không, rồi trình bày kết quả bằng bảng thống kê và biểu đồ.

> **Trạng thái dự án:** Đang phát triển. Repository đã có các công cụ hỗ trợ tải và khảo sát dữ liệu; các module xử lý chính, chương trình chạy toàn bộ quy trình, bài kiểm thử và kết quả cuối cùng chưa được xác nhận hoàn thiện. README này mô tả trạng thái đang làm việc, không công bố kết quả nghiên cứu chưa được kiểm chứng.

## Cau hoi phan tich

Dự án tập trung trả lời các câu hỏi:

1. Những yếu tố thời tiết nào (ví dụ: mưa, tuyết, tầm nhìn, gió, nhiệt độ) có mối liên hệ với tình trạng chậm chuyến tại JFK?
2. Tỷ lệ và mức độ chậm chuyến thay đổi như thế nào theo giờ, ngày, tháng và mùa trong giai đoạn 2023–2025?
3. Tình trạng chậm chuyến khác nhau như thế nào giữa các hãng hàng không khai thác tại JFK?
4. Các chỉ số chậm chuyến thay đổi ra sao trước, trong và sau những đợt thời tiết bất thường hoặc sự kiện lớn được lựa chọn trên cơ sở dữ liệu?

**Lưu ý phương pháp:** Mối liên hệ thống kê không tự chứng minh quan hệ nhân quả. Không chỉ chọn các chuyến có `WeatherDelay > 0`, vì cách lọc đó sẽ bỏ qua phần lớn chuyến bay cần thiết để so sánh.

## Nguon du lieu

| Nguồn | Đơn vị cung cấp | Nội dung | Thư mục lưu |
|---|---|---|---|
| Chuyến bay | Bureau of Transportation Statistics (BTS) | Ngày bay, sân bay đi/đến, hãng hàng không, thời gian dự kiến/thực tế và các chỉ tiêu trễ chuyến | `data/raw/bts/` |
| Thời tiết | Iowa Environmental Mesonet (IEM) | Quan trắc thời tiết tại trạm JFK theo thời điểm, với các biến phụ thuộc dữ liệu được tải | `data/raw/weather/` |

- **Giai đoạn phân tích chính:** 01/01/2023–31/12/2025. Nhóm đã chuẩn bị các tệp BTS theo tháng cho 2022–2025; dữ liệu năm 2022 được giữ để phục vụ khảo sát hoặc mở rộng, **không mặc nhiên đưa vào kết quả chính**.
- **Phạm vi chuyến bay:** Các chuyến **khởi hành** từ JFK (`Origin == "JFK"`). Cần xử lý riêng chuyến hủy hoặc chuyển hướng khi tính các chỉ số trễ.
- **Kết hợp nguồn dữ liệu:** Dự kiến liên kết theo thời điểm chuyến bay và quan trắc thời tiết gần tương ứng, sau khi thống nhất múi giờ `America/New_York` và kiểm tra các trường hợp đổi giờ mùa hè.
- **Yêu cầu quy mô:** Phấn đấu bảo đảm bảng sau hợp nhất có ít nhất 20.000 dòng hợp lệ, đồng thời thống kê rõ các dòng không ghép được dữ liệu thời tiết.

**Nguyên tắc dữ liệu:** Giữ nguyên dữ liệu gốc trong `data/raw/`. Các tệp dữ liệu lớn không được commit lên GitHub; mỗi thành viên tự chuẩn bị dữ liệu theo hướng dẫn nhóm. Ghi rõ đường dẫn nguồn, thời điểm thu thập và điều kiện sử dụng trong báo cáo cuối kỳ.

## Cach chay

### 1. Chuẩn bị môi trường

Yêu cầu **Python 3.13**. Từ thư mục gốc của repository, mở PowerShell:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 2. Chuẩn bị dữ liệu đầu vào

Đặt các tệp ZIP BTS trong `data/raw/bts/` và tệp CSV thời tiết IEM trong `data/raw/weather/`. Kiểm tra đường dẫn trong `cau_hinh.yaml` trước khi chạy.

### 3. Sử dụng các script hỗ trợ

Các script hỗ trợ tải và kiểm tra dữ liệu BTS đã được tổ chức trong thư mục scripts/. Đây là các công cụ chuẩn bị dữ liệu, không thay thế chương trình chính chay.py.

```powershell
# Xem tham số của chương trình tải BTS tuần tự
python scripts/tai_bts_2022_2025.py --help

# Xem tham số của chương trình tải BTS song song
python scripts/tai_bts_6_luong.py --help

# Khảo sát dữ liệu BTS đã tải (cần có dữ liệu đầu vào)
python scripts/kiem_tra_du_lieu.py
```

Các lệnh `--help` chỉ hiển thị cách sử dụng. Lệnh khảo sát cần có dữ liệu thật và cấu hình phù hợp. Xem thêm `scripts/README.md` sau khi file này được cập nhật.

> Nếu đang ở branch `main` trước khi PR chuẩn hóa được gộp, tên script vẫn có thể là `inspect_data.py`, `download_bts_2022_2025.py` và `download_bts_6_workers.py`.

### 4. Chạy quy trình chính (đang phát triển)

Điểm vào chính theo thiết kế đồ án là `chay.py`. Giao diện dự kiến:

```powershell
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

**Chưa coi đây là lệnh chạy được:** `chay.py` hiện chưa được xác nhận hoàn thiện. Khi tích hợp xong, các giá trị giai đoạn dự kiến là `nap`, `lam-sach`, `phan-tich`, `bieu-do`, `tat-ca`. Chương trình phải chạy từ dữ liệu đầu vào, tạo lại kết quả và ghi nhật ký mà không phụ thuộc vào notebook.

## Cau truc thu muc

Cấu trúc đang sử dụng và các thư mục dự kiến của dự án:

```text
Flight-Delay-Weather-Analysis/
├── .gitignore
├── README.md
├── PHAN_CONG.md
├── requirements.txt
├── cau_hinh.yaml
├── chay.py
├── data/
│   ├── raw/
│   │   ├── bts/
│   │   └── weather/
│   ├── external/
│   ├── interim/
│   └── processed/
├── scripts/
│   ├── README.md
│   ├── kiem_tra_du_lieu.py
│   ├── tai_bts_2022_2025.py
│   └── tai_bts_6_luong.py
├── src/
│   └── flight_weather/
│       ├── __init__.py
│       ├── cau_hinh.py
│       ├── lop_co_so.py
│       ├── nap.py
│       ├── lam_sach.py
│       ├── phan_tich.py
│       └── bieu_do.py
├── tests/
│   ├── du_lieu_mau/
│   ├── test_nap.py
│   ├── test_lam_sach.py
│   ├── test_phan_tich.py
│   └── test_bieu_do.py
├── notebooks/
│   ├── 1.0-khao-sat-ban-dau.ipynb
├── ket_qua/
│   ├── hinh/
│   └── bang/
├── tai_lieu/
│   ├── BAO_CAO.pdf
│   ├── SLIDE.pdf
│   ├── tu_dien_du_lieu.md
```

**Ghi chú:** Đây là sơ đồ kết hợp các file đã có trên máy đang phát triển và những file cần tạo tiếp. Chưa phải tất cả các file kiểm thử được liệt kê đều đã tồn tại. Các file trong `scripts/` đang được đổi tên; Git có thể thể hiện chúng dưới dạng xóa tên cũ và thêm tên mới cho đến khi commit.

- `data/raw/`: dữ liệu nguồn nguyên gốc, không chỉnh sửa trực tiếp.
- `data/interim/`: dữ liệu trung gian.
- `data/processed/`: dữ liệu sạch và dữ liệu đã hợp nhất.
- `scripts/`: công cụ tải/khảo sát dữ liệu; không thay thế chương trình chính `chay.py`.
- `src/flight_weather/`: các module xử lý theo thiết kế OOP.
- `tests/`: các bài kiểm thử tự động và dữ liệu mẫu nhỏ.
- `ket_qua/`: bảng, biểu đồ và các kết quả do chương trình tạo ra.
- `tai_lieu/`: báo cáo, slide và tài liệu mô tả dữ liệu.

## Danh sach lop

Thiết kế hướng đối tượng dự kiến (tên và phân công trách nhiệm có thể được điều chỉnh trong quá trình triển khai):

| Lớp | Module | Trách nhiệm |
|---|---|---|
| `CauHinh` | `cau_hinh.py` | Đọc và kiểm tra cấu hình YAML; cung cấp thông số và đường dẫn |
| `NguonDuLieu` | `lop_co_so.py` | Lớp cơ sở trừu tượng (ABC), định nghĩa giao diện đọc dữ liệu |
| `NguonBTS` | `nap.py` | Nạp dữ liệu chuyến bay từ các file BTS ZIP/CSV |
| `NguonIEM` | `nap.py` | Nạp dữ liệu quan trắc thời tiết IEM |
| Các lớp điều phối/xử lý khác | Các module tương ứng | Làm sạch, hợp nhất, phân tích và trực quan hóa nếu cần |

Mục tiêu thiết kế là thể hiện **kế thừa, đa hình, composition, phương thức đặc biệt, `@property`, phương thức tĩnh hoặc phương thức lớp và ngoại lệ tự định nghĩa** bằng chức năng có ý nghĩa thực tế, không tạo lớp chỉ để đủ số lượng.

Các **hàm công khai theo giao diện đồ án** cần được hoàn thiện và xuất từ `src/flight_weather/__init__.py`:

```python
nap_du_lieu(duong_dan)
lam_sach(df)
thong_ke_lam_sach(truoc, sau)
tong_hop(df, theo)
tra_loi_cau_hoi(df)
ve_bieu_do(df, thu_muc_ra)
```

Tên hàm và chữ ký chi tiết phải được kiểm tra lại theo đề bài khi hoàn thiện; đoạn trên nhằm thể hiện đúng định hướng giao diện, **không khẳng định các hàm đã được triển khai**.

## Quyet dinh lam sach du lieu

Các nguyên tắc làm sạch và tích hợp dự kiến:

1. **Lọc đúng phạm vi:** chọn các bản ghi có sân bay xuất phát JFK và thời gian thuộc 2023–2025; vẫn lưu thống kê trước và sau lọc.
2. **Giá trị thiếu:** phân biệt biến thiếu dữ liệu với những tình huống nghiệp vụ như hủy chuyến; không thay thế giá trị thiếu bằng 0 một cách tùy tiện.
3. **Bản ghi trùng:** xác định khóa nhận dạng chuyến bay phù hợp trước khi loại bỏ trùng; thống kê số bản ghi bị loại.
4. **Kiểu dữ liệu:** chuẩn hóa ngày giờ, biến số và các cột phân loại; kiểm tra dữ liệu không hợp lệ trước khi chuyển kiểu.
5. **Thời gian và thời tiết:** thống nhất múi giờ; tránh ghép quan trắc sau thời điểm tham chiếu nếu điều đó gây sai lệch phân tích; thống kê các chuyến không ghép được.
6. **Khả năng lặp lại:** không ghi đè dữ liệu gốc, không biến đổi DataFrame đầu vào ngay tại chỗ trong hàm làm sạch, và ghi rõ các quyết định xử lý.

Các chỉ số theo dõi chất lượng làm sạch gồm: `gia_tri_thieu`, `ban_ghi_trung`, `kieu_sai` và `danh_muc_chuan_hoa` theo quy định của đồ án. Phần này sẽ được cập nhật bằng số liệu thực tế sau khi chạy pipeline.

## Ket qua chinh

**Chưa có kết quả phân tích cuối cùng được xác nhận.** Không đưa ra tỷ lệ chậm chuyến, hệ số tương quan hoặc kết luận về thời tiết khi chưa xử lý và kiểm tra đủ hai nguồn dữ liệu.

Các sản phẩm dự kiến:

- Bảng thống kê số chuyến bay, tỷ lệ chậm và thời gian chậm theo thời gian và hãng hàng không.
- Bảng mô tả chất lượng dữ liệu trước/sau làm sạch, số lượng bản ghi ghép thành công.
- Biểu đồ phân bố trễ chuyến, biến động theo thời gian và mối liên hệ với các điều kiện thời tiết.
- Các tệp kết quả trong `ket_qua/bang/`, `ket_qua/hinh/`, cùng báo cáo/slide trong `tai_lieu/`.

Khi hoàn thành, nhóm sẽ cập nhật phần này bằng kết quả thực tế có thể tái tạo từ `chay.py`.

## Moi truong

- **Ngôn ngữ:** Python 3.13; nội dung và tên do nhóm tự định nghĩa ưu tiên tiếng Việt. Các tên thư viện, từ khóa Python và cột của nguồn dữ liệu giữ nguyên theo đặc tả kỹ thuật.
- **Thư viện chính:** `pandas`, `numpy`, `matplotlib`, `seaborn`, `PyYAML`, `pytest`; danh sách phụ thuộc thực tế nằm trong `requirements.txt`. `scikit-learn` có thể được sử dụng nếu cần, nhưng mô hình máy học không phải mục tiêu bắt buộc của đồ án giai đoạn này.
- **Làm việc nhóm:** mỗi công việc phát triển trên branch riêng, mở Pull Request vào `main`, chỉ merge khi đã được review. Không push trực tiếp dữ liệu gốc, môi trường `.venv` hoặc kết quả sinh tự động.
- **Trạng thái hiện tại:** Trạng thái hiện tại: Nhóm đã chuẩn bị các script hỗ trợ dữ liệu và đang triển khai Configuration & OOP, gồm cau_hinh.py và lop_co_so.py. Các chức năng tiếp theo sẽ được phát triển trên branch cá nhân, review và tích hợp vào main.
- **Kiểm thử mục tiêu:** tối thiểu 12 bài kiểm thử tự động theo đề bài, bao gồm trường hợp dữ liệu rỗng, thiếu cột bắt buộc, toàn giá trị thiếu và tính ổn định của hàm làm sạch.

**Repository:** https://github.com/FlintAndSteelz/Flight-Delay-Weather-Analysis
