# Ghi nhận cập nhật dự án

## Gộp bảng phân tích phục vụ biểu đồ và báo cáo

Trên bộ dữ liệu JFK 2023–2025, số CSV giảm từ 85 xuống 30, gồm 29 bảng và mục lục. Sáu yếu tố thời tiết dùng chung bảng ngưỡng. Các chỉ số độ phủ IEM, lăn bánh, đối chiếu hãng và sự kiện ngày lần lượt nằm trong bảng tháng, hiện tượng, hãng và ngày. Các bảng ngày lễ, mật độ lịch bay, độ ẩm và cơ cấu nguyên nhân theo nhiều chiều đã ngừng xuất. Bảng tổ hợp bất lợi và bảng chuyến trước vẫn cung cấp số liệu cho báo cáo insight.

Xem [cách tra các bảng đã gộp](tu_dien_du_lieu.md#tra-các-bảng-đã-gộp) và [mục lục của lần chạy](../ket_qua/bang/MUC_LUC.csv).

## Mã chạy và nguồn dữ liệu

- Giữ nguyên hai file `src/flight_weather/nap.py`, `lam_sach.py` mới của nhóm. `chay.py` và notebook gọi trực tiếp các lớp trong hai file này.
- Giữ nguyên `phan_tich.py`, câu hỏi, ngưỡng phân nhóm và các bảng phân tích; không tạo thêm phân tích mới.
- Cấu hình hiện tại đặt `duong_dan.bts` là `data/raw/bts`, nơi chứa đủ 36 ZIP tháng gốc từ 01/2023 đến 12/2025. Bước `nap` lọc `Origin = JFK` khi đọc từng ZIP.
- Lần chạy trước dùng `JFK_Origin_All_36_Months.zip` do nhóm cung cấp vì lúc đó bộ ZIP tháng thiếu 10/2024. Các số đo ghi rõ nguồn ZIP tổng hợp bên dưới thuộc lần chạy đó.

## Notebook

- Giữ notebook bắt buộc `1.0-khao-sat-ban-dau.ipynb`, bổ sung phần hình và dùng chung lớp của chương trình.
- Cập nhật từ RAR cũ: `check_dtypes`, `check_duplicates`, `check_feature_selection`, `check_missing_vals`, `check_origin_jfk`, `check_thoi_tiet`, `check_validate_data`, `check_va_toi_uu_bo_nho`, `tao_du_lieu_jfk`, `check_phan_tich`.
- Thêm `check_bieu_do.ipynb`. Tổng cộng 12 notebook trong thư mục `notebooks/` hiện có, không thêm cấp thư mục mới.
- Thay các hàm cũ không còn tồn tại và đường dẫn Parquet cũ bằng API/cấu hình hiện tại. Giữ cách check bằng `print`, `display`, `assert` và giải thích từng bước gần cách viết ban đầu.
- Không dùng lại khoảng tin cậy `ci95` trong notebook cũ vì mục 2.2 của đề loại suy luận thống kê khỏi phạm vi.
- Ưu tiên đọc bảng trung gian để tránh đọc lại toàn bộ ZIP; nếu chưa có thì gọi bộ nạp mới. Sau khi thay dữ liệu hoặc YAML, phải chạy lại `tat-ca` trước.
- Các notebook chỉ khảo sát trong bộ nhớ. Hình thử tạo trong thư mục tạm và được xóa; lệnh `chay.py` vẫn là nơi xuất kết quả chính thức.

## Biểu đồ

- Mở rộng từ 15 lên tối đa 31 hình có dữ liệu: thêm so sánh theo năm, thứ, mùa, điều kiện bay, gió giật, nhiệt độ, trần mây; hai nhóm thời tiết theo giờ; điểm đến; hủy theo hãng; lăn bánh; ngày nhiều trễ; phân phối độ trễ; mức tập trung phút trễ; cơ cấu lý do hủy và cơ cấu phút trễ đến theo năm.
- Chỉ đọc lại các bảng đã có trong `PhanTichJFK.tao_bang()`. Không bổ sung thuật toán hay bảng phân tích.
- Thống nhất màu, tiêu đề, nhãn trục, đơn vị, nguồn BTS × IEM và ghi chú mẫu số. Biểu đồ ngang dành cho nhãn dài; cột chồng có tỷ trọng ghi trực tiếp trên phần đủ rộng.
- Đánh dấu gạch chéo nhóm có mẫu trễ nhỏ; ma trận giữ ô thiếu/ít mẫu trắng. Không thay số thiếu bằng tỷ lệ 0. Trục tỷ lệ bắt đầu từ 0.
- Giữ PNG 180 dpi theo YAML, không mở cửa sổ trong mã chạy chính. Bỏ qua hình không có dữ liệu phù hợp.
- Phân biệt rõ phút trễ khi đến được BTS phân bổ và độ trễ khởi hành; không quy kết quan hệ nhân quả.

## Tài liệu và phụ thuộc

- README vẫn có đúng tám tiêu đề cấp hai theo đề. Cập nhật nguồn ZIP, cách dùng notebook và các hình mới.
- Dọn `requirements.txt`: bỏ dòng lặp, bỏ thư viện không dùng trong mã/notebook hiện tại; ghim 49 gói trực tiếp và phụ thuộc kéo theo, chọn từ `pip freeze` của môi trường đã kiểm thử. Thêm `nbformat`, `nbclient`, `ipykernel` để kiểm tra và chạy notebook.
- Bổ sung kiểm thử xác nhận những hình mới quan trọng thực sự được sinh ra; giữ kiểm tra dữ liệu đầu vào không bị sửa, PNG hợp lệ và DPI.

## Phần nhóm còn cần hoàn thiện trước khi nộp

- Chưa có `tai_lieu/BAO_CAO.pdf` và `tai_lieu/SLIDE.pdf`. Theo đề, báo cáo cần 8–12 trang nội dung; slide 10–12 trang. Có thể chọn 3–5 hình từ bộ kết quả đã xuất để trình bày, không cần dùng tất cả hình.
- `PHAN_CONG.md` còn trống mô-đun/lớp phụ trách và số commit. Không tự gán đóng góp hoặc tạo lịch sử Git. Nhóm cần điền đúng việc thực tế; lịch sử hiện tại chỉ có hai commit nên chưa chứng minh được yêu cầu tối thiểu của từng thành viên.
- README chưa có bằng chứng giấy phép và ngày tải gốc cho từng nguồn. Nhóm cần đối chiếu thông tin thật; không tự bịa ngày tải hoặc điều kiện sử dụng.
- Không đổi tên thư mục dự án, không tạo commit, không sửa dữ liệu thô gốc, không dựng kết quả phân tích ngoài phạm vi hiện có.

## Kết quả kiểm tra

- `python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml`: mã thoát 0, 126,76 giây với ZIP tổng hợp tại máy này (dưới giới hạn 5 phút của đề).
- Đầu ra: 361.156 dòng sạch, đủ 36 tháng từ 2023–2025, 84 CSV và 31 PNG. Các đường dẫn trong JSON đều tồn tại.
- Số liệu chính khớp README: tỷ lệ trễ 21,494%, tỷ lệ hủy 2,067%; chênh lệch nhóm bất lợi và tham chiếu 8,196 điểm phần trăm.
- `pytest -q`: 32/32 ca qua, gồm xác nhận các hình mới và dữ liệu đầu vào không đổi.
- Đã xem ảnh tổng quan 31 hình và mở riêng hình so sánh thời tiết, ma trận tháng-giờ, điểm đến, cơ cấu lý do hủy để kiểm tra nhãn và bố cục.
- SHA-256 của ZIP tổng hợp đưa vào dự án giống bản người dùng cung cấp. Hai tệp `nap.py`, `lam_sach.py` và tệp `phan_tich.py` không bị sửa.
- Đã thực thi đủ 12/12 notebook từ đầu tới cuối bằng kernel mới; toàn bộ cell code có execution count và không có output lỗi. Ảnh nhúng đã đồng bộ với PNG có bảng màu cuối cùng.

## Cập nhật tiếp: gộp hình insight và tăng màu sắc

- Thay chế độ mặc định từ 31 hình lẻ thành 8 hình tổng hợp: thời tiết bất lợi; hiện tượng thời tiết; các ngưỡng thời tiết; diễn biến thời gian; giờ khởi hành; hãng và tuyến; nguyên nhân BTS; mức độ trễ và ngày tập trung trễ.
- Mỗi hình có 3–6 ô biểu đồ và một tiêu đề chung, phần giải thích cùng chú thích nguồn/mẫu số. Các ô khác đơn vị có trục riêng, không dùng hai trục tung trên cùng một ô.
- Hình tổng hợp được vẽ trực tiếp bằng Matplotlib từ các bảng sẵn có, không cắt dán ảnh và không tạo thêm phân tích. Thêm ô số phút trễ của hai nhóm từ bảng `03_thoi_tiet/bat_loi` đã có.
- Dùng bảng màu xanh dương, hồng, tím, cam, xanh ngọc và cyan. Cùng hiện tượng, hãng hoặc nhóm thời tiết giữ cùng màu giữa các ô; ma trận dùng thang màu plasma.
- Thêm `bieu_do.kieu_xuat`: `ghep`, `don`, `tat-ca`; thêm `bieu_do.mau` để đổi màu trong YAML. Giữ chữ ký sáu hàm công khai và cấu trúc thư mục.
- Cập nhật hai notebook có hình, README và kiểm thử xuất hình. Bộ kiểm thử qua đủ 32 ca sau thay đổi chế độ gộp.
- Đã kiểm tra trực quan đủ 8 hình gộp; dọn đúng 31 PNG lẻ do lần chạy trước sinh ra để thư mục kết quả khớp chế độ mặc định. Hình lẻ có thể tái tạo bằng `kieu_xuat: don`.
- Đã chạy lại hai notebook có hình bằng kernel mới: notebook khảo sát và `check_bieu_do.ipynb` đều hoàn tất không có output lỗi.

## Cập nhật theo góp ý cụ thể cho hình 1, 2 và 4

- **Hình 1:** thiết kế riêng, gọn hơn, có 6 thẻ số liệu (quy mô, trễ, hủy, mức trễ, đủ số đo, bất lợi) và 6 ô về trạng thái lịch bay, độ phủ/phân nhóm thời tiết, tỷ lệ trễ, tỷ lệ hủy, trung bình/P90 và số yếu tố bất lợi. Ghi số chuyến, tỷ trọng và cỡ mẫu ngay trên hình; phân biệt các mẫu số.
- **Hình 2:** thay ô thời gian lăn bánh ở góc phải dưới bằng ma trận hiện tượng chính × 12 tháng. Ô ghi % chuyến gặp hiện tượng chính trên **toàn bộ lịch bay của tháng**, gộp các năm. Không suy diễn thành số ngày thời tiết hoặc tần suất quan trắc độc lập. Chỉ hiển thị các hiện tượng trong nhóm phân loại IEM của YAML; nhóm không ghi nhận hiện tượng vẫn có trong ba ô còn lại.
- Theo yêu cầu mới này, bổ sung bảng `03_thoi_tiet/hien_tuong_theo_thang.csv`, gồm cả nhóm chưa ghép IEM để không mất mẫu số. Tổng số bảng hiện tại là 85; các chỉ số trả lời câu hỏi chính không đổi.
- **Hình 4:** thay ô so sánh năm ở góc phải trên bằng tỷ lệ trễ từng giờ địa phương, đủ 24 nhãn 00h–23h. Một giờ có nghĩa khoảng nửa kín, ví dụ 05h là [05:00, 06:00). Nền xám là không có chuyến đủ dữ liệu trễ, không điền thành 0%.
- Giữ 8 hình tổng hợp, bảng màu, cấu trúc thư mục, dữ liệu nguồn và hai mô-đun nạp/làm sạch.
- Cập nhật hai notebook có hình và từ điển dữ liệu. Kiểm thử đạt 34/34 ca, gồm bảo toàn mẫu số bảng tháng và không tự tạo tháng không có dữ liệu.
- Đã xem trực tiếp ba hình sửa và chạy lại thành công notebook khảo sát, biểu đồ và phân tích; số liệu hình/CSV/JSON đã đối chiếu khớp.

## Bổ sung hai hình insight sâu hơn (9 và 10)

- `insight_09_doi_chieu_cung_lich.png`: chênh lệch thô/cùng năm-tháng và giờ cho các điều kiện; hãng so với nền hãng khác cùng lịch; tỷ lệ trễ hai nhóm thời tiết trong từng hãng; chênh lệch hai nhóm theo giờ. Có cỡ mẫu, dấu mẫu nhỏ và đơn vị điểm phần trăm. Hai ô phía dưới chưa đối chiếu cùng năm-tháng; không coi toàn bộ hình là tác động đã kiểm soát mọi yếu tố.
- Kết quả gợi ý: bất lợi − tham chiếu là +8,196 điểm phần trăm ở so sánh thô và +8,461 khi đối chiếu cùng năm-tháng/giờ. Kết quả vẫn là mối liên hệ mô tả, chưa xác định nhân quả.
- `insight_10_quanh_dot_bat_loi.png`: tỷ lệ bất lợi và trễ quanh mốc giờ; hủy và số mốc quan sát được; tỷ lệ trễ quanh từng ngày mốc; ma trận tỷ lệ bất lợi tương ứng. Nhãn số mốc nhắc rằng tập quan sát thay đổi theo độ lệch; các ngày mốc được chọn có mức bất lợi cao, không đại diện mọi ngày.
- Ở dữ liệu hiện có, tỷ lệ trễ 24,759% tại mốc và 31,015% ở +4 giờ, trong khi tỷ lệ chuyến gặp bất lợi lần lượt là 89,752% và 39,595%. Không dùng biến động này để khẳng định thời tiết gây trễ kéo dài, vì lịch bay và thành phần mẫu cũng thay đổi.
- Chỉ vẽ lại các bảng đã có trong `phan_tich.py`, không thêm bảng/thuật toán phân tích. Tổng số bảng vẫn 85; dữ liệu thật hiện xuất 10 hình gộp. Khi không có dữ liệu phù hợp, bỏ qua hình tương ứng.
- Cập nhật YAML, README và hai notebook có hình để hiển thị hình 9–10 và giải thích cách đọc.
- Kiểm chứng: 35/35 kiểm thử qua. Có thêm mẫu tổng hợp hai hãng, hai nhóm thời tiết cùng lịch và một ngày mốc đủ mẫu để xác nhận cả hình 9–10 được sinh ra. Các chỉ số chính giữ nguyên: trễ 21,494%, hủy 2,067%.
- Đã kiểm tra trực quan hai hình và chạy lại thành công notebook khảo sát cùng notebook biểu đồ; ảnh 9–10 đã được nhúng và có phần giải thích cách đọc.


## Hợp nhất notebook theo hai vai trò EDA

- Hợp nhất 12 notebook trước đây thành đúng 2 file trong `notebooks/`, thay thế các file kiểm tra riêng lẻ.
- `1.0-khao-sat-ban-dau.ipynb`: EDA trước tiền xử lý — phạm vi nguồn, dtype, missing, trùng, giá trị bất hợp lý, đối chiếu giờ METAR, phân bố và bộ nhớ. Không gọi quy trình làm sạch trong notebook này.
- `2.0-eda-sau-lam-sach.ipynb`: tạo bảng sạch bằng mã nguồn hiện có, kiểm tra sau xử lý và phép ghép, phân tích trễ/hủy, đối chiếu cùng lịch và xem toàn bộ biểu đồ.
- Mỗi file chạy độc lập từ thư mục gốc hoặc `notebooks/`; ưu tiên bảng trung gian chưa làm sạch. Đặt `SU_DUNG_BANG_TAM = False` để đọc lại nguồn khi dữ liệu hoặc cấu hình nạp thay đổi.
- Giữ các kiểm tra hữu ích và bảng chỉ dẫn nội dung kế thừa; bỏ phần khởi tạo/nạp/làm sạch lặp lại giữa các notebook kiểm tra cũ. Cập nhật liên kết README.
- Đã chạy cả hai file từ đầu bằng hai kernel mới, làm việc tại `notebooks/`: 8 và 18 ô code đều hoàn tất, không có output lỗi. File trước xử lý có 1 hình khảo sát; file sau làm sạch có đủ 10 hình tổng hợp theo cấu hình hiện tại. Hình được nhúng trong notebook, PNG thử chỉ lưu tạm.
