"""Khảo sát dữ liệu chuyến bay BTS trong các tệp ZIP theo tháng.

Script hỗ trợ kiểm tra dữ liệu, không phải pipeline chính của đồ án.
Chỉ lấy tối đa một số dòng khởi hành tại JFK để khảo sát ban đầu.
Các thống kê từ mẫu không đại diện chắc chắn cho toàn bộ bộ dữ liệu.

Chạy từ thư mục gốc của repository:
    python scripts/01_kiem_tra_du_lieu.py
    python scripts/01_kiem_tra_du_lieu.py --kiem-tra-crc --so-dong-mau 1000
"""

from __future__ import annotations

import argparse
import re
import time
from pathlib import Path
from zipfile import BadZipFile, ZipFile

import pandas as pd
import yaml


THU_MUC_GOC = Path(__file__).resolve().parents[1]
DUONG_DAN_CAU_HINH = THU_MUC_GOC / "cau_hinh.yaml"

# Các cột sử dụng để nhận diện một chuyến bay khi khảo sát bản ghi trùng.
COT_NHAN_DIEN_CHUYEN_BAY = [
    "FlightDate",
    "Reporting_Airline",
    "Flight_Number_Reporting_Airline",
    "Origin",
    "Dest",
    "CRSDepTime",
]

COT_SO_CAN_KHAO_SAT = ["DepDelay", "ArrDelay", "WeatherDelay", "CRSDepTime"]


def doc_cau_hinh() -> dict:
    """Đọc cấu hình và kiểm tra các mục bắt buộc cho khảo sát BTS."""
    if not DUONG_DAN_CAU_HINH.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp cấu hình: {DUONG_DAN_CAU_HINH}")

    with DUONG_DAN_CAU_HINH.open("r", encoding="utf-8") as tep:
        cau_hinh = yaml.safe_load(tep)

    if not isinstance(cau_hinh, dict):
        raise ValueError("Cấu hình YAML phải là một mapping.")

    try:
        thong_tin = cau_hinh["project"]
        du_lieu = cau_hinh["data"]
        thu_muc = du_lieu["bts"]["raw_dir"]
        nam_dau = thong_tin["start_year"]
        nam_cuoi = thong_tin["end_year"]
        san_bay = thong_tin["airport"]
    except (KeyError, TypeError) as loi:
        raise ValueError("Cấu hình thiếu thông tin project hoặc data.bts.raw_dir.") from loi

    if type(nam_dau) is not int or type(nam_cuoi) is not int or nam_dau > nam_cuoi:
        raise ValueError("Khoảng năm nghiên cứu không hợp lệ.")
    if not isinstance(thu_muc, str) or not thu_muc.strip():
        raise ValueError("data.bts.raw_dir phải là đường dẫn không rỗng.")
    if not isinstance(san_bay, str) or not san_bay.strip():
        raise ValueError("project.airport phải là mã sân bay không rỗng.")

    return cau_hinh


def lay_nam_thang(ten_tep: str) -> tuple[int, int] | None:
    """Trích xuất năm và tháng từ tên ZIP chuẩn của BTS."""
    khop = re.search(r"_(\d{4})_(\d{1,2})\.zip$", ten_tep, flags=re.IGNORECASE)
    if not khop:
        return None

    nam, thang = int(khop.group(1)), int(khop.group(2))
    if not 1 <= thang <= 12:
        return None
    return nam, thang


def kiem_tra_zip(duong_dan: Path, kiem_tra_crc: bool) -> tuple[bool, str | None, str]:
    """Kiểm tra ZIP, trả về trạng thái, tên CSV và giải thích kết quả."""
    try:
        with ZipFile(duong_dan) as tep_zip:
            tep_csv = [
                ten for ten in tep_zip.namelist() if ten.lower().endswith(".csv")
            ]
            if len(tep_csv) != 1:
                return False, None, f"Số tệp CSV trong ZIP: {len(tep_csv)} (cần đúng 1)."
            if kiem_tra_crc and tep_zip.testzip() is not None:
                return False, None, "Phát hiện lỗi CRC trong ZIP."
            return True, tep_csv[0], "Hợp lệ."
    except (BadZipFile, OSError, RuntimeError, ValueError, EOFError) as loi:
        return False, None, f"Không đọc được ZIP: {loi}"


def doc_mau_chuyen_bay(
    duong_dan_zip: Path,
    ten_csv: str,
    ma_san_bay: str,
    so_dong_mau: int,
) -> pd.DataFrame:
    """Lấy mẫu các chuyến khởi hành từ sân bay chỉ định bằng cách đọc theo khối."""
    cac_khoi_mau: list[pd.DataFrame] = []
    so_dong_da_lay = 0

    with ZipFile(duong_dan_zip) as tep_zip:
        with tep_zip.open(ten_csv) as tep_csv:
            # Không tải toàn bộ CSV toàn quốc vào bộ nhớ cùng một lúc.
            for khoi in pd.read_csv(tep_csv, chunksize=50_000, low_memory=False):
                if "Origin" not in khoi.columns:
                    raise ValueError("Dữ liệu BTS thiếu cột bắt buộc Origin.")

                la_chuyen_khoi_hanh = (
                    khoi["Origin"]
                    .astype("string")
                    .str.upper()
                    .eq(ma_san_bay.upper())
                    .fillna(False)
                )
                khoi = khoi.loc[la_chuyen_khoi_hanh]
                if khoi.empty:
                    continue

                so_dong_can_lay = so_dong_mau - so_dong_da_lay
                cac_khoi_mau.append(khoi.head(so_dong_can_lay).copy())
                so_dong_da_lay += min(len(khoi), so_dong_can_lay)
                if so_dong_da_lay >= so_dong_mau:
                    break

    if not cac_khoi_mau:
        return pd.DataFrame()
    return pd.concat(cac_khoi_mau, ignore_index=True)


def bao_cao_mau(bang: pd.DataFrame) -> None:
    """In thống kê mô tả trên mẫu đã đọc."""
    print("\n--- 4.1. Thông tin mẫu ---")
    print(f"Số chuyến bay được lấy mẫu: {len(bang):,}")
    print(f"Số cột: {len(bang.columns)}")
    print("Các cột đầu tiên:", ", ".join(bang.columns[:20]))
    print("\nNăm dòng đầu:")
    print(bang.head().to_string(index=False))

    print("\n--- 4.2. Giá trị thiếu ---")
    gia_tri_thieu = bang.isna().sum().sort_values(ascending=False)
    print(gia_tri_thieu.head(20).to_string())

    print("\n--- 4.3. Bản ghi trùng ---")
    cot_hien_co = [cot for cot in COT_NHAN_DIEN_CHUYEN_BAY if cot in bang.columns]
    cot_thieu = [cot for cot in COT_NHAN_DIEN_CHUYEN_BAY if cot not in bang.columns]
    if cot_thieu:
        print("Thiếu các cột nhận diện chuyến bay:", ", ".join(cot_thieu))
    if len(cot_hien_co) == len(COT_NHAN_DIEN_CHUYEN_BAY):
        so_ban_ghi_trung = int(bang.duplicated(subset=cot_hien_co).sum())
        print(f"Số bản ghi trùng theo khóa chuyến bay: {so_ban_ghi_trung}")
    else:
        print("Không tính bản ghi trùng theo khóa vì thiếu cột bắt buộc.")

    print("\n--- 4.4. Kiểu dữ liệu ---")
    print(bang.dtypes.to_string())

    print("\n--- 4.5. Thống kê các cột số quan trọng ---")
    for cot in COT_SO_CAN_KHAO_SAT:
        if cot not in bang.columns:
            print(f"Bỏ qua cột chưa có: {cot}")
            continue
        chuoi_so = pd.to_numeric(bang[cot], errors="coerce")
        print(f"\n{cot}:")
        print(chuoi_so.describe().to_string())

    print(
        "\nLƯU Ý: Đây chỉ là thống kê từ mẫu JFK của một tệp tháng; "
        "không suy rộng trực tiếp cho toàn bộ giai đoạn 2023–2025."
    )


def main() -> int:
    bo_phan_tich = argparse.ArgumentParser(description="Khảo sát tệp ZIP BTS và mẫu chuyến bay JFK")
    bo_phan_tich.add_argument(
        "--kiem-tra-crc",
        action="store_true",
        help="Kiểm tra CRC toàn bộ ZIP (mất thêm thời gian).",
    )
    bo_phan_tich.add_argument(
        "--so-dong-mau",
        type=int,
        default=1000,
        help="Số chuyến khởi hành JFK tối đa cần lấy từ tệp tháng đầu tiên.",
    )
    tham_so = bo_phan_tich.parse_args()
    if tham_so.so_dong_mau <= 0:
        bo_phan_tich.error("--so-dong-mau phải lớn hơn 0.")

    bat_dau = time.perf_counter()
    cau_hinh = doc_cau_hinh()
    du_lieu = cau_hinh["data"]["bts"]["raw_dir"]
    thu_muc_bts = Path(du_lieu).expanduser()
    if not thu_muc_bts.is_absolute():
        thu_muc_bts = THU_MUC_GOC / thu_muc_bts

    nam_dau = cau_hinh["project"]["start_year"]
    nam_cuoi = cau_hinh["project"]["end_year"]
    ma_san_bay = cau_hinh["project"]["airport"]

    print("=" * 65)
    print("PHẦN 1 - CẤU HÌNH DỰ ÁN")
    print(f"Thư mục gốc: {THU_MUC_GOC}")
    print(f"Thư mục BTS: {thu_muc_bts}")
    print(f"Sân bay nghiên cứu: {ma_san_bay}")
    print(f"Giai đoạn: {nam_dau}–{nam_cuoi}")

    if not thu_muc_bts.is_dir():
        print("Không tìm thấy thư mục dữ liệu BTS.")
        return 1

    cac_zip = sorted(thu_muc_bts.glob("*.zip"))
    print("\nPHẦN 2 - KIỂM TRA DANH SÁCH ZIP")
    print(f"Tổng số ZIP trong thư mục: {len(cac_zip)}")

    cac_tep_hop_le: list[tuple[int, int, Path, str]] = []
    nam_thang_da_co: set[tuple[int, int]] = set()
    so_zip_loi = 0

    for duong_dan_zip in cac_zip:
        nam_thang = lay_nam_thang(duong_dan_zip.name)
        if nam_thang is None:
            print(f"[BỎ QUA] Không xác định được năm/tháng: {duong_dan_zip.name}")
            continue
        nam, thang = nam_thang
        if not nam_dau <= nam <= nam_cuoi:
            continue
        hop_le, ten_csv, thong_bao = kiem_tra_zip(duong_dan_zip, tham_so.kiem_tra_crc)
        if not hop_le or ten_csv is None:
            print(f"[LỖI] {nam}-{thang:02d}: {thong_bao}")
            so_zip_loi += 1
            continue
        nam_thang_da_co.add((nam, thang))
        cac_tep_hop_le.append((nam, thang, duong_dan_zip, ten_csv))

    du_kien = {(nam, thang) for nam in range(nam_dau, nam_cuoi + 1) for thang in range(1, 13)}
    thieu = sorted(du_kien - nam_thang_da_co)
    print(f"ZIP hợp lệ trong giai đoạn: {len(cac_tep_hop_le)}")
    print(f"ZIP lỗi: {so_zip_loi}")
    print(f"Số tháng chưa có ZIP hợp lệ: {len(thieu)}")
    if thieu:
        print("Các tháng còn thiếu:", ", ".join(f"{nam}-{thang:02d}" for nam, thang in thieu))

    if not cac_tep_hop_le:
        print("Không có ZIP hợp lệ để khảo sát. Hãy kiểm tra dữ liệu tải về.")
        return 1

    print("\nPHẦN 3 - ĐỌC MẪU CSV")
    nam, thang, duong_dan_zip, ten_csv = sorted(cac_tep_hop_le)[0]
    print(f"Tệp được chọn: {nam}-{thang:02d} | {duong_dan_zip.name}")
    print(f"CSV bên trong: {ten_csv}")

    try:
        bang_mau = doc_mau_chuyen_bay(
            duong_dan_zip, ten_csv, ma_san_bay, tham_so.so_dong_mau
        )
    except (OSError, BadZipFile, ValueError, pd.errors.ParserError) as loi:
        print(f"Không đọc được mẫu BTS: {loi}")
        return 1

    if bang_mau.empty:
        print("Không tìm thấy chuyến khởi hành tại sân bay nghiên cứu trong tệp tháng này.")
        return 1

    print("\nPHẦN 4 - KHẢO SÁT DỮ LIỆU MẪU")
    bao_cao_mau(bang_mau)
    print("\nPHẦN 5 - THỜI GIAN CHẠY")
    print(f"Tổng thời gian: {time.perf_counter() - bat_dau:.2f} giây")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
