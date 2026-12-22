"""Thử xuất PNG trong thư mục tạm."""

from pathlib import Path

import pandas as pd
import pytest
from PIL import Image

from flight_weather import lam_sach, nap_du_lieu, ve_bieu_do
from flight_weather.cau_hinh import CauHinh
from flight_weather.lam_sach import BoLamSach
from flight_weather.lop_co_so import DuLieuError, ThieuCotError


def test_ve_bieu_do_thong_thuong(tmp_path):
    mau = Path(__file__).parent / "du_lieu_mau"
    d = BoLamSach(CauHinh()).ghep(
        lam_sach(nap_du_lieu(mau / "bts")), lam_sach(nap_du_lieu(mau / "iem_mau.csv"))
    )
    goc = d.copy()
    ds = ve_bieu_do(d, tmp_path / "hinh")
    pd.testing.assert_frame_equal(d, goc)
    assert len(ds) >= 8
    ten_hinh = {p.stem for p in ds}
    assert {"insight_01_bat_loi", "insight_02_hien_tuong",
            "insight_03_nguong_thoi_tiet", "insight_04_thoi_gian",
            "insight_05_gio_khoi_hanh", "insight_06_hang_va_tuyen",
            "insight_08_muc_do_va_ngay"} <= ten_hinh
    assert set(ds) == set(tmp_path.rglob("*.png"))
    for p in ds:
        assert p.parent == tmp_path / "hinh"
        with Image.open(p) as im:
            assert im.format == "PNG"
            assert round(im.info["dpi"][0]) >= 150
            im.verify()


def test_ve_bieu_do_thieu_cot(tmp_path):
    with pytest.raises(ThieuCotError):
        ve_bieu_do(pd.DataFrame({"Origin": ["JFK"]}), tmp_path)


def test_ve_bieu_do_bang_rong(tmp_path):
    with pytest.raises(DuLieuError):
        ve_bieu_do(pd.DataFrame(), tmp_path)


def test_ve_bieu_do_doi_chieu_va_su_kien(tmp_path):
    """Có cả hai nhóm cùng lịch và một ngày mốc đủ mẫu để xuất hai hình mới."""
    mau = Path(__file__).parent / "du_lieu_mau"
    bo = BoLamSach(CauHinh())
    goc = bo.ghep(lam_sach(nap_du_lieu(mau / "bts")),
                  lam_sach(nap_du_lieu(mau / "iem_mau.csv")))
    cac_ngay = []
    for i, ngay in enumerate(pd.date_range("2023-01-01", periods=5)):
        d = pd.concat([goc.iloc[[0]]] * 120, ignore_index=True)
        d["FlightDate"] = ngay
        d["local_hour"] = 12
        d["scheduled_departure_utc"] = ngay.tz_localize("UTC") + pd.Timedelta(hours=17)
        d["weather_time_utc"] = d.scheduled_departure_utc - pd.Timedelta(minutes=10)
        d["Cancelled"] = 0
        d["DepDelayMinutes"] = 35 if i == 2 else 5
        d["Reporting_Airline"] = ["A", "B"] * 60
        d["p01i"], d["vsby"], d["sknt"] = 0.0, 10.0, 25.0 if i == 2 else 5.0
        cac_ngay.append(d)
    df = pd.concat(cac_ngay, ignore_index=True)
    ten = {p.stem for p in ve_bieu_do(df, tmp_path / "hinh")}
    assert "insight_09_doi_chieu_cung_lich" in ten
    assert "insight_10_quanh_dot_bat_loi" in ten
