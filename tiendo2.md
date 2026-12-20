Tính đến hiện tại, chúng ta đã làm được khá nhiều việc trong module lam_sach.py. Đặc biệt, dự án đã chuyển từ giai đoạn viết các hàm xử lý dữ liệu cơ bản sang giai đoạn khảo sát và đánh giá chất lượng dữ liệu thực tế (Data Quality Assessment).

Mình sẽ tổng hợp theo ba góc độ: những gì đã xây dựng, những gì đã phát hiện từ dữ liệu và những gì chúng ta có thể sử dụng cho các giai đoạn Data Science tiếp theo.
1. Những thành quả về mặt kỹ thuật
1.1. Đã xây dựng các hàm xử lý dữ liệu cơ bản
Module: src/flight_weather/lam_sach.py
Hàm	Chức năng	Ý nghĩa
loc_jfk()	Lọc chuyến bay khởi hành từ JFK	Giới hạn phạm vi nghiên cứu
thong_ke_missing()	Thống kê giá trị thiếu	Đánh giá chất lượng dữ liệu
kiem_tra_trung()	Kiểm tra bản ghi trùng	Phát hiện dữ liệu trùng lặp
xu_ly_trung()	Xử lý bản ghi trùng	Hỗ trợ làm sạch dữ liệu
chuan_hoa_du_lieu()	Chuẩn hóa dữ liệu	Chuẩn hóa ngày tháng và biến định tính

Chúng ta cũng đã xây dựng tests/test_lam_sach.py để kiểm thử các hàm bằng Pytest.

Một điểm quan trọng: các hàm đã được thực hành và kiểm tra trên dữ liệu mẫu, nhưng chưa phải tất cả đều đã được xác nhận hoạt động chính xác trên toàn bộ dữ liệu 361.156 dòng.
1.2. Đã xây dựng hệ thống Notebook khảo sát
Các Notebook đã tạo:
- check_dtypes.ipynb
- check_duplicates.ipynb
- check_missing_vals.ipynb
- check_origin_jfk.ipynb
- check_va_toi_uu_bo_nho.ipynb
- check_validitydate.ipynb
- check_validate_data.ipynb
Mục đích là tách biệt việc học lý thuyết, khảo sát dữ liệu và triển khai hàm xử lý.
1.3. Đã quản lý phiên bản trên GitHub
Branch: QuyDoan

Đã push

Commit: 73e98c0

Các nội dung chính:
- Cập nhật lam_sach.py.
- Cập nhật Unit Tests.
- Thêm các Notebook khảo sát.
- Cập nhật requirements.txt.
- Xóa Notebook khảo sát ban đầu theo chủ đích.

2. Những thông tin hữu ích đã khám phá từ dữ liệu thực tế
Đây là phần có giá trị nhất đối với dự án Data Science.
2.1. Đã xác định được quy mô dataset
Sau khi tổng hợp 36 tệp Parquet và lọc các chuyến bay khởi hành từ JFK:
361,156
Bản ghi chuyến bay


110
Cột dữ liệu


36
Tệp Parquet theo tháng


3 năm
Phạm vi 2023–2025



Điều này có nghĩa chúng ta đã có một DataFrame tương đối lớn để thực hiện EDA và các phân tích thống kê tiếp theo.
2.2. Đã thực hiện Comprehensive Column Profiling
Chúng ta đã tạo column_profile để thống kê toàn bộ 110 cột.

Năm chỉ tiêu đã được thống kê:
Chỉ tiêu	Ý nghĩa
column	Tên cột
data_type	Kiểu dữ liệu
missing_count	Số lượng giá trị thiếu
missing_rate	Tỷ lệ giá trị thiếu
unique_count	Số lượng giá trị khác nhau

Đây là bước quan trọng vì chúng ta đã có cái nhìn tổng quan về cấu trúc và chất lượng dữ liệu thay vì kiểm tra một vài cột riêng lẻ.
2.3. Phát hiện các cột thiếu hoàn toàn dữ liệu
Trong bảng profiling, chúng ta phát hiện một số cột thuộc nhóm Diversion có tỷ lệ Missing Values bằng 100%.

Ví dụ:
- Div4WheelsOn
- Div4TotalGTime
- Div4LongestGTime
- Div4WheelsOff
- Một số cột thuộc nhóm Div5.
Phát hiện đáng chú ý
Các cột này không có dữ liệu trong DataFrame JFK hiện tại.

Ý nghĩa: Có thể những biến này không cần thiết cho phạm vi phân tích hiện tại, nhưng chúng ta cần đánh giá ý nghĩa nghiệp vụ trước khi quyết định loại bỏ.
2.4. Phát hiện các cột có dữ liệu thiếu một phần
Một số kết quả profiling:
Cột	Missing Count	Missing Rate
DepTime	6.939	1,92%
DepDelay	6.943	1,92%
DepDelayMinutes	6.943	1,92%
DepDel15	6.943	1,92%

Đây là những biến rất quan trọng đối với bài toán dự đoán chậm chuyến.

Chúng ta đã xác định được nhóm biến cần điều tra sâu hơn thay vì tùy tiện điền giá trị thiếu.
2.5. Phát hiện các biến có một giá trị duy nhất
Do DataFrame đã được lọc theo điều kiện Origin = JFK, một số cột chỉ có một giá trị khác nhau:
- Origin
- OriginAirportID
- OriginAirportSeqID
- OriginCityMarketID
- OriginState
Điều này có ý nghĩa đối với Machine Learning:

Những biến không thay đổi trong toàn bộ dataset thường không mang thông tin phân biệt giữa các bản ghi và có thể không cần thiết làm feature đầu vào.

Tuy nhiên, chúng ta chưa loại bỏ các cột này.
3. Những phát hiện từ Missing Value Analysis
Đây là phần chúng ta đã bắt đầu phân tích sâu hơn thay vì chỉ thống kê số lượng Missing Values.
3.1. Phân nhóm Missing Values
Chúng ta đã thiết lập ba nhóm:
Nhóm	Điều kiện
No Missing	Missing Rate = 0%
Partial Missing	0% < Missing Rate < 100%
All Missing	Missing Rate = 100%

Mục tiêu là xác định cách đánh giá và xử lý khác nhau cho từng nhóm.
3.2. Phát hiện mối liên hệ giữa Cancelled và Missing Values
Đây là kết quả phân tích thực tế đáng chú ý nhất đến hiện tại.

Chúng ta sử dụng:
df_jfk_all.groupby("Cancelled")[    ["DepTime", "DepDelay", "DepDelayMinutes", "DepDel15"]].apply(lambda x: x.isna().mean() * 100).round(2)



Kết quả:
Missing Rate theo trạng thái hủy chuyến
Cancelled	DepTime	DepDelay	DepDelayMinutes	DepDel15
0	0%	0%	0%	0%
1	92,97%	93,02%	93,02%	93,02%


0%
Missing Rate của bốn biến trong nhóm chuyến bay không bị hủy.
~93%
Missing Rate của các biến trong nhóm chuyến bay bị hủy.

Từ kết quả này, chúng ta rút ra được:
1. Các chuyến bay không bị hủy có đầy đủ dữ liệu ở bốn biến đang khảo sát.
2. Các chuyến bay bị hủy có tỷ lệ thiếu dữ liệu rất cao ở nhóm biến khởi hành.
3. Missing Values có mối liên hệ rõ rệt với trạng thái hủy chuyến.
4. Không nên mặc định điền 0 vào những giá trị thiếu này.
Đây là một phát hiện nghiệp vụ có giá trị: dữ liệu thiếu có thể phản ánh tình trạng vận hành thực tế của chuyến bay.

Tuy nhiên, chúng ta chưa đủ bằng chứng để phân loại cơ chế thiếu dữ liệu thành MCAR, MAR hay MNAR.
