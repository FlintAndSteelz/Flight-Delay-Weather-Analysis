"""Tải tuần tự dữ liệu BTS theo tháng từ năm 2022 đến 2025.

Tệp ZIP gốc được lưu tại data/raw/bts/ và giữ nguyên CSV bên trong.
Chạy từ thư mục gốc của repository:
    python scripts/tai_bts_2022_2025.py --thu
    python scripts/tai_bts_2022_2025.py --nam 2024
    python scripts/tai_bts_2022_2025.py

Chỉ sử dụng thư viện chuẩn Python 3.13.
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zipfile import BadZipFile, ZipFile


DUONG_DAN_GOC = Path(__file__).resolve().parents[1]
THU_MUC_LUU = DUONG_DAN_GOC / "data" / "raw" / "bts"
DIA_CHI_NGUON = "https://transtats.bts.gov/PREZIP/"
KICH_THUOC_KHOI = 1024 * 1024
SO_LAN_THU = 3


def zip_hop_le(duong_dan: Path, *, kiem_tra_crc: bool = False) -> bool:
    """Kiểm tra ZIP chứa CSV; có thể kiểm tra CRC toàn bộ nội dung."""
    if not duong_dan.is_file() or duong_dan.stat().st_size == 0:
        return False
    try:
        with ZipFile(duong_dan) as tep_zip:
            if not any(ten.lower().endswith(".csv") for ten in tep_zip.namelist()):
                return False
            if kiem_tra_crc and tep_zip.testzip() is not None:
                return False
        return True
    except (BadZipFile, OSError, ValueError, RuntimeError, EOFError):
        return False


def tai_mot_thang(nam: int, thang: int) -> bool:
    """Tải một ZIP; bỏ qua khi tệp có sẵn được kiểm tra hợp lệ."""
    ten_tep = (
        "On_Time_Reporting_Carrier_On_Time_Performance_1987_present_"
        f"{nam}_{thang}.zip"
    )
    duong_dan_dich = THU_MUC_LUU / ten_tep
    tep_tam = THU_MUC_LUU / f"{ten_tep}.part"
    nhan = f"{nam}-{thang:02d}"

    if zip_hop_le(duong_dan_dich):
        print(f"[BỎ QUA] {nhan}: ZIP đã tồn tại và có chứa CSV.")
        return True

    for lan in range(1, SO_LAN_THU + 1):
        try:
            tep_tam.unlink(missing_ok=True)
            yeu_cau = Request(
                DIA_CHI_NGUON + ten_tep,
                headers={"User-Agent": "Mozilla/5.0 (du an nghien cuu BTS)"},
            )
            print(f"[ĐANG TẢI] {nhan}: lần {lan}/{SO_LAN_THU}")
            with urlopen(yeu_cau, timeout=120) as phan_hoi:
                with tep_tam.open("wb") as tep_dau_ra:
                    while True:
                        khoi = phan_hoi.read(KICH_THUOC_KHOI)
                        if not khoi:
                            break
                        tep_dau_ra.write(khoi)

            if not zip_hop_le(tep_tam, kiem_tra_crc=True):
                raise ValueError("ZIP vừa tải không hợp lệ hoặc không chứa CSV đọc được.")

            tep_tam.replace(duong_dan_dich)
            print(f"[THÀNH CÔNG] {nhan}: {duong_dan_dich.stat().st_size / 1_000_000:.1f} MB")
            return True

        except (HTTPError, URLError, OSError, ValueError, EOFError, BadZipFile) as loi:
            tep_tam.unlink(missing_ok=True)
            print(f"[LỖI] {nhan}: lần {lan}/{SO_LAN_THU}: {loi}")
            if lan < SO_LAN_THU:
                time.sleep(3 * lan)

    return False


def main() -> int:
    phan_tich = argparse.ArgumentParser(
        description="Tải tuần tự ZIP dữ liệu chuyến bay BTS 2022–2025."
    )
    phan_tich.add_argument(
        "--thu", "--pilot", dest="thu", action="store_true",
        help="Chỉ kiểm tra/tải tháng 01/2025.",
    )
    phan_tich.add_argument(
        "--nam", "--year", dest="nam", type=int,
        choices=range(2022, 2026), metavar="YYYY",
        help="Chỉ tải một năm từ 2022 đến 2025.",
    )
    tham_so = phan_tich.parse_args()
    if tham_so.thu and tham_so.nam is not None:
        phan_tich.error("Chỉ chọn --thu hoặc --nam, không dùng đồng thời.")

    THU_MUC_LUU.mkdir(parents=True, exist_ok=True)
    if tham_so.thu:
        cac_thang = [(2025, 1)]
    elif tham_so.nam is not None:
        cac_thang = [(tham_so.nam, thang) for thang in range(1, 13)]
    else:
        cac_thang = [
            (nam, thang) for nam in range(2022, 2026) for thang in range(1, 13)
        ]

    print(f"Thư mục lưu: {THU_MUC_LUU}")
    cac_thang_loi = []
    for nam, thang in cac_thang:
        if not tai_mot_thang(nam, thang):
            cac_thang_loi.append((nam, thang))

    print(f"\nHoàn tất: {len(cac_thang) - len(cac_thang_loi)}/{len(cac_thang)} tháng.")
    if cac_thang_loi:
        chuoi = ", ".join(f"{nam}-{thang:02d}" for nam, thang in cac_thang_loi)
        print(f"Các tháng tải lỗi: {chuoi}")
        print("Có thể chạy lại; các ZIP hợp lệ đã tải sẽ được bỏ qua.")
        return 1

    print("Đã có đầy đủ các ZIP yêu cầu; dữ liệu CSV vẫn nằm bên trong ZIP.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
