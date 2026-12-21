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
    assert len(ds) >= 6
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
