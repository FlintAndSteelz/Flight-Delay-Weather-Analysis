"""Đối chiếu các mẫu số, khóa ghép và ngưỡng phân tích."""

from pathlib import Path

import pandas as pd
import pytest
import yaml

from flight_weather import lam_sach, nap_du_lieu, tong_hop, tra_loi_cau_hoi
from flight_weather.cau_hinh import CauHinh
from flight_weather.lam_sach import BoLamSach
from flight_weather.lop_co_so import DuLieuError, ThieuCotError
from flight_weather.phan_tich import PhanTichJFK


@pytest.fixture
def bang_ghep():
    mau = Path(__file__).parent / "du_lieu_mau"
    return BoLamSach(CauHinh()).ghep(
        lam_sach(nap_du_lieu(mau / "bts")), lam_sach(nap_du_lieu(mau / "iem_mau.csv"))
    )


def test_tong_hop_theo_nam(bang_ghep):
    t = tong_hop(bang_ghep, ["Year"]).iloc[0]
    assert t.so_chuyen_lich == 4
    assert t.so_chuyen == t.co_du_lieu_tre == 3
    assert t.ty_le_cham_pct == pytest.approx(200 / 3)
    assert t.ty_le_huy_pct == 25
    assert t.phut_cham_tb == pytest.approx((4 + 25 + 55) / 3)


def test_tong_hop_thieu_cot(bang_ghep):
    with pytest.raises(ThieuCotError, match="SaiCot"):
        tong_hop(bang_ghep, ["SaiCot"])


def test_tong_hop_cot_toan_thieu(bang_ghep):
    bang_ghep["DepDelayMinutes"] = None
    t = tong_hop(bang_ghep, ["Year"])
    assert pd.isna(t.ty_le_cham_pct.iloc[0])


def test_tong_hop_dung_nguong():
    d = pd.DataFrame(
        {"hang": ["A"] * 4, "Cancelled": [0, 0, 0, 1], "DepDelayMinutes": [14, 15, None, 27]}
    )
    t = tong_hop(d, ["hang"]).iloc[0]
    assert t.ty_le_cham_pct == 50 and t.ty_le_huy_pct == 25


def test_tra_loi_cau_hoi_thong_thuong(bang_ghep):
    kq = tra_loi_cau_hoi(bang_ghep)
    assert kq["so_chuyen_cham"] == 2
    assert kq["so_chuyen_huy"] == 1
    assert kq["ty_le_cham_tham_chieu_pct"] == 50
    assert kq["ty_le_cham_bat_loi_pct"] == 100
    assert kq["ty_le_huy_bat_loi_pct"] == 50


def test_tra_loi_cau_hoi_bang_rong():
    with pytest.raises(DuLieuError):
        tra_loi_cau_hoi(pd.DataFrame())


def test_tra_loi_cau_hoi_khong_khop(bang_ghep):
    bang_ghep["mua_vet"] = pd.Series(pd.NA, index=bang_ghep.index, dtype="boolean")
    bang_ghep["weather_time_utc"] = pd.NaT
    kq = tra_loi_cau_hoi(bang_ghep)
    assert kq["so_chuyen_chua_ghep"] == 4
    assert kq["so_chuyen_du_so_do"] == 0
    assert "ty_le_cham_tham_chieu_pct" not in kq
    assert "ty_le_cham_kho_pct" not in kq


def test_tra_loi_cau_hoi_doi_nguong_yaml(bang_ghep, tmp_path):
    ch = yaml.safe_load(CauHinh().tep.read_text(encoding="utf-8"))
    ch["phan_tich"]["tre_phut"] = 30
    path = tmp_path / "khac.yaml"
    path.write_text(yaml.safe_dump(ch), encoding="utf-8")
    pt = PhanTichJFK(bang_ghep, CauHinh(path))
    assert pt.tra_loi()["so_chuyen_cham"] == 1
    t = pt.tao_bang()
    assert t["02_thoi_gian/nam"].so_chuyen_cham.sum() == 1
    assert t["08_nguyen_nhan_bts/co_cau"].ty_trong_phut_pct.sum() == pytest.approx(100)


def test_tra_loi_cau_hoi_toan_huy(bang_ghep):
    with pytest.raises(DuLieuError, match="DepDelayMinutes"):
        tra_loi_cau_hoi(bang_ghep.assign(Cancelled=1))


def test_hien_tuong_theo_thang_bao_toan_mau_so(bang_ghep):
    bang_ghep.loc[bang_ghep.index[0], "weather_time_utc"] = pd.NaT
    pt = PhanTichJFK(bang_ghep, CauHinh())
    t = pt.tao_bang()["03_thoi_tiet/hien_tuong_theo_thang"]
    assert t.so_chuyen_lich.sum() == len(bang_ghep)
    assert t.loc[t.hien_tuong.eq("Chưa ghép IEM"), "so_chuyen_lich"].sum() == 1
    assert (t.groupby("Month").ty_trong_chuyen_pct.sum() - 100).abs().max() < 1e-9


def test_hien_tuong_theo_thang_khong_tu_tao_thang(bang_ghep):
    pt = PhanTichJFK(bang_ghep, CauHinh())
    t = pt.tao_bang()["03_thoi_tiet/hien_tuong_theo_thang"]
    assert set(t.Month) == set(pd.to_datetime(bang_ghep.FlightDate).dt.month)


def test_bang_gop_giu_dung_mau_so(bang_ghep):
    pt = PhanTichJFK(bang_ghep, CauHinh())
    b = pt.tao_bang()
    nguong = b["03_thoi_tiet/nguong_thoi_tiet"]
    for yeu_to in nguong.yeu_to.unique():
        cot = "muc_" + yeu_to
        du = pt.df.loc[pt.df.khop & pt.df[cot].notna()]
        truc_tiep = pt.bo.tong_hop(du, [cot])
        muc = nguong.loc[nguong.yeu_to.eq(yeu_to)]
        assert list(muc.muc) == list(truc_tiep[cot])
        pd.testing.assert_frame_equal(muc[truc_tiep.columns[1:]].reset_index(drop=True),
                                      truc_tiep.iloc[:, 1:])

    thang = b["02_thoi_gian/nam_thang"]
    assert (thang.da_ghep + thang.chua_ghep).equals(thang.so_chuyen_lich)
    assert thang.du_ba_so_do.sum() == pt.df.du_so_do.sum()
    assert b["03_thoi_tiet/hien_tuong"].so_chuyen_co_taxi.sum() == (
        pt.df.khop & pt.df.khong_huy & pt.df.TaxiOut.notna()
    ).sum()

    cung_hang = PhanTichJFK(bang_ghep.assign(Reporting_Airline="A"), CauHinh())
    hang = cung_hang.tao_bang()["05_hang_bay/tong_hop"].iloc[0]
    assert hang.so_chuyen_lich == len(bang_ghep)
    assert pd.isna(hang.chenh_cung_lich_diem_pct)
