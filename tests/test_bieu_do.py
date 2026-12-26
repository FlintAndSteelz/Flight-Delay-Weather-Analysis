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
    thu_muc = tmp_path / "hinh"
    thu_muc.mkdir()
    for ten in ("insight_09_doi_chieu_cung_lich.png", "insight_10_quanh_dot_bat_loi.png"):
        (thu_muc / ten).touch()
    ds = ve_bieu_do(d, thu_muc)
    pd.testing.assert_frame_equal(d, goc)
    ten_hinh = {p.stem for p in ds}
    assert ten_hinh - {"insight_07_nguyen_nhan"} == {
        "insight_01_bat_loi", "insight_02_hien_tuong", "insight_03_nguong_thoi_tiet",
        "insight_04_thoi_gian", "insight_05_gio_khoi_hanh", "insight_06_hang_va_tuyen",
        "insight_08_muc_do_va_ngay",
    }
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
