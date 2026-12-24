# Từ điển dữ liệu JFK

## Đơn vị và khóa ghép

Mỗi dòng của `data/processed/chuyen_bay_thoi_tiet.csv` là một chuyến trong lịch BTS đã lọc theo `pham_vi`. Tệp dùng UTF-8 có BOM. Ô trống biểu thị thiếu dữ liệu hoặc trường không áp dụng.

`Origin` phải trùng `station`. Với từng chuyến, `merge_asof` tìm `weather_time_utc` lớn nhất không vượt `scheduled_departure_utc`, cách tối đa 60 phút. Nhiều chuyến có thể dùng cùng một bản tin. Một chuyến chỉ nhận tối đa một bản tin. Cần giữ các chuyến không khớp để thống kê toàn bộ lịch. Ở cuối kỳ, tệp IEM dừng vào 23 giờ 51 UTC ngày 31/12/2025 trong khi một số chuyến tối tại New York có giờ UTC thuộc ngày hôm sau.

## Các cột của bảng ghép

| Cột | Nguồn | Ý nghĩa, đơn vị và miền |
|---|---|---|
| FlightDate | BTS | Ngày bay theo lịch địa phương, YYYY-MM-DD. |
| Origin | BTS | Mã sân bay đi, JFK trong cấu hình mặc định. |
| Dest | BTS | Mã sân bay đến, chuỗi viết hoa. |
| Reporting_Airline | BTS | Mã hãng báo cáo, có thể gồm chữ và số. |
| Flight_Number_Reporting_Airline | BTS | Số hiệu chuyến của hãng, dùng để nhận diện. |
| Tail_Number | BTS | Mã đăng ký máy bay, có thể thiếu. |
| CRSDepTime | BTS | Giờ khởi hành dự kiến địa phương, HHMM, phút 00–59. 2400 là đầu ngày kế tiếp. |
| scheduled_departure_utc | Tạo | Ngày giờ lịch bay quy về UTC sau khi áp dụng quy tắc giờ mùa hè. |
| local_hour | Tạo | Giờ dự kiến địa phương, số nguyên 0–23. |
| DepDelay | BTS | Giờ khởi hành thực tế trừ giờ dự kiến, phút có dấu. |
| DepDelayMinutes | Tạo | Phần dương của DepDelay, bằng 0 khi đi sớm hoặc đúng giờ. Để trống khi hủy hoặc thiếu số liệu. |
| Cancelled | BTS | 1 nếu hủy, 0 nếu không hủy. |
| CancellationCode | BTS | A do hãng, B thời tiết, C hệ thống hàng không, D an ninh. Trống khi không áp dụng hoặc không rõ. |
| Diverted | BTS | 1 nếu chuyển hướng, 0 nếu không. Chuyến đã khởi hành vẫn có thể dùng để phân tích trễ đi. |
| ArrDelay | BTS | Giờ đến thực tế trừ giờ dự kiến, phút có dấu. |
| TaxiOut | BTS | Phút từ khi rời cửa đến lúc cất cánh, không âm. |
| Distance | BTS | Cự ly giữa hai sân bay, dặm, không âm. |
| CarrierDelay | BTS | Phút trễ đến do hãng, không âm. |
| WeatherDelay | BTS | Phút trễ đến được BTS quy cho thời tiết, không âm. |
| NASDelay | BTS | Phút trễ đến do hệ thống hàng không quốc gia, không âm. |
| SecurityDelay | BTS | Phút trễ đến do an ninh, không âm. |
| LateAircraftDelay | BTS | Phút trễ đến do máy bay từ chặng trước đến muộn, không âm. |
| station | IEM | Mã trạm đã chuẩn hóa, trống nếu ghép thất bại. |
| weather_time_utc | IEM | Thời điểm quan trắc từ valid, UTC. |
| weather_age_min | Tạo | Chênh lệch lịch bay và quan trắc, từ 0 đến 60 phút theo mặc định. |
| tmpf | IEM | Nhiệt độ không khí, °F, có thể âm. (Temperature in Farenheit) |
| relh | IEM | Độ ẩm tương đối, 0–100%. (Relative Humidity)|
| sknt | IEM | Tốc độ gió, knot, không âm. ( Speed in Knots, knot ≈ 0,514 m/s ≈ 1,852 km/h ≈ 1,15 mph) |
| gust | IEM | Tốc độ gió giật, knot, không âm. Trống nếu không có số đo. |
| vsby | IEM | Tầm nhìn ngang, dặm, không âm. |
| p01i | IEM | Lượng giáng thủy trong một giờ, inch, không âm. Trống nếu vết hoặc thiếu.(1-hour precipitation in inches) |
| mua_vet | Tạo | True khi IEM ghi T, False ở các bản tin khác. Kiểm tra cả p01i để nhận biết thiếu. |
| tran_may_ft | Tạo | Độ cao thấp nhất của tầng BKN, OVC hoặc VV, feet trên sân bay, không âm. |
| khong_tran | Tạo | True khi có thông tin mây nhưng không ghi nhận tầng tạo trần. Trần thiếu số đo vẫn là chưa rõ. |
| hien_tuong | Tạo | Nhóm ưu tiên lần lượt là dông, tuyết hoặc băng, mưa, sương hoặc mù. Các trường hợp khác được tách riêng. |

## Trường IEM trung gian

- `valid` là thời gian UTC dạng tháng/ngày/năm hoặc ISO. `skyc1` đến `skyc4` mô tả loại mây. `skyl1` đến `skyl4` là độ cao tương ứng tính bằng feet.
- `wxcodes` là chuỗi mã hiện tượng. Nếu thiếu hoặc lỗi, lấy mã từ phần chính của `metar` trước RMK. Bản tin không ghi hiện tượng vẫn có thể có gió lớn hoặc mây thấp. Một số đo giáng thủy tích lũy trong giờ qua không nhất thiết trùng với hiện tượng thời điểm quan trắc.
- `gia_tri_thieu` đếm các ký hiệu thiếu đã chuyển đổi trong những cột nạp để làm sạch và ô trống sẵn có của khóa bắt buộc. Các cột lý do không áp dụng không được điền 0. `kieu_sai` đếm mã hỏng, giá trị sai kiểu hoặc sai miền bị vô hiệu hóa. `danh_muc_chuan_hoa` đếm ô mã thay đổi. `ban_ghi_trung` đếm dòng trùng đã loại. Xem số liệu từng nguồn trong `data/interim/kiem_ke.json`.
- Trong `tom_tat.json`, hai số dòng thô và sạch cùng dùng đơn vị chuyến bay BTS. Bốn bộ đếm làm sạch cộng cả hai nguồn.

## Đọc bảng kết quả

Mở `ket_qua/bang/MUC_LUC.csv` để tra đường dẫn tương đối, nội dung và số dòng. Chỉ tạo bảng có quan sát phù hợp. CSV làm tròn đến ba chữ số thập phân, tính toán dùng giá trị gốc.

| Cột kết quả | Cách tính |
|---|---|
| so_chuyen_lich, so_huy, so_chuyen | Tổng chuyến trong nhóm, số hủy và số không hủy. |
| co_du_lieu_tre | Số không hủy có DepDelayMinutes hợp lệ. |
| so_chuyen_cham, so_tre_dai | Số chuyến trễ ít nhất 15 và 60 phút theo YAML mặc định. |
| ty_le_cham_pct, ty_le_tre_dai_pct | Số trễ tương ứng chia co_du_lieu_tre, nhân 100. Để trống nếu mẫu số bằng 0. |
| ty_le_huy_pct | 100 × so_huy / so_chuyen_lich. |
| phut_cham_tb, trung_vi_phut, p90_phut | Trung bình, trung vị và phân vị 90 của số phút trễ, gồm giá trị 0. |
| phut_tb_khi_tre, tong_phut_tre | Trung bình trong nhóm trễ từ ngưỡng đã chọn và tổng phút trễ của tất cả chuyến có số liệu. |
| mau_tre_nho | True khi có dưới 100 chuyến đủ dữ liệu trễ. Hạn chế xếp hạng các nhóm này. |
| Year, Month, nam_thang, thu | Năm, tháng 1–12, kỳ YYYY-MM và ngày trong tuần 1–7 từ thứ Hai. |
| mua_nam, khung_gio | Mùa theo tháng và khoảng giờ địa phương. Đông gồm tháng 12, 1 và 2 trong năm lịch. |
| muc_* | Khoảng gồm cận trái, loại cận phải. Đơn vị theo cột gốc. |
| giang_thuy | Khô, vết, có lượng đo được hoặc thiếu số đo trong bản tin. |
| bat_loi, so_yeu_to, to_hop | Nhóm, số và tổ hợp điều kiện đạt ngưỡng. Ba tiêu chí là p01i ≥ 0,1 inch, sknt ≥ 20 knot và vsby < 3 dặm. Vết giáng thủy nằm dưới ngưỡng. Chỉ so sánh khi đủ thông tin của cả ba. |
| dieu_kien_bay | Nhóm mô tả theo trần mây và tầm nhìn. Xét từ LIFR (dưới 500 ft hoặc 1 dặm), IFR (dưới 1.000 ft hoặc 3 dặm), MVFR (tối đa 3.000 ft hoặc 5 dặm), còn lại VFR. Cần biết cả hai điều kiện. |
| chenh_diem_pct | Tỷ lệ nhóm xét trừ tỷ lệ nhóm nền, đơn vị điểm phần trăm. Tỷ số dùng phép chia, đơn vị lần. |

## Cách diễn giải các bảng chuyên đề

1. **So sánh cùng lịch.** Với từng chuyến thuộc nhóm xét, lấy tỷ lệ trễ của nhóm nền cùng năm-tháng và giờ địa phương. Chỉ giữ các ô có cả hai nhóm. Trung bình các tỷ lệ nền theo lịch của nhóm xét rồi lấy chênh lệch. Khi so hãng, loại chính hãng đang xét khỏi nhóm nền.
2. **Cơ cấu nguyên nhân.** Lý do hủy tính trong số chuyến hủy. Phân bổ phút trễ đến chỉ dùng dòng không hủy, đủ năm cột nguyên nhân và có tổng dương. Nhiều nguyên nhân có thể cùng xuất hiện trên một chuyến. Không cộng số chuyến của các nguyên nhân để suy ra tổng số chuyến trễ.
3. **Vận hành.** Bảng hiện tượng tính thời gian lăn bánh trên các chuyến không hủy có TaxiOut. Chuỗi máy bay chỉ quan sát những lần cùng máy bay rời JFK trong ngày theo thứ tự lịch. Các chặng ngoài JFK không có trong dữ liệu.
4. **Ngày và sự kiện.** Cực trị thời tiết chỉ tính từ quan trắc ghép được với chuyến. Tỷ lệ bất lợi tính trên số chuyến có đủ ba chỉ báo. Chọn các ngày đủ mẫu có tỷ lệ này cao, cửa sổ ±2 ngày không chồng nhau. Mốc giờ cần ít nhất 10 chuyến đủ số đo và ít nhất 50% gặp bất lợi. Số mốc quan sát có thể thay đổi theo độ lệch giờ.
5. **Giới hạn.** Bảng mô tả không xác định tác động nhân quả. Một bản tin có thể đại diện nhiều chuyến nên tỷ lệ theo chuyến khác tỷ lệ theo số bản tin.

### Tra các bảng đã gộp

| Bảng CSV | Cách đọc |
|---|---|
| `02_thoi_gian/nam_thang` | Mỗi dòng là một năm-tháng. Xem độ phủ IEM qua `da_ghep`, `chua_ghep`, `du_ba_so_do` bên cạnh số chuyến và tỷ lệ trễ, hủy. |
| `03_thoi_tiet/nguong_thoi_tiet` | Lọc `yeu_to` rồi đọc `muc` theo `don_vi`. Một chuyến có thể góp vào nhiều yếu tố. Chỉ cộng số chuyến trong cùng một yếu tố. |
| `03_thoi_tiet/hien_tuong` | Mỗi dòng là một hiện tượng. `so_chuyen_co_taxi` là mẫu số của `phut_lan_banh_tb`. |
| `05_hang_bay/tong_hop` | `ty_le_cham_pct` dùng toàn bộ chuyến có độ trễ của hãng. `tre_cung_lich_pct` và `nen_hang_khac_pct` dùng mẫu đối chiếu `n_cung_lich`. Hiệu của hai tỷ lệ này là `chenh_cung_lich_diem_pct`. |
| `10_ngay/tung_ngay` | Mỗi ngày có một dòng. Lọc `hang_ty_le_tre` có giá trị rồi sắp tăng dần để xem các ngày trễ cao đủ mẫu. Lọc `ngay_moc` có giá trị để xem cửa sổ sự kiện theo `lech_ngay`. |

## Bảng hiện tượng chính theo tháng và biểu đồ theo giờ

`03_thoi_tiet/hien_tuong_theo_thang.csv`: một dòng cho mỗi cặp `Month`, `hien_tuong` có dữ liệu. `so_chuyen_lich` là số chuyến gặp hiện tượng chính được gán từ IEM/METAR; `tong_chuyen_thang` là toàn bộ lịch bay trong tháng (gộp các năm), bao gồm chuyến không ghép được thời tiết; `ty_trong_chuyen_pct = 100 * so_chuyen_lich / tong_chuyen_thang`. `Chưa ghép IEM` là chưa có bản tin khớp, không phải thời tiết tốt. Các nhóm chính loại trừ nhau theo thứ tự ưu tiên trong YAML. Bảng mô tả thời tiết mà chuyến bay gặp, không đếm số ngày hay quan trắc thời tiết độc lập.

Trong ma trận ở hình 2, không hiển thị hàng không ghi nhận hiện tượng/thiếu thông tin để dễ so các hiện tượng cụ thể; mẫu số vẫn là toàn bộ lịch bay trong tháng. Nếu tháng có lịch bay mà một hiện tượng không xuất hiện thì hiển thị 0; nếu tháng không có lịch bay thì để trống.

Ở hình 4, `local_hour = h` thể hiện giờ dự kiến địa phương trong khoảng `[h:00, (h+1):00)`, riêng 23h kết thúc ở 00:00 hôm sau. Mẫu số tỷ lệ trễ vẫn là các chuyến không hủy có độ trễ. Nền xám nghĩa là không có mẫu số hợp lệ; không đồng nghĩa 0% trễ.
