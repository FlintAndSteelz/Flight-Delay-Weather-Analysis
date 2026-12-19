from pathlib import Path

import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from src import flight_weather


def test_lam_sach_loc_chuyen_khoi_hanh_jfk(bts_tho: pd.DataFrame) -> None:
    ban_goc = bts_tho.copy(deep=True)

    sau = flight_weather.lam_sach(bts_tho)

    assert sau["Origin"].tolist() == ["JFK", "JFK"]
    assert sau["Dest"].tolist() == ["BOS", "BOS"]
    assert sau["DepDelay"].tolist() == [-5, 15]
    assert sau["thoi_diem_khoi_hanh_du_kien"].iloc[0] == pd.Timestamp("2022-01-02")
    assert_frame_equal(bts_tho, ban_goc)
    assert_frame_equal(flight_weather.lam_sach(bts_tho), sau)


def test_lam_sach_bang_rong(bts_tho: pd.DataFrame) -> None:
    from src.flight_weather.lop_co_so import DuLieuHongError

    with pytest.raises(DuLieuHongError):
        flight_weather.lam_sach(bts_tho.iloc[:0])


def test_lam_sach_cot_khoa_toan_gia_tri_thieu(bts_tho: pd.DataFrame) -> None:
    from src.flight_weather.lop_co_so import DuLieuHongError

    bts_tho["Origin"] = pd.NA

    with pytest.raises(DuLieuHongError):
        flight_weather.lam_sach(bts_tho)


def test_thong_ke_lam_sach_khop_dap_so_tinh_tay(bts_tho: pd.DataFrame) -> None:
    sau = flight_weather.lam_sach(bts_tho)

    dem = flight_weather.thong_ke_lam_sach(bts_tho, sau)

    # Dòng một thiếu CancellationCode và đổi KJFK thành JFK.
    # Dòng ba trùng dòng hai. Dòng bốn có DepDelay sai, trước khi bị lọc theo sân bay.
    assert dem == {
        "gia_tri_thieu": 1,
        "ban_ghi_trung": 1,
        "kieu_sai": 1,
        "danh_muc_chuan_hoa": 1,
    }
    assert all(type(so_dem) is int for so_dem in dem.values())


def test_thong_ke_lam_sach_cot_do_mua_toan_gia_tri_thieu(thu_muc_mau: Path) -> None:
    truoc = pd.read_csv(thu_muc_mau / "iem.csv")
    truoc["p01i"] = "M"
    sau = flight_weather.lam_sach(truoc)

    assert len(sau) == len(truoc)
    assert sau["p01i"].isna().all()
    # Hai ô đo mưa thiếu, sáu cặp mã/độ cao mây trống và một mã thời tiết trống.
    assert flight_weather.thong_ke_lam_sach(truoc, sau)["gia_tri_thieu"] == 15
