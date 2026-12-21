"""Ca biên và bất biến trên dữ liệu nhỏ, không phụ thuộc data/."""

from pathlib import Path

import pandas as pd
import pytest

from flight_weather import lam_sach, nap_du_lieu, thong_ke_lam_sach
from flight_weather.cau_hinh import CauHinh
from flight_weather.lam_sach import BoLamSach
from flight_weather.lop_co_so import DuLieuError, ThieuCotError

MAU = Path(__file__).parent / "du_lieu_mau"


def test_lam_sach_loc_chuyen_khoi_hanh():
    tho = pd.read_csv(MAU / "bts_bat_bien.csv")
    goc = tho.copy(deep=True)
    sau = lam_sach(tho)
    assert sau.DepDelay.tolist() == [-5, 15]
    assert sau.DepDelayMinutes.tolist() == [0, 15]
    assert sau.scheduled_departure_utc.iloc[0] == pd.Timestamp("2025-01-02 05:00Z")
    pd.testing.assert_frame_equal(tho, goc)
    pd.testing.assert_frame_equal(lam_sach(tho), sau)


def test_lam_sach_bang_rong():
    with pytest.raises(DuLieuError):
        lam_sach(pd.DataFrame())


def test_lam_sach_thieu_cot():
    with pytest.raises(ThieuCotError, match="CRSDepTime"):
        lam_sach(pd.DataFrame({"Origin": ["JFK"]}))


def test_lam_sach_cot_khoa_toan_gia_tri_thieu():
    tho = nap_du_lieu(MAU / "bts")
    tho["Origin"] = pd.NA
    with pytest.raises(DuLieuError, match="Origin"):
        lam_sach(tho)


def test_lam_sach_khong_dien_mua_thieu():
    tho = nap_du_lieu(MAU / "iem_mau.csv")
    tho["p01i"] = "M"
    assert lam_sach(tho).p01i.isna().all()


def test_lam_sach_mua_vet_va_ma_metar():
    tho = nap_du_lieu(MAU / "iem_mau.csv")
    tho["wxcodes"] = "#NAME?"
    tho["p01i"] = ["T", "0.05", "M"]
    tho.loc[0, "metar"] += " RMK TSRA"
    sau = lam_sach(tho)
    assert sau.hien_tuong.tolist() == ["Không ghi nhận hiện tượng", "Mưa", "Dông"]
    assert sau.mua_vet.tolist() == [True, False, False]
    assert pd.isna(sau.p01i.iloc[0])


def test_lam_sach_mui_gio_mua_he():
    tho = nap_du_lieu(MAU / "bts").iloc[:1].copy()
    tho["FlightDate"] = "2025-07-10"
    assert lam_sach(tho).scheduled_departure_utc.iloc[0] == pd.Timestamp("2025-07-10 12:15Z")


def test_thong_ke_lam_sach_bat_bien():
    tho = pd.read_csv(MAU / "bts_bat_bien.csv")
    dem = thong_ke_lam_sach(tho, lam_sach(tho))
    # KJFK, một dòng lặp, một DepDelay sai và một Dest trống.
    assert dem == {
        "gia_tri_thieu": 1,
        "ban_ghi_trung": 1,
        "kieu_sai": 1,
        "danh_muc_chuan_hoa": 1,
    }
    assert all(type(n) is int for n in dem.values())


def test_thong_ke_lam_sach_khong_co_dau_vet():
    with pytest.raises(DuLieuError):
        thong_ke_lam_sach(pd.DataFrame(), pd.DataFrame())


def test_lam_sach_ghep_dung_tram_khong_nhin_tuong_lai():
    bts = lam_sach(nap_du_lieu(MAU / "bts"))
    iem = lam_sach(nap_du_lieu(MAU / "iem_mau.csv"))
    iem.loc[1, "station"] = "LGA"
    bo = BoLamSach(CauHinh())
    kq = bo.ghep(bts, iem)
    assert len(kq) == len(bts) == 4
    assert kq.weather_age_min.iloc[0] == 15
    assert pd.isna(kq.weather_time_utc.iloc[1])
    assert kq.Cancelled.sum() == 1
    assert kq.weather_age_min.dropna().between(0, 60).all()
    with pytest.raises(DuLieuError, match="trùng"):
        bo.ghep(bts, pd.concat([iem, iem]))


def test_lam_sach_trung_iem_va_bien_60_phut():
    tho = nap_du_lieu(MAU / "iem_mau.csv")
    x = tho.iloc[[0]].copy()
    x["sknt"] = "M"
    iem = lam_sach(pd.concat([x, tho]))
    assert len(iem) == 3 and iem.sknt.iloc[0] == 8
    bts = lam_sach(nap_du_lieu(MAU / "bts"))
    bts.loc[0, "scheduled_departure_utc"] = pd.Timestamp("2025-01-10 14:00Z")
    kq = BoLamSach(CauHinh()).ghep(bts, iem.iloc[:1])
    assert kq.weather_age_min.iloc[0] == 60
