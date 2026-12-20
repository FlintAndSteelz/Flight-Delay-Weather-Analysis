# BÁO CÁO TIẾN ĐỘ DỰ ÁN
# FLIGHT DELAY & WEATHER ANALYSIS

**Phạm vi công việc:** Thu thập, chuẩn bị và làm sạch dữ liệu  
**Repository:** `FlintAndSteelz/Flight-Delay-Weather-Analysis`  
**Branch:** `QuyDoan`  
**Commit gần nhất:** `73e98c0`  
**Ngôn ngữ lập trình:** Python 3.13.13  
**Thư viện chính:** Pandas, NumPy, PyArrow, Pytest  
**Giai đoạn hiện tại:** Data Cleaning – Comprehensive Column Profiling

---

# 1. TỔNG QUAN DỰ ÁN

Dự án hướng đến việc phân tích mối quan hệ giữa tình trạng chậm chuyến bay và điều kiện thời tiết tại sân bay quốc tế John F. Kennedy (JFK), Hoa Kỳ.

Dự án sử dụng hai nguồn dữ liệu chính:

- **BTS (Bureau of Transportation Statistics):** Cung cấp dữ liệu về hoạt động hàng không, bao gồm lịch trình chuyến bay, thời gian khởi hành và đến, tình trạng chậm chuyến, hủy chuyến, chuyển hướng và các thông tin vận hành khác.
- **IEM (Iowa Environmental Mesonet):** Cung cấp dữ liệu quan trắc thời tiết lịch sử tại sân bay JFK.

Dự án được thực hiện bởi nhóm gồm 3 thành viên, với định hướng xây dựng một quy trình Data Science hoàn chỉnh, bao gồm thu thập dữ liệu, làm sạch dữ liệu, phân tích khám phá (EDA), phân tích thống kê, Machine Learning và xây dựng Dashboard.

# 2. THU THẬP VÀ CHUẨN BỊ DỮ LIỆU

## 2.1. Dữ liệu chuyến bay BTS

Đã thu thập dữ liệu BTS Reporting Carrier On-Time Performance trong 48 tháng, từ tháng 01/2022 đến tháng 12/2025.

Dữ liệu được cung cấp dưới dạng các tệp ZIP theo từng tháng.

Các công việc đã thực hiện:

- Tải xuống các tệp dữ liệu BTS theo tháng.
- Giải nén và kiểm tra các tệp ZIP.
- Khảo sát cấu trúc dữ liệu và tên các cột.
- Kiểm tra các dòng dữ liệu mẫu và kiểu dữ liệu.
- Chuyển đổi dữ liệu đã chuẩn bị sang định dạng Parquet.
- Lưu trữ các tệp Parquet trung gian trong thư mục `data/interim/bts/`.

**Phạm vi nghiên cứu hiện tại:** Từ tháng 01/2023 đến tháng 12/2025, tương ứng với 36 tệp dữ liệu theo tháng.

## 2.2. Dữ liệu thời tiết IEM

Đã thu thập dữ liệu quan trắc thời tiết lịch sử từ IEM tại sân bay JFK.

Theo kết quả kiểm tra trước đó, bộ dữ liệu thời tiết có khoảng 39.924 dòng và 33 cột.

Dữ liệu thời tiết được lưu trữ riêng với dữ liệu BTS nhằm phục vụ các bước làm sạch, chuẩn hóa và tích hợp dữ liệu tiếp theo.

## 2.3. Cấu trúc lưu trữ dữ liệu

Dự án được tổ chức theo cấu trúc thư mục riêng biệt:

```text
data/
├── raw/
│   ├── bts/
│   └── weather/
│
├── interim/
│   └── bts/
│
├── processed/
│
└── test/
```

Trong đó:
- `raw`: Lưu trữ dữ liệu gốc.
- `interim`: Lưu trữ dữ liệu trong quá trình xử lý trung gian.
- `processed`: Lưu trữ dữ liệu sau khi hoàn tất xử lý.
- `test`: Lưu trữ dữ liệu mẫu phục vụ kiểm thử.

Dữ liệu gốc và dữ liệu trung gian dung lượng lớn được quản lý riêng, không đưa trực tiếp lên GitHub.

# 3. KHẢO SÁT VÀ KIỂM TRA DỮ LIỆU

Trước khi xây dựng các hàm làm sạch, đã tạo một số Jupyter Notebook để khảo sát đặc điểm dữ liệu BTS.

Các nội dung đã thực hiện:

- Khảo sát cấu trúc dữ liệu ban đầu.
- Kiểm tra tên cột và kiểu dữ liệu.
- Kiểm tra điều kiện lọc các chuyến bay khởi hành từ JFK.
- Khảo sát các giá trị thiếu (Missing Values).
- Tìm hiểu về tối ưu hóa bộ nhớ.
- Kiểm tra các bản ghi trùng lặp (Duplicate Records).
- Khảo sát các biến định lượng và định tính.

Các Notebook đã tạo:

| Notebook | Nội dung |
|---|---|
| `check_origin_jfk.ipynb` | Kiểm tra và lọc dữ liệu chuyến bay khởi hành từ JFK |
| `check_missing_vals.ipynb` | Khảo sát các giá trị thiếu |
| `check_duplicates.ipynb` | Kiểm tra các bản ghi trùng lặp |
| `check_dtypes.ipynb` | Khảo sát kiểu dữ liệu định lượng và định tính |
| `check_va_toi_uu_bo_nho.ipynb` | Khảo sát kiểu dữ liệu và tối ưu hóa bộ nhớ |
| `check_validitydate.ipynb` | Notebook được tạo để tiếp tục khảo sát dữ liệu, cần hoàn thiện nội dung |

# 4. XÂY DỰNG CÁC HÀM LÀM SẠCH DỮ LIỆU

Các hàm xử lý dữ liệu được xây dựng trong module:

`src/flight_weather/lam_sach.py`

Quá trình phát triển tuân theo quy trình:

**Học lý thuyết → Thực hành trên Notebook → Viết hàm → Kiểm thử → Chuyển sang nội dung tiếp theo.**

## 4.1. Lọc dữ liệu chuyến bay JFK

Tên hàm: `loc_jfk()`

Mục đích:
- Kiểm tra sự tồn tại của cột sân bay khởi hành.
- Lọc các chuyến bay có sân bay khởi hành là JFK.
- Trả về DataFrame chứa các chuyến bay thỏa mãn điều kiện.

Hàm đã được sử dụng để lọc dữ liệu JFK từ các tệp BTS theo tháng và phục vụ quá trình tổng hợp dữ liệu 36 tháng.

## 4.2. Thống kê giá trị thiếu

Tên hàm: `thong_ke_missing()`

Mục đích:
- Tính số lượng giá trị thiếu của từng cột.
- Tính tỷ lệ giá trị thiếu.
- Trả về DataFrame tổng hợp kết quả thống kê.

Đã xây dựng bộ dữ liệu mẫu để kiểm tra kết quả của hàm.

Hàm đã được triển khai và kiểm thử trên dữ liệu mẫu. Việc đánh giá toàn diện nguyên nhân và đặc điểm thiếu dữ liệu trên toàn bộ 110 cột vẫn đang được thực hiện.

## 4.3. Kiểm tra và xử lý dữ liệu trùng lặp

Các hàm đã xây dựng:

- `kiem_tra_trung()`
- `xu_ly_trung()`

Mục đích:
- Phát hiện các bản ghi trùng lặp.
- Cho phép xác định các cột dùng để kiểm tra trùng lặp thông qua tham số `subset`.
- Loại bỏ các bản ghi trùng lặp bằng phương thức `drop_duplicates()`.
- Hỗ trợ các tùy chọn giữ lại bản ghi đầu tiên, cuối cùng hoặc loại bỏ toàn bộ các bản ghi trùng.

Đã xây dựng dữ liệu mẫu và thực hiện Unit Test để kiểm tra kết quả.

Khóa nghiệp vụ dùng để xác định một chuyến bay là bản ghi trùng lặp vẫn cần được đánh giá và xác nhận trước khi áp dụng trên toàn bộ dữ liệu thực tế.

## 4.4. Chuẩn hóa dữ liệu

Tên hàm: `chuan_hoa_du_lieu()`

Mục đích:
- Chuyển đổi các cột ngày tháng sang kiểu dữ liệu datetime.
- Chuẩn hóa các cột định tính được chỉ định.
- Loại bỏ khoảng trắng thừa ở đầu và cuối chuỗi.
- Chuẩn hóa chữ hoa đối với các giá trị văn bản.

Đã xây dựng DataFrame mẫu để kiểm tra kết quả chuyển đổi.

Đồng thời, đã thực hiện kiểm thử nhằm đánh giá:
- Khả năng chuyển đổi kiểu dữ liệu ngày tháng.
- Khả năng chuẩn hóa dữ liệu định tính.
- Khả năng bảo toàn DataFrame đầu vào, không làm thay đổi dữ liệu gốc.

## 4.5. Kiểm thử các hàm xử lý dữ liệu

Tệp kiểm thử:

`tests/test_lam_sach.py`

Sử dụng thư viện Pytest để kiểm thử các hàm đã xây dựng.

Các nội dung kiểm thử bao gồm:

- Thống kê giá trị thiếu.
- Kiểm tra bản ghi trùng lặp.
- Xử lý bản ghi trùng lặp.
- Chuẩn hóa dữ liệu.

Các bài kiểm thử được xây dựng dựa trên những DataFrame mẫu có kết quả mong đợi xác định trước.

Cần chạy lại toàn bộ bộ kiểm thử để xác nhận trạng thái cuối cùng của tất cả các hàm trước khi kết luận module làm sạch đã hoàn thiện.

# 5. KHẢO SÁT TOÀN DIỆN 110 CỘT DỮ LIỆU

Đây là một trong những kết quả quan trọng nhất của giai đoạn làm việc gần đây.

Thay vì chỉ kiểm tra một số cột riêng lẻ, phạm vi khảo sát đã được mở rộng sang toàn bộ cấu trúc dữ liệu BTS.

## 5.1. Tổng hợp 36 tệp dữ liệu theo tháng

Đã xác định được 36 tệp Parquet trong thư mục:

`data/interim/bts/`

Đã xây dựng quy trình xử lý gồm:

1. Đọc từng tệp Parquet theo tháng.
2. Lọc các chuyến bay khởi hành từ JFK.
3. Lưu trữ các DataFrame đã lọc.
4. Sử dụng `pd.concat()` để tổng hợp dữ liệu từ 36 tháng.

DataFrame kết quả:

`df_jfk_all`

## 5.2. Tổng quan bộ dữ liệu hiện tại

Kết quả khảo sát ban đầu:

| Chỉ tiêu | Kết quả |
|---|---:|
| Tổng số dòng | 361.156 |
| Tổng số cột | 110 |
| Số tệp Parquet | 36 |
| Phạm vi nghiên cứu dự kiến | 2023–2025 |

Lưu ý: Cần xác nhận lại ngày đầu, ngày cuối và tính liên tục của toàn bộ 36 tháng trước khi chốt phạm vi dữ liệu.

## 5.3. Xây dựng bảng Column Profiling

Đã xây dựng bảng thống kê tổng quan cho toàn bộ 110 cột với các chỉ tiêu:

| Chỉ tiêu | Ý nghĩa |
|---|---|
| `column` | Tên cột dữ liệu |
| `data_type` | Kiểu dữ liệu |
| `missing_count` | Số lượng giá trị thiếu |
| `missing_rate` | Tỷ lệ giá trị thiếu |
| `unique_count` | Số lượng giá trị khác nhau |

Bảng thống kê được thực hiện trên toàn bộ 110 cột thay vì chỉ lựa chọn một số biến định lượng hoặc định tính.

## 5.4. Một số phát hiện ban đầu

**1. Các cột có tỷ lệ Missing Values bằng 100%**

Một số cột liên quan đến hoạt động chuyển hướng chuyến bay (Diversion), chẳng hạn:

- `Div4WheelsOn`
- `Div4TotalGTime`
- `Div4LongestGTime`
- `Div4Airport`
- Một số cột thuộc nhóm `Div5`

Các cột này không có giá trị được ghi nhận trong DataFrame JFK hiện tại.

Cần tiếp tục tìm hiểu ý nghĩa nghiệp vụ trước khi đưa ra quyết định giữ lại hoặc loại bỏ.

**2. Các cột có giá trị thiếu trong nhóm thông tin khởi hành**

Một số ví dụ được ghi nhận:

| Cột dữ liệu | Số lượng thiếu | Tỷ lệ thiếu |
|---|---:|---:|
| `DepTime` | 6.939 | 1,92% |
| `DepDelay` | 6.943 | 1,92% |
| `DepDelayMinutes` | 6.943 | 1,92% |
| `DepDel15` | 6.943 | 1,92% |

Các biến này có tỷ lệ thiếu tương đối gần nhau. Cần tiếp tục phân tích mối liên hệ giữa giá trị thiếu và trạng thái chuyến bay để xác định nguyên nhân.

**3. Các cột thông tin sân bay khởi hành chỉ có một giá trị duy nhất**

Một số cột như:

- `OriginAirportID`
- `OriginAirportSeqID`
- `OriginCityMarketID`
- `Origin`
- `OriginCityName`
- `OriginState`

Chỉ có một giá trị khác nhau do dữ liệu đã được lọc theo điều kiện sân bay khởi hành là JFK.

Đây không nhất thiết là lỗi dữ liệu, nhưng cần đánh giá giá trị phân tích của các cột này trong những bước EDA và Machine Learning tiếp theo.

**Lưu ý:** Các kết quả trên mới là phát hiện ban đầu từ Column Profiling, chưa phải kết luận cuối cùng về chất lượng dữ liệu.

# 6. QUẢN LÝ MÃ NGUỒN VÀ PHIÊN BẢN

Dự án được quản lý trên GitHub.

Branch cá nhân hiện tại:

`QuyDoan`

Commit gần nhất:

`73e98c0`

Nội dung commit:

`Push các phần đầu của lam_sach.py gồm notebooks để check lí thuyết, file lam_sach chứa các hàm và test là các test chứa hàm vừa viết`

Các nội dung đã được đưa lên GitHub trong checkpoint này:

- Cập nhật module `lam_sach.py`.
- Cập nhật các tệp Unit Test.
- Cập nhật `requirements.txt`.
- Thêm các Notebook khảo sát dữ liệu.
- Xóa Notebook khảo sát ban đầu đã không còn sử dụng.

Dữ liệu gốc và các tệp dữ liệu trung gian dung lượng lớn được quản lý riêng, không đưa trực tiếp lên GitHub.

# 7. ĐÁNH GIÁ TIẾN ĐỘ HIỆN TẠI

| Hạng mục | Trạng thái |
|---|---|
| Thu thập dữ liệu BTS | Hoàn thành 48 tệp theo tháng |
| Thu thập dữ liệu IEM | Đã thu thập, cần tiếp tục chuẩn bị |
| Chuẩn bị dữ liệu BTS Parquet | Hoàn thành 36 tệp trong phạm vi nghiên cứu |
| Lọc dữ liệu JFK | Đã xây dựng |
| Hàm thống kê Missing Values | Đã xây dựng và kiểm thử dữ liệu mẫu |
| Hàm kiểm tra Duplicate | Đã xây dựng và kiểm thử dữ liệu mẫu |
| Hàm xử lý Duplicate | Đã xây dựng và kiểm thử dữ liệu mẫu |
| Hàm chuẩn hóa dữ liệu | Đã xây dựng và kiểm thử dữ liệu mẫu |
| Initial Column Profiling | Hoàn thành trên 110 cột |
| Đánh giá Missing Values toàn diện | Đang thực hiện |
| Phân loại 110 cột | Chưa hoàn thành |
| Đánh giá Data Validity | Chưa thực hiện |
| Cleaning Pipeline | Chưa hoàn thành |
| Final Cleaning Report | Chưa thực hiện |
| Tích hợp dữ liệu BTS và Weather | Chưa thực hiện trong quy trình hiện tại |

# 8. KẾ HOẠCH CÔNG VIỆC TIẾP THEO

Giai đoạn tiếp theo tập trung vào đánh giá chất lượng dữ liệu trước khi triển khai các thao tác làm sạch chuyên sâu.

## Bước 1. Đánh giá Missing Values

- Phân nhóm toàn bộ 110 cột theo tỷ lệ thiếu dữ liệu.
- Xác định các cột không có giá trị thiếu.
- Xác định các cột thiếu một phần dữ liệu.
- Xác định các cột thiếu hoàn toàn dữ liệu.
- Tìm hiểu nguyên nhân thiếu dữ liệu theo đặc điểm vận hành hàng không.

## Bước 2. Phân loại các cột dữ liệu

Phân loại toàn bộ 110 cột theo ý nghĩa nghiệp vụ, bao gồm:

- Thông tin định danh chuyến bay.
- Thông tin hãng hàng không.
- Thông tin sân bay.
- Lịch trình và thời gian chuyến bay.
- Thời gian chậm khởi hành và đến.
- Khoảng cách và thời lượng chuyến bay.
- Hủy chuyến và chuyển hướng.
- Nguyên nhân chậm chuyến.
- Các thông tin vận hành khác.

## Bước 3. Đánh giá tính hợp lệ của dữ liệu (Data Validity Assessment)

Xây dựng các quy tắc kiểm tra phù hợp với từng nhóm biến, tập trung vào:

- Các giá trị không hợp lệ.
- Các thông tin thời gian không thể xảy ra hoặc không nhất quán.
- Tính nhất quán giữa trạng thái chuyến bay và các thông tin vận hành.
- Các giá trị định lượng bất thường.
- Mối quan hệ giữa các biến có liên quan.

## Bước 4. Hoàn thiện module làm sạch dữ liệu

Tiếp tục xây dựng các hàm cần thiết trong `lam_sach.py`, kèm theo Unit Test tương ứng.

## Bước 5. Xây dựng Cleaning Pipeline

Kết hợp các hàm làm sạch thành một quy trình xử lý có thể tái sử dụng.

Đánh giá:
- Số lượng bản ghi trước và sau xử lý.
- Tình trạng Missing Values.
- Bản ghi trùng lặp.
- Bản ghi không hợp lệ.
- Tính toàn vẹn dữ liệu sau xử lý.

## Bước 6. Chuẩn bị dữ liệu cho phân tích

Xuất dữ liệu đã làm sạch sang định dạng Parquet và chuẩn bị cho các giai đoạn EDA, phân tích thống kê và tích hợp dữ liệu thời tiết.

# 9. NGUYÊN TẮC TRIỂN KHAI

Trong quá trình thực hiện, dự án tuân theo các nguyên tắc:

1. Hiểu đặc điểm dữ liệu trước khi triển khai các thao tác làm sạch.
2. Khảo sát toàn bộ các cột có liên quan, không chỉ lựa chọn một số biến thuận tiện.
3. Không tự động loại bỏ dữ liệu thiếu hoặc dữ liệu ngoại lệ khi chưa tìm hiểu nguyên nhân.
4. Xác định quy tắc nghiệp vụ trước khi thực hiện chuyển đổi dữ liệu.
5. Sử dụng DataFrame mẫu để thực hành và kiểm thử các hàm.
6. Đảm bảo khả năng tái sử dụng thông qua các hàm Python và quản lý phiên bản trên GitHub.
7. Giữ cho code đơn giản, dễ hiểu và tránh xây dựng các cấu trúc không cần thiết.
8. Duy trì quy trình học tập và phát triển: Lý thuyết → Notebook → Hàm xử lý → Unit Test → Nội dung tiếp theo.

# 10. TỔNG KẾT TIẾN ĐỘ

Thành quả chính của giai đoạn hiện tại là đã xây dựng được nền tảng chuẩn bị dữ liệu BTS và khung xử lý làm sạch dữ liệu ban đầu.

Cụ thể, đã thu thập và chuẩn bị dữ liệu chuyến bay theo tháng, xây dựng các hàm xử lý dữ liệu cơ bản, thiết lập quy trình kiểm thử và tổng hợp thành công 36 tệp Parquet thành một bộ dữ liệu JFK gồm 361.156 bản ghi và 110 cột.

Đặc biệt, phạm vi khảo sát đã được mở rộng từ việc kiểm tra một số biến riêng lẻ sang thống kê tổng quan toàn bộ 110 cột dữ liệu.

Hiện tại, dự án đang chuyển từ giai đoạn khảo sát ban đầu sang giai đoạn đánh giá chất lượng dữ liệu có hệ thống. Các công việc tiếp theo bao gồm phân tích Missing Values, phân loại biến, xây dựng quy tắc Data Validity và hoàn thiện Cleaning Pipeline trước khi chuyển sang EDA và Machine Learning.

**Kết luận:** Giai đoạn hiện tại đã hình thành nền tảng dữ liệu và các công cụ làm sạch ban đầu. Trọng tâm tiếp theo là đánh giá toàn diện chất lượng dữ liệu, bảo đảm dữ liệu đủ tin cậy trước khi sử dụng cho các phân tích và mô hình dự đoán.