"""Tải song song các tệp ZIP BTS theo tháng, mặc định sáu luồng.

Chạy từ thư mục gốc của repository:
    python scripts/tai_bts_6_luong.py --thu
    python scripts/tai_bts_6_luong.py --nam 2024 --so-luong 6
    python scripts/tai_bts_6_luong.py

Không chạy đồng thời với script tải tuần tự vì cả hai dùng cùng tệp .part.
"""

from __future__ import annotations

import argparse
import signal
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zipfile import BadZipFile, ZipFile


THU_MUC_GOC = Path(__file__).resolve().parents[1]
THU_MUC_LUU = THU_MUC_GOC / "data" / "raw" / "bts"
DIA_CHI_NGUON = "https://transtats.bts.gov/PREZIP/"
KICH_THUOC_KHOI = 1024 * 1024
BUOC_THONG_BAO = 20 * 1024 * 1024
SO_LAN_THU = 3
KHOA_IN = threading.Lock()
YEU_CAU_DUNG = threading.Event()


def ghi_thong_bao(thong_bao: str) -> None:
    """In thông báo an toàn khi có nhiều luồng tải cùng lúc."""
    with KHOA_IN:
        print(thong_bao, flush=True)


def zip_hop_le(duong_dan: Path) -> bool:
    """Kiểm tra ZIP có CSV và không có lỗi CRC."""
    if not duong_dan.is_file() or duong_dan.stat().st_size == 0:
        return False
    try:
        with ZipFile(duong_dan) as tep_zip:
            if not any(ten.lower().endswith(".csv") for ten in tep_zip.namelist()):
                return False
            return tep_zip.testzip() is None
    except (BadZipFile, OSError, RuntimeError, ValueError, EOFError):
        return False


def tai_mot_thang(nam: int, thang: int) -> tuple[str, str]:
    """Trả về (tháng, trạng thái) sau khi kiểm tra/tải ZIP."""
    nhan = f"{nam}-{thang:02d}"
    ten_tep = (
        "On_Time_Reporting_Carrier_On_Time_Performance_1987_present_"
        f"{nam}_{thang}.zip"
    )
    duong_dan_dich = THU_MUC_LUU / ten_tep
    tep_tam = THU_MUC_LUU / f"{ten_tep}.part"

    if YEU_CAU_DUNG.is_set():
        return nhan, "da_dung"

    if zip_hop_le(duong_dan_dich):
        ghi_thong_bao(f"[BỎ QUA] {nhan}: ZIP hiện có đã qua kiểm tra CRC.")
        return nhan, "bo_qua"

    for lan in range(1, SO_LAN_THU + 1):
        if YEU_CAU_DUNG.is_set():
            tep_tam.unlink(missing_ok=True)
            return nhan, "da_dung"
        try:
            tep_tam.unlink(missing_ok=True)
            yeu_cau = Request(
                DIA_CHI_NGUON + ten_tep,
                headers={"User-Agent": "Mozilla/5.0 (du an nghien cuu BTS)"},
            )
            ghi_thong_bao(f"[BẮT ĐẦU] {nhan}: lần {lan}/{SO_LAN_THU}")

            with urlopen(yeu_cau, timeout=60) as phan_hoi:
                with tep_tam.open("wb") as tep_dau_ra:
                    so_byte = 0
                    moc_thong_bao = BUOC_THONG_BAO
                    while True:
                        if YEU_CAU_DUNG.is_set():
                            raise InterruptedError("Có yêu cầu dừng tải.")
                        khoi = phan_hoi.read(KICH_THUOC_KHOI)
                        if not khoi:
                            break
                        tep_dau_ra.write(khoi)
                        so_byte += len(khoi)
                        if so_byte >= moc_thong_bao:
                            ghi_thong_bao(
                                f"[TIẾN ĐỘ] {nhan}: {so_byte / 1_000_000:.1f} MB"
                            )
                            moc_thong_bao += BUOC_THONG_BAO

            if not zip_hop_le(tep_tam):
                raise ValueError("ZIP mới tải không hợp lệ hoặc không qua kiểm tra CRC.")
            tep_tam.replace(duong_dan_dich)
            ghi_thong_bao(f"[THÀNH CÔNG] {nhan}")
            return nhan, "thanh_cong"

        except InterruptedError:
            tep_tam.unlink(missing_ok=True)
            return nhan, "da_dung"
        except (HTTPError, URLError, OSError, ValueError, BadZipFile, EOFError) as loi:
            tep_tam.unlink(missing_ok=True)
            ghi_thong_bao(f"[LỖI] {nhan}: lần {lan}/{SO_LAN_THU}: {loi}")
            if lan < SO_LAN_THU and not YEU_CAU_DUNG.is_set():
                time.sleep(3 * lan)

    return nhan, "loi"


def yeu_cau_dung(so_tin_hieu, khung_xu_ly) -> None:
    """Đánh dấu yêu cầu dừng an toàn khi nhận tín hiệu ngắt."""
    del so_tin_hieu, khung_xu_ly
    YEU_CAU_DUNG.set()
    ghi_thong_bao("\nĐã nhận yêu cầu dừng. Các luồng đang kết thúc công việc.")


def main() -> int:
    phan_tich = argparse.ArgumentParser(
        description="Tải ZIP dữ liệu BTS 2022–2025 song song."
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
    phan_tich.add_argument(
        "--so-luong", "--workers", dest="so_luong", type=int, default=6,
        help="Số luồng tải đồng thời (mặc định: 6, tối đa: 12).",
    )
    tham_so = phan_tich.parse_args()
    if tham_so.thu and tham_so.nam is not None:
        phan_tich.error("Chỉ chọn --thu hoặc --nam, không dùng đồng thời.")
    if not 1 <= tham_so.so_luong <= 12:
        phan_tich.error("--so-luong phải trong khoảng 1 đến 12.")

    THU_MUC_LUU.mkdir(parents=True, exist_ok=True)
    if tham_so.thu:
        cac_thang = [(2025, 1)]
    elif tham_so.nam is not None:
        cac_thang = [(tham_so.nam, thang) for thang in range(1, 13)]
    else:
        cac_thang = [
            (nam, thang) for nam in range(2022, 2026) for thang in range(1, 13)
        ]

    signal.signal(signal.SIGINT, yeu_cau_dung)
    ghi_thong_bao(f"Thư mục lưu: {THU_MUC_LUU}")
    ghi_thong_bao(f"Số luồng đồng thời: {tham_so.so_luong}")
    thong_ke = {"thanh_cong": 0, "bo_qua": 0, "loi": 0, "da_dung": 0}

    with ThreadPoolExecutor(max_workers=tham_so.so_luong) as bo_luong:
        tac_vu = [bo_luong.submit(tai_mot_thang, nam, thang) for nam, thang in cac_thang]
        for tac_vu_hoan_tat in as_completed(tac_vu):
            try:
                _, trang_thai = tac_vu_hoan_tat.result()
                thong_ke[trang_thai] += 1
            except Exception as loi:
                thong_ke["loi"] += 1
                ghi_thong_bao(f"[LỖI] Luồng tải gặp lỗi không dự kiến: {loi}")

    ghi_thong_bao(
        f"Kết quả: thành công={thong_ke['thanh_cong']}, "
        f"bỏ qua={thong_ke['bo_qua']}, lỗi={thong_ke['loi']}, "
        f"đã dừng={thong_ke['da_dung']}."
    )
    if YEU_CAU_DUNG.is_set():
        return 130
    if thong_ke["loi"]:
        ghi_thong_bao("Có tháng tải lỗi. Chạy lại để tiếp tục, ZIP hợp lệ sẽ được bỏ qua.")
        return 1
    ghi_thong_bao("Tất cả ZIP yêu cầu đã tồn tại và qua kiểm tra.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
