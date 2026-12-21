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
