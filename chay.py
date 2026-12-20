"""Chạy ba chương trên các tệp đã làm sạch trong data/processed."""

import sys

from src.flight_weather import phan_tich


def main():
    for name in ("bts_sach.csv", "iem_sach.csv", "chuyen_bay_thoi_tiet.csv"):
        path = phan_tich.DATA / name
        if not path.is_file():
            raise FileNotFoundError(f"Thiếu dữ liệu đầu vào {path}")

    print("Chương 1 • Thực trạng trễ khởi hành", flush=True)
    phan_tich.chuong1()
    print("Chương 2 • Nguyên nhân trễ khi đến", flush=True)
    phan_tich.chuong2()
    print("Chương 3 • Thời tiết và trễ chuyến", flush=True)
    if phan_tich.chuong3([]):
        return 2
    print("Đã xuất bảng vào ket_qua/bang và biểu đồ vào ket_qua/hinh.")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    raise SystemExit(main())
