# Từ điển dữ liệu chuyến bay và thời tiết JFK

## Phạm vi

Bảng đầu ra `jfk_flights_weather.csv` được tạo cho các chuyến bay **dự kiến khởi hành từ JFK** trong giai đoạn 2023–2025. Mỗi dòng là một bản ghi chuyến bay BTS sau khi ghép với quan trắc IEM tại JFK gần nhất trước hoặc đúng giờ khởi hành dự kiến, với độ lệch tối đa 60 phút.

Bản kiểm tra trên dữ liệu đã ghép có 361.156 dòng, 51 cột, 7.464 chuyến bị hủy và 70 dòng không tìm được quan trắc phù hợp. Đây là số liệu đã kiểm tra trên file được cung cấp, không phải cam kết cho mọi lần chạy sau.

**Quy ước nguồn**. BTS là dữ liệu chuyến bay. IEM là dữ liệu thời tiết. “Tạo” là cột do chương trình tính từ các cột khác. Kiểu dữ liệu thực tế có thể thay đổi khi đọc lại CSV. Các giá trị trống phải được xử lý là thiếu dữ liệu theo ngữ cảnh.

## Thông tin chuyến bay

| Cột | Nguồn | Ý nghĩa và xử lý |
|---|---|---|
| FlightDate | BTS | Ngày chuyến bay theo lịch địa phương. |
| Origin | BTS | Mã sân bay xuất phát. Trong phạm vi này là JFK. |
| Dest | BTS | Mã sân bay điểm đến. |
| Reporting_Airline | BTS | Mã hãng báo cáo chuyến bay. |
| DOT_ID_Reporting_Airline | BTS | Mã định danh hãng do DOT cấp. |
| IATA_CODE_Reporting_Airline | BTS | Mã hãng theo IATA trong bản ghi BTS. |
| Flight_Number_Reporting_Airline | BTS | Số hiệu chuyến bay do hãng báo cáo. |
| Tail_Number | BTS | Số đăng ký máy bay. Có thể thiếu. |
| CRSDepTime | BTS | Giờ khởi hành dự kiến theo giờ địa phương JFK, dạng HHMM. Giá trị 2400 được xử lý là 00:00 ngày tiếp theo khi tạo thời điểm UTC. |
| DepTime | BTS | Giờ khởi hành thực tế theo giờ địa phương, dạng HHMM. Có thể thiếu, đặc biệt với chuyến hủy. |
| DepDelay | BTS | Chênh lệch phút khởi hành thực tế so với dự kiến. Số âm biểu thị khởi hành sớm. |
| DepDelayMinutes | BTS | Số phút khởi hành trễ. Chuyến sớm hoặc đúng giờ có giá trị 0. Giá trị thiếu không tự động là 0. |
| DepDel15 | BTS | 1 nếu khởi hành trễ từ 15 phút, 0 nếu không. Có thể thiếu. |
| Cancelled | BTS | 1 nếu chuyến bị hủy, 0 nếu không. |
| Diverted | BTS | 1 nếu chuyến chuyển hướng, 0 nếu không. |
| ArrDelay | BTS | Chênh lệch phút đến thực tế so với dự kiến. Số âm biểu thị đến sớm. |
| ArrDelayMinutes | BTS | Số phút đến trễ, giá trị sớm hoặc đúng giờ bằng 0. Có thể thiếu. |
| ArrDel15 | BTS | 1 nếu đến trễ từ 15 phút, 0 nếu không. Có thể thiếu. |
| TaxiOut | BTS | Thời gian lăn bánh từ cổng đến lúc cất cánh, đơn vị phút. Có thể thiếu. |
| Distance | BTS | Cự ly tuyến bay, đơn vị dặm. |
| CancellationCode | BTS | Mã lý do hủy chuyến. Thường chỉ có giá trị với chuyến bị hủy. |
| CarrierDelay | BTS | Số phút trễ đến được BTS quy cho hãng khi có ghi nhận nguyên nhân. |
| WeatherDelay | BTS | Số phút trễ đến được BTS quy cho thời tiết khi có ghi nhận nguyên nhân. Không đại diện cho mọi tác động của thời tiết lên khởi hành. |
| NASDelay | BTS | Số phút trễ đến được BTS quy cho hệ thống hàng không quốc gia khi có ghi nhận nguyên nhân. |
| SecurityDelay | BTS | Số phút trễ đến được BTS quy cho an ninh khi có ghi nhận nguyên nhân. |
| LateAircraftDelay | BTS | Số phút trễ đến được BTS quy cho máy bay đến muộn khi có ghi nhận nguyên nhân. |

Các cột nguyên nhân trễ có nhiều giá trị thiếu do điều kiện ghi nhận. Không mặc định thay giá trị thiếu bằng 0.

## Thời gian và kết quả ghép

| Cột | Nguồn | Ý nghĩa và cách tạo |
|---|---|---|
| scheduled_departure_utc | Tạo từ BTS | Kết hợp FlightDate và CRSDepTime theo múi giờ America/New_York, sau đó đổi sang UTC. Thời điểm mơ hồ hoặc không tồn tại do đổi giờ mùa hè được đặt NaT trong hàm hiện tại. |
| local_hour | Tạo từ BTS | Giờ khởi hành dự kiến tại JFK, tính bằng `(CRSDepTime // 100) % 24`. |
| month | Tạo từ BTS | Năm và tháng của FlightDate theo định dạng YYYY-MM. |
| weekday | BTS | Thứ trong tuần từ DayOfWeek. 1 là thứ Hai, 7 là Chủ nhật. |
| season | Tạo từ BTS | Mùa khí tượng theo tháng. DJF là tháng 12–2, MAM là 3–5, JJA là 6–8, SON là 9–11. |
| eligible_departure | Tạo từ BTS | Theo code hiện tại, True khi Cancelled bằng 0. Khi tính tỷ lệ trễ vẫn cần kiểm tra DepDel15 có dữ liệu. |
| weather_time_utc | IEM | Thời điểm quan trắc được ghép, theo UTC. Trống nếu không tìm được quan trắc phù hợp. |
| weather_age_min | Tạo | Số phút từ thời điểm quan trắc đến giờ khởi hành dự kiến. Điều kiện ghép cho phép từ 0 đến 60 phút. |

## Quan trắc và đặc trưng thời tiết

| Cột | Nguồn | Ý nghĩa và cách xử lý |
|---|---|---|
| p01i | IEM | Lượng giáng thủy 1 giờ, đơn vị inch. Vết giáng thủy “T” được phân biệt bằng cột trung gian p01i_trace trước khi tạo rain_class. |
| sknt | IEM | Tốc độ gió duy trì, đơn vị knot. |
| vsby | IEM | Tầm nhìn, đơn vị dặm. |
| rain_class | Tạo từ IEM | Khô khi p01i bằng 0, Có mưa đo được khi p01i lớn hơn 0, Vết khi p01i_trace là True. Thiếu nếu không xác định. |
| tmpf | IEM | Nhiệt độ không khí, đơn vị độ Fahrenheit. |
| relh | IEM | Độ ẩm tương đối, đơn vị phần trăm. |
| gust | IEM | Tốc độ gió giật, đơn vị knot. Giá trị thiếu không được mặc định là 0 hoặc chứng minh không có gió giật. |
| tran_may_ft | Tạo từ IEM | Độ cao nhỏ nhất của tầng BKN, OVC hoặc VV có độ cao hợp lệ, đơn vị feet. Giá trị 99999 là mã quy ước khi có thông tin mây nhưng không có tầng thuộc ba loại trên, không phải độ cao đo được. Thiếu nếu không đủ thông tin theo code. |
| ht_dong | Tạo từ METAR | 1 khi phần báo cáo trước RMK chứa TS, 0 khi không chứa, thiếu nếu METAR thiếu. |
| ht_tuyet | Tạo từ METAR | 1 khi phần báo cáo trước RMK chứa SN hoặc PL. Nhóm này bao gồm cả hạt băng PL. |
| ht_mua_dong_bang | Tạo từ METAR | 1 khi phần báo cáo trước RMK chứa FZRA hoặc FZDZ. |
| ht_mua | Tạo từ METAR | 1 khi phần báo cáo trước RMK chứa RA hoặc DZ. Một hiện tượng có thể đồng thời thuộc nhiều nhóm. |
| ht_suong_mu | Tạo từ METAR | 1 khi phần báo cáo trước RMK chứa mã FG hoặc VCFG theo quy tắc nhận diện của chương trình. |
| ht_mu_nhe | Tạo từ METAR | 1 khi phần báo cáo trước RMK chứa mã BR. |
| ht_khoi_mu | Tạo từ METAR | 1 khi phần báo cáo trước RMK chứa mã HZ hoặc FU. |
| visibility_band | Tạo từ vsby | Nhóm tầm nhìn theo dặm: dưới 3, từ 3 đến dưới 6, từ 6 trở lên. Thiếu nếu vsby thiếu hoặc nằm ngoài khoảng phân nhóm. |
| wind_band | Tạo từ sknt | Nhóm gió theo knot: dưới 10, từ 10 đến dưới 20, từ 20 trở lên. Thiếu nếu sknt thiếu hoặc nằm ngoài khoảng phân nhóm. |

Các cột `ht_*` được tạo theo cách nhận diện chuỗi đang dùng trong code và cần được xem là quy tắc phục vụ dự án. Giá trị 0 cho biết mã không được nhận diện trong phần METAR được xét, không chứng minh hiện tượng hoàn toàn không xảy ra.

## Ví dụ đọc từng cột

Các ví dụ dưới đây dùng để giải thích cách đọc, không nhất thiết mô tả cùng một chuyến bay. Giá trị trống biểu thị thiếu thông tin theo ngữ cảnh.

| Cột | Ví dụ và cách hiểu |
|---|---|
| `FlightDate` | 2023-01-08 là ngày bay theo lịch. |
| `Origin` | JFK là sân bay khởi hành. |
| `Dest` | LAX là mã sân bay điểm đến. |
| `Reporting_Airline` | AA là một mã hãng báo cáo. |
| `DOT_ID_Reporting_Airline` | 20363 là một mã định danh hãng. |
| `IATA_CODE_Reporting_Airline` | 9E là một mã hãng trong dữ liệu. |
| `Flight_Number_Reporting_Airline` | 4632 là số chuyến do hãng báo cáo. |
| `Tail_Number` | N136EV là số đăng ký của một máy bay. |
| `CRSDepTime` | 1359 là 13 giờ 59 phút theo giờ JFK. |
| `DepTime` | 1404 là 14 giờ 04 phút theo giờ JFK. |
| `DepDelay` | -5 là sớm 5 phút; 20 là trễ 20 phút. |
| `DepDelayMinutes` | 0 là đúng giờ hoặc sớm; 20 là trễ 20 phút. |
| `DepDel15` | 1 là trễ ít nhất 15 phút; 0 là không. |
| `Cancelled` | 1 là chuyến bị hủy; 0 là không bị hủy. |
| `Diverted` | 1 là chuyến chuyển hướng; 0 là không. |
| `ArrDelay` | -4 là đến sớm 4 phút; 20 là đến trễ 20 phút. |
| `ArrDelayMinutes` | 0 là đến đúng giờ hoặc sớm; 20 là đến trễ 20 phút. |
| `ArrDel15` | 1 là đến trễ ít nhất 15 phút; 0 là không. |
| `TaxiOut` | 24 nghĩa là lăn bánh 24 phút trước khi cất cánh. |
| `Distance` | 189 là cự ly 189 dặm. |
| `CancellationCode` | A là một mã lý do hủy; ô trống thường là chuyến không hủy. |
| `CarrierDelay` | 10 là 10 phút trễ đến được quy cho hãng theo BTS. |
| `WeatherDelay` | 15 là 15 phút trễ đến được quy cho thời tiết theo BTS. |
| `NASDelay` | 8 là 8 phút trễ đến được quy cho hệ thống hàng không. |
| `SecurityDelay` | 2 là 2 phút trễ đến được quy cho an ninh. |
| `LateAircraftDelay` | 12 là 12 phút trễ đến được quy cho máy bay đến muộn. |
| `scheduled_departure_utc` | 2023-01-09 03:00:00+00:00 là 03:00 UTC. |
| `local_hour` | 22 nghĩa là lịch khởi hành trong khoảng 22:00–22:59 theo giờ JFK. |
| `month` | 2023-01 là tháng 1 năm 2023. |
| `weekday` | 1 là thứ Hai; 7 là Chủ nhật. |
| `season` | DJF gồm tháng 12, 1 và 2. |
| `eligible_departure` | True là chuyến không bị hủy theo quy tắc hiện tại. |
| `weather_time_utc` | 2023-01-09 02:51:00+00:00 là giờ quan trắc UTC. |
| `weather_age_min` | 9 nghĩa là quan trắc trước giờ bay dự kiến 9 phút. |
| `p01i` | 0 là không ghi nhận lượng mưa đo được; 0.1 là 0,1 inch. |
| `sknt` | 12 nghĩa là tốc độ gió 12 knot. |
| `vsby` | 10 nghĩa là tầm nhìn được báo cáo là 10 dặm. |
| `rain_class` | Khô, Vết hoặc Có mưa đo được theo quy tắc chương trình. |
| `tmpf` | 38 là nhiệt độ 38°F. |
| `relh` | 75.64 là độ ẩm tương đối khoảng 75,64%. |
| `gust` | 20 là tốc độ gió giật được báo cáo 20 knot; ô trống là thiếu. |
| `tran_may_ft` | 5000 là trần mây 5.000 feet; 99999 là mã quy ước. |
| `ht_dong` | 1 là có mã TS được nhận diện; 0 là không nhận diện. |
| `ht_tuyet` | 1 là nhận diện SN hoặc PL; ô trống là thiếu METAR. |
| `ht_mua_dong_bang` | 1 là nhận diện FZRA hoặc FZDZ. |
| `ht_mua` | 1 là nhận diện RA hoặc DZ. |
| `ht_suong_mu` | 1 là nhận diện FG hoặc VCFG theo quy tắc đang dùng. |
| `ht_mu_nhe` | 1 là nhận diện BR. |
| `ht_khoi_mu` | 1 là nhận diện HZ hoặc FU. |
| `visibility_band` | Tầm nhìn 2 dặm thuộc nhóm < 3. |
| `wind_band` | Gió 12 knot thuộc nhóm 10 - < 20. |

## Quyết định chọn cột

CSV sau ghép ban đầu có 146 cột. Hàm chọn cột giữ 49 cột trong quá trình chuẩn bị, gồm thông tin chuyến bay, thời gian ghép, các biến thời tiết và các cột trung gian cần để tạo đặc trưng. Sau khi tạo đặc trưng, chương trình chọn 51 cột đầu ra theo `COT_CUOI`.

- Các cột `Div3*`, `Div4*`, `Div5*` và `Unnamed: 109` thiếu hoàn toàn trong file đã khảo sát, nên không được đưa vào đầu ra.
- `Year`, `Month`, `DayOfWeek`, `p01i_trace`, `wxcodes`, `metar`, `skyc1`–`skyc4` và `skyl1`–`skyl4` được dùng trong quá trình tạo đặc trưng, sau đó không nằm trong 51 cột cuối.
- Các cột hãng, điểm đến, thời gian và thời tiết được giữ để trả lời câu hỏi nghiên cứu. Các cột đến, lăn bánh và lý do hủy được giữ cho phân tích bổ sung.
- Không quyết định loại một cột chỉ vì tỷ lệ thiếu cao. Cần xét ý nghĩa nghiệp vụ và mục tiêu phân tích.

CSV 51 cột vẫn giữ các chuyến bị hủy và chưa ghép được thời tiết. Khi phân tích trễ khởi hành, tính trên những chuyến phù hợp và có chỉ tiêu trễ. Khi phân tích hủy chuyến, cần giữ mẫu chuyến bay theo lịch.

## Giới hạn

Dữ liệu IEM được ghép theo giờ dự kiến, không phải giờ khởi hành thực tế. Quan trắc chung có thể được dùng cho nhiều chuyến bay, vì vậy các kết quả so sánh là mối liên hệ và không tự chứng minh quan hệ nhân quả. Chương trình tạo file cuối hiện phụ thuộc các tệp trung gian JFK và IEM đã chuẩn bị.
