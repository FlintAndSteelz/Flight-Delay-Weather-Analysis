"""Bo 14 kiem thu don vi va tich hop cho du lieu mau 2025 (tao boi tao_mau.py)."""
from pathlib import Path
import pandas as pd
import pytest

from flight_weather import (
    lam_sach,
    nap_du_lieu,
    thong_ke_lam_sach,
    tong_hop,
    tra_loi_cau_hoi,
    ve_bieu_do,
)
from flight_weather.cau_hinh import CauHinhDuAn
from flight_weather.lop_co_so import (
    DuLieuHongError,
    KhongTimThayDuLieuError,
    LoiDuAnError,
    ThieuCotError,
)
from flight_weather.phan_tich import BoPhanTichChuyenBayThoiTiet


# --- 1. Kiem thu ham nap_du_lieu ---

def test_nap_du_lieu_bts_va_iem_hop_le(nguon_du_lieu_tho: tuple[Path, Path]) -> None:
    thu_muc_bts, tep_iem = nguon_du_lieu_tho
    df_bts = nap_du_lieu(thu_muc_bts, nam_bat_dau=2023, nam_ket_thuc=2025)
    df_iem = nap_du_lieu(tep_iem, nam_bat_dau=2023, nam_ket_thuc=2025)

    assert len(df_bts) == 5
    assert (df_bts["Origin"] == "JFK").all()
    assert (df_bts["Year"] == 2025).all()
    assert len(df_iem) == 3


def test_nap_du_lieu_khong_ton_tai_bao_loi(tmp_path: Path) -> None:
    with pytest.raises(KhongTimThayDuLieuError):
        nap_du_lieu(tmp_path / "duong_dan_khong_ton_tai.csv")


def test_nap_du_lieu_tep_rong_bao_loi(tmp_path: Path) -> None:
    tep_rong = tmp_path / "rong.csv"
    tep_rong.write_text("", encoding="utf-8")
    with pytest.raises(DuLieuHongError):
        nap_du_lieu(tep_rong)


# --- 2. Kiem thu ham lam_sach & thong_ke_lam_sach ---

def test_lam_sach_chuyen_bay_va_thoi_tiet_khong_sua_ban_goc(
    df_chuyen_bay_mau: pd.DataFrame,
    df_thoi_tiet_mau: pd.DataFrame,
) -> None:
    ban_sao_cb = df_chuyen_bay_mau.copy()
    cb_sach = lam_sach(df_chuyen_bay_mau)
    tt_sach = lam_sach(df_thoi_tiet_mau)

    pd.testing.assert_frame_equal(df_chuyen_bay_mau, ban_sao_cb)
    assert len(cb_sach) == len(df_chuyen_bay_mau) - 1  # 5 -> 4 dong
    assert "Sched_Dep_Hour" in cb_sach.columns
    assert "DepDelayMinutes" in cb_sach.columns

    assert tt_sach["tmpf"].isna().sum() == 0
    assert set(tt_sach["wxcodes"]).issubset({"Clear", "Fog_Mist", "Rain", "Snow_Ice", "Thunderstorm"})


def test_lam_sach_bang_rong_va_thieu_cot_bao_loi() -> None:
    with pytest.raises(DuLieuHongError):
        lam_sach(pd.DataFrame())

    with pytest.raises(ThieuCotError):
        lam_sach(pd.DataFrame({"Origin": ["JFK"], "DepDelay": [10.0]}))


def test_lam_sach_cot_toan_thieu_bao_loi(df_thoi_tiet_mau: pd.DataFrame) -> None:
    df_loi = df_thoi_tiet_mau.copy()
    df_loi["tmpf"] = None
    with pytest.raises(DuLieuHongError):
        lam_sach(df_loi)


def test_thong_ke_lam_sach_bat_bien(
    df_chuyen_bay_mau: pd.DataFrame,
    df_thoi_tiet_mau: pd.DataFrame,
) -> None:
    cb_sach = lam_sach(df_chuyen_bay_mau)
    tk_cb = thong_ke_lam_sach(df_chuyen_bay_mau, cb_sach)

    assert set(tk_cb.keys()) == {"gia_tri_thieu", "ban_ghi_trung", "kieu_sai", "danh_muc_chuan_hoa"}
    assert tk_cb["ban_ghi_trung"] == 1
    assert all(v >= 0 for v in tk_cb.values())

    tt_sach = lam_sach(df_thoi_tiet_mau)
    tk_tt = thong_ke_lam_sach(df_thoi_tiet_mau, tt_sach)
    assert tk_tt["gia_tri_thieu"] >= 1


# --- 3. Kiem thu hop_nhat, tong_hop & tra_loi_cau_hoi ---

def test_hop_nhat_khong_nhan_ban_dong(
    df_chuyen_bay_mau: pd.DataFrame,
    df_thoi_tiet_mau: pd.DataFrame,
) -> None:
    cb_sach = lam_sach(df_chuyen_bay_mau)
    tt_sach = lam_sach(df_thoi_tiet_mau)
    bo_pt = BoPhanTichChuyenBayThoiTiet()
    df_merged = bo_pt.hop_nhat(cb_sach, tt_sach)

    assert len(df_merged) == len(cb_sach)
    assert "Is_Delayed" in df_merged.columns
    assert "Is_Adverse_Weather" in df_merged.columns


def test_tong_hop_theo_thoi_tiet_va_nhom_tuy_chon(
    df_chuyen_bay_mau: pd.DataFrame,
    df_thoi_tiet_mau: pd.DataFrame,
) -> None:
    bo_pt = BoPhanTichChuyenBayThoiTiet()
    df_merged = bo_pt.hop_nhat(lam_sach(df_chuyen_bay_mau), lam_sach(df_thoi_tiet_mau))

    bang_tt = tong_hop(df_merged)
    assert "Loai_Thoi_Tiet" in bang_tt.columns
    assert "Ty_Le_Tre_Phan_Tram" in bang_tt.columns

    bang_hang = tong_hop(df_merged, theo=["Reporting_Airline"])
    assert "Reporting_Airline" in bang_hang.columns
    assert bang_hang["Tong_Chuyen_Bay"].sum() == len(df_merged)


def test_tra_loi_cau_hoi_day_du_chi_so(
    df_chuyen_bay_mau: pd.DataFrame,
    df_thoi_tiet_mau: pd.DataFrame,
) -> None:
    bo_pt = BoPhanTichChuyenBayThoiTiet()
    df_merged = bo_pt.hop_nhat(lam_sach(df_chuyen_bay_mau), lam_sach(df_thoi_tiet_mau))

    kq = tra_loi_cau_hoi(df_merged)
    assert kq["tong_so_chuyen_phan_tich"] == 4
    assert "rq1_thoi_tiet" in kq
    assert "tac_nhan_khac_khi_troi_clear" in kq
    assert "insight_dip_dac_biet" in kq
    assert "insight_do_tre_nen_theo_thang" in kq


# --- 4. Kiem thu ham ve_bieu_do ---

def test_ve_bieu_do_xuat_du_6_tep_png(
    tmp_path: Path,
    df_chuyen_bay_mau: pd.DataFrame,
    df_thoi_tiet_mau: pd.DataFrame,
) -> None:
    bo_pt = BoPhanTichChuyenBayThoiTiet()
    df_merged = bo_pt.hop_nhat(lam_sach(df_chuyen_bay_mau), lam_sach(df_thoi_tiet_mau))

    thu_muc_hinh = tmp_path / "hinh"
    ds_anh = ve_bieu_do(df_merged, thu_muc_hinh)

    assert len(ds_anh) == 6
    for tep_anh in ds_anh:
        assert tep_anh.exists()
        assert tep_anh.stat().st_size > 0


def test_ve_bieu_do_bang_rong_bao_loi(tmp_path: Path) -> None:
    with pytest.raises(DuLieuHongError):
        ve_bieu_do(pd.DataFrame(), tmp_path)


# --- 5. Kiem thu cau hinh YAML ---

def test_cau_hinh_du_an_nap_yaml() -> None:
    cfg = CauHinhDuAn.tu_tep("cau_hinh.yaml")
    assert isinstance(cfg.seed, int)
    assert "tho_bts" in cfg.duong_dan
    assert "CauHinhDuAn" in repr(cfg)


def test_cau_hinh_thieu_tep_bao_loi(tmp_path: Path) -> None:
    with pytest.raises(LoiDuAnError):
        CauHinhDuAn.tu_tep(tmp_path / "khong_co.yaml")