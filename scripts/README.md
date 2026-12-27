# Các script hỗ trợ dữ liệu

Thư mục này chứa các chương trình hỗ trợ tải và khảo sát dữ liệu BTS. **Đây không phải chương trình dùng để  điều phối chính của đồ án mà chỉ kiểm tra tính hợp lệ ban đầu của 48 file zip ban đầu**; pipeline chính sẽ được gọi thông qua `chay.py` sau khi triển khai.

| Tệp | Chức năng |
|---|---|
| `kiem_tra_du_lieu.py` | Kiểm tra số lượng tệp ZIP, sự hiện diện của CSV, xem mẫu chuyến bay khởi hành tại JFK và báo cáo thiếu/trùng/kiểu dữ liệu. |
| `tai_bts_2022_2025.py` | Tải lần lượt các ZIP BTS theo tháng trong giai đoạn 2022–2025. |
| `tai_bts_6_luong.py` | Vẫn là tải các file ZIP BTS nhưng tải 1 lúc 6 file. |

Chạy từ **thư mục gốc** của repository:

```powershell
python scripts/kiem_tra_du_lieu.py
python scripts/kiem_tra_du_lieu.py --kiem-tra-crc --so-dong-mau 1000

python scripts/tai_bts_2022_2025.py --thu
python scripts/tai_bts_2022_2025.py --nam 2024

python scripts/tai_bts_6_luong.py --thu
python scripts/tai_bts_6_luong.py --nam 2025 --so-luong 6
```

**Lưu ý:** `--thu` chỉ kiểm tra tháng 01/2025; việc chạy không mặc nhiên tải lại tệp ZIP hợp lệ. `--kiem-tra-crc` có thể mất thêm thời gian vì kiểm tra toàn bộ nội dung ZIP. Hai script tải không được chạy đồng thời nhằm tránh xung đột file `.part`.

Dữ liệu gốc được lưu trong `data/raw/bts/`, không đưa lên GitHub. Tên cột của BTS và tên tệp tải xuống được giữ đúng theo nguồn dữ liệu chính thức.
