"""Diem vao dieu phoi toan bo quy trinh du an phan tich chuyen bay JFK va thoi tiet IEM."""
import argparse
import json
import logging
import random
import sys
import time
from pathlib import Path
import numpy as np
import pandas as pd

# Cho phep import truc tiep goi trong src/ ma khong can cai dat editable
DUONG_DAN_SRC = Path(__file__).resolve().parent / "src"
if str(DUONG_DAN_SRC) not in sys.path:
    sys.path.insert(0, str(DUONG_DAN_SRC))

from flight_weather.cau_hinh import CauHinhDuAn
from flight_weather.lam_sach import lam_sach, thong_ke_lam_sach
from flight_weather.lop_co_so import KhongTimThayDuLieuError, LoiDuAnError
from flight_weather.nap import nap_du_lieu
from flight_weather.phan_tich import BoPhanTichChuyenBayThoiTiet, tong_hop, tra_loi_cau_hoi


def thiet_lap_nhat_ky(tep_log: Path) -> logging.Logger:
    """Cau hinh ghi nhat ky dong thoi ra man hinh va tep ket_qua/nhat_ky.log."""
    tep_log.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("flight_weather")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    dinh_dang = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")

    ghi_tep = logging.FileHandler(tep_log, mode="a", encoding="utf-8")
    ghi_tep.setFormatter(dinh_dang)
    logger.addHandler(ghi_tep)

    ghi_console = logging.StreamHandler(sys.stdout)
    ghi_console.setFormatter(dinh_dang)
    logger.addHandler(ghi_console)

    # Dong bo logger cua cac mo-dun con trong src/flight_weather/
    root_pkg_logger = logging.getLogger("flight_weather")
    root_pkg_logger.propagate = False
    return logger


def khoa_hat_giong(seed: int) -> None:
    """Co dinh hat giong ngau nhien de dam bao tinh tai lap."""
    random.seed(seed)
    np.random.seed(seed)


def chay_giai_doan_nap(cfg: CauHinhDuAn, logger: logging.Logger) -> None:
    """Giai doan 1: Nap du lieu tho tu data/raw/ va luu ban trung gian ra data/interim/."""
    logger.info("=== BAT DAU GIAI DOAN 1: NAP DU LIEU ===")
    dd = cfg.duong_dan

    df_bts = nap_du_lieu(dd["tho_bts"])
    dd["trung_gian_bts"].parent.mkdir(parents=True, exist_ok=True)
    df_bts.to_csv(dd["trung_gian_bts"], index=False)
    logger.info("Da luu du lieu trung gian BTS (%d dong) -> %s", len(df_bts), dd["trung_gian_bts"])

    df_iem = nap_du_lieu(dd["tho_iem"])
    dd["trung_gian_iem"].parent.mkdir(parents=True, exist_ok=True)
    df_iem.to_csv(dd["trung_gian_iem"], index=False)
    logger.info("Da luu du lieu trung gian IEM (%d dong) -> %s", len(df_iem), dd["trung_gian_iem"])


def chay_giai_doan_lam_sach(cfg: CauHinhDuAn, logger: logging.Logger) -> dict[str, dict[str, int]]:
    """Giai doan 2: Lam sach du lieu trung gian va luu ket qua sach ra data/processed/."""
    logger.info("=== BAT DAU GIAI DOAN 2: LAM SACH DU LIEU ===")
    dd = cfg.duong_dan

    for khoa in ("trung_gian_bts", "trung_gian_iem"):
        if not dd[khoa].exists():
            raise KhongTimThayDuLieuError(f"Khong tim thay tep trung gian '{dd[khoa]}'. Hay chay '--giai-doan nap' truoc.")

    df_bts_tho = pd.read_csv(dd["trung_gian_bts"], low_memory=False)
    df_bts_sach = lam_sach(df_bts_tho)
    tk_bts = thong_ke_lam_sach(df_bts_tho, df_bts_sach)
    dd["sach_bts"].parent.mkdir(parents=True, exist_ok=True)
    df_bts_sach.to_csv(dd["sach_bts"], index=False)
    logger.info("Da luu du lieu sach BTS (%d dong) -> %s | Thong ke: %s", len(df_bts_sach), dd["sach_bts"], tk_bts)

    df_iem_tho = pd.read_csv(dd["trung_gian_iem"], low_memory=False)
    df_iem_sach = lam_sach(df_iem_tho)
    tk_iem = thong_ke_lam_sach(df_iem_tho, df_iem_sach)
    dd["sach_iem"].parent.mkdir(parents=True, exist_ok=True)
    df_iem_sach.to_csv(dd["sach_iem"], index=False)
    logger.info("Da luu du lieu sach IEM (%d dong) -> %s | Thong ke: %s", len(df_iem_sach), dd["sach_iem"], tk_iem)

    return {"chuyen_bay_bts": tk_bts, "thoi_tiet_iem": tk_iem}


def chay_giai_doan_phan_tich(
    cfg: CauHinhDuAn,
    logger: logging.Logger,
    thong_ke_sach: dict[str, dict[str, int]] | None = None,
    thoi_gian_bat_dau: float | None = None,
) -> dict[str, object]:
    """Giai doan 3: Hop nhat du lieu, doi chung Clear/Not Clear, tinh Spearman va ghi tom_tat.json."""
    logger.info("=== BAT DAU GIAI DOAN 3: HOP NHAT & PHAN TICH DU LIEU ===")
    dd = cfg.duong_dan
    pt_cfg = cfg["phan_tich"]

    for khoa in ("sach_bts", "sach_iem"):
        if not dd[khoa].exists():
            raise KhongTimThayDuLieuError(f"Khong tim thay du lieu sach '{dd[khoa]}'. Hay chay '--giai-doan lam-sach' truoc.")

    # Giu nguyen chuoi 'Not_Cancelled' khong bi pandas doc nham thanh NaN
    df_bts = pd.read_csv(dd["sach_bts"], keep_default_na=False, na_values=["", "NaN", "nan"])
    df_iem = pd.read_csv(dd["sach_iem"])

    bo_pt = BoPhanTichChuyenBayThoiTiet(
        nguong_tre_phut=int(pt_cfg["nguong_tre_phut"]),
        khoa_chuyen_bay=tuple(pt_cfg["khoa_ghep_chuyen_bay"]),
        khoa_thoi_tiet=tuple(pt_cfg["khoa_ghep_thoi_tiet"]),
        nhom_troi_quang=str(pt_cfg.get("nhom_thoi_tiet_tot", "Clear")),
    )

    # 1. Hop nhat 2 bang va luu ra data/processed/
    df_merged = bo_pt.hop_nhat(df_bts, df_iem)
    dd["sach_hop_nhat"].parent.mkdir(parents=True, exist_ok=True)
    df_merged.to_csv(dd["sach_hop_nhat"], index=False)
    logger.info("Da luu du lieu hop nhat (%d dong) -> %s", len(df_merged), dd["sach_hop_nhat"])

    # 2. Xuat 3 bang ket qua phan tich ra ket_qua/bang/
    thu_muc_bang = dd["thu_muc_bang"]
    thu_muc_bang.mkdir(parents=True, exist_ok=True)

    df_doi_chung = bo_pt.doi_chung_clear_vs_not_clear(df_merged)
    tep_b0 = thu_muc_bang / "b0_doi_chung_clear_vs_not_clear.csv"
    df_doi_chung.to_csv(tep_b0, index=False, encoding="utf-8-sig")

    df_tong_hop = tong_hop(df_merged)
    tep_b1 = thu_muc_bang / "b1_tong_hop_theo_thoi_tiet.csv"
    df_tong_hop.to_csv(tep_b1, index=False, encoding="utf-8-sig")

    df_spearman = bo_pt.tuong_quan_spearman(df_merged)
    tep_b2 = thu_muc_bang / "b2_tuong_quan_spearman.csv"
    df_spearman.to_csv(tep_b2, index=False, encoding="utf-8-sig")
    logger.info("Da xuat 3 bang ket qua vao: %s", thu_muc_bang)

    # 3. Tra loi cau hoi nghien cuu va xuat ket_qua/tom_tat.json
    ket_qua_cau_hoi = tra_loi_cau_hoi(df_merged)
    nhom_info = cfg["thong_tin_nhom"]
    thoi_gian_chay = round(time.perf_counter() - thoi_gian_bat_dau, 2) if thoi_gian_bat_dau else None

    tom_tat: dict[str, object] = {
        "nhom": nhom_info["nhom"],
        "thanh_vien": nhom_info["thanh_vien"],
        "cau_hoi": nhom_info["cau_hoi"],
        "du_lieu": {
            "so_dong_chuyen_bay_sach": int(len(df_bts)),
            "so_dong_thoi_tiet_sach": int(len(df_iem)),
            "so_dong_hop_nhat": int(len(df_merged)),
            "tep_hop_nhat": str(dd["sach_hop_nhat"].as_posix()),
        },
        "thong_ke_lam_sach": thong_ke_sach or {},
        "ket_qua_phan_tich": ket_qua_cau_hoi,
        "danh_sach_bang": [
            str(tep_b0.as_posix()),
            str(tep_b1.as_posix()),
            str(tep_b2.as_posix()),
        ],
        "thoi_gian_chay_giay": thoi_gian_chay,
    }

    dd["tom_tat"].parent.mkdir(parents=True, exist_ok=True)
    with dd["tom_tat"].open("w", encoding="utf-8") as f:
        json.dump(tom_tat, f, ensure_ascii=False, indent=2)
    logger.info("Da xuat tep tom tat ket qua -> %s", dd["tom_tat"])

    return tom_tat


def chay_giai_doan_bieu_do(cfg: CauHinhDuAn, logger: logging.Logger) -> list[str]:
    """Giai doan 4: Ve va luu cac bieu do truc quan hoa ra ket_qua/hinh/."""
    logger.info("=== BAT DAU GIAI DOAN 4: VE BIEU DO ===")
    from flight_weather.bieu_do import BoVeBieuDoChuyenBay

    dd = cfg.duong_dan
    if not dd["sach_hop_nhat"].exists():
        raise KhongTimThayDuLieuError(f"Khong tim thay '{dd['sach_hop_nhat']}'. Hay chay '--giai-doan phan-tich' truoc.")

    df_merged = pd.read_csv(dd["sach_hop_nhat"], keep_default_na=False, na_values=["", "NaN", "nan"])
    bd_cfg = cfg["bieu_do"]
    pt_cfg = cfg["phan_tich"]

    bo_ve = BoVeBieuDoChuyenBay(
        dpi=int(bd_cfg.get("dpi", 150)),
        nguong_tre_phut=int(pt_cfg.get("nguong_tre_phut", 15)),
    )
    ds_anh = bo_ve.ve_tat_ca(
        df_hop_nhat=df_merged,
        thu_muc_xuat=dd["thu_muc_hinh"],
        ten_tep=bd_cfg.get("ten_tep_hinh"),
    )
    return [p.as_posix() for p in ds_anh]


def phan_tich_tham_so_dong_lenh() -> argparse.Namespace:
    """Doc tham so --giai-doan va --cau-hinh tu dong lenh."""
    parser = argparse.ArgumentParser(
        description="Chuong trinh phan tich anh huong cua thoi tiet toi tre/huy chuyen bay tai JFK."
    )
    parser.add_argument(
        "--giai-doan",
        choices=["nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"],
        default="tat-ca",
        help="Chon giai doan can thuc thi (mac dinh: tat-ca).",
    )
    parser.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml",
        help="Duong dan toi tep cau hinh YAML (mac dinh: cau_hinh.yaml).",
    )
    return parser.parse_args()


def main() -> None:
    """Ham dieu phoi chinh."""
    args = phan_tich_tham_so_dong_lenh()
    bat_dau = time.perf_counter()

    try:
        cfg = CauHinhDuAn.tu_tep(args.cau_hinh)
        logger = thiet_lap_nhat_ky(cfg.duong_dan["nhat_ky"])
        khoa_hat_giong(cfg.seed)
        logger.info("Khoi dong voi cau hinh: %s", cfg)

        thong_ke_sach = None

        if args.giai_doan in ("nap", "tat-ca"):
            chay_giai_doan_nap(cfg, logger)
            print("[xong] nap")

        if args.giai_doan in ("lam-sach", "tat-ca"):
            thong_ke_sach = chay_giai_doan_lam_sach(cfg, logger)
            print("[xong] lam-sach")

        if args.giai_doan in ("phan-tich", "tat-ca"):
            chay_giai_doan_phan_tich(cfg, logger, thong_ke_sach=thong_ke_sach, thoi_gian_bat_dau=bat_dau)
            print("[xong] phan-tich")

        if args.giai_doan in ("bieu-do", "tat-ca"):
            chay_giai_doan_bieu_do(cfg, logger)
            print("[xong] bieu-do")

    except LoiDuAnError as loi:
        print(f"[LOI DU AN] {loi}", file=sys.stderr)
        sys.exit(1)
    except Exception as loi_he_thong:
        print(f"[LOI HE THONG] {loi_he_thong}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()