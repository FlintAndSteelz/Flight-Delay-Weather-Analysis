"""Kiểm tra ZIP, CSV, cấu hình và giao diện gói."""

import shutil
from pathlib import Path
from zipfile import ZipFile

import pytest
import yaml

import flight_weather
from flight_weather import nap_du_lieu
from flight_weather.cau_hinh import CauHinh
from flight_weather.lop_co_so import CauHinhError, TepDuLieuError, ThieuCotError

MAU = Path(__file__).parent / "du_lieu_mau"


def test_nap_du_lieu_bts_va_iem():
    assert len(nap_du_lieu(MAU / "bts")) == 5
    assert len(nap_du_lieu(MAU / "iem_mau.csv")) == 3


def test_nap_du_lieu_nhieu_zip(tmp_path):
    for ten in ("a.zip", "b.zip"):
        shutil.copyfile(next((MAU / "bts").glob("*.zip")), tmp_path / ten)
    assert len(nap_du_lieu(tmp_path)) == 10


def test_nap_du_lieu_thieu_cot(tmp_path):
    with ZipFile(tmp_path / "loi.zip", "w") as z:
        z.writestr("x.csv", "Origin,Dest\nJFK,BOS\n")
    with pytest.raises(ThieuCotError, match="FlightDate"):
        nap_du_lieu(tmp_path)


def test_nap_du_lieu_tep_rong(tmp_path):
    p = tmp_path / "rong.csv"
    p.touch()
    with pytest.raises(TepDuLieuError, match="rong.csv"):
        nap_du_lieu(p)


def test_nap_du_lieu_khong_ton_tai(tmp_path):
    with pytest.raises(TepDuLieuError):
        nap_du_lieu(tmp_path / "khong.csv")


def test_nap_du_lieu_zip_hong(tmp_path):
    p = tmp_path / "hong.zip"
    p.write_bytes(b"bad")
    with pytest.raises(TepDuLieuError):
        nap_du_lieu(p)


def test_cau_hinh_chan_ghi_vao_nguon(tmp_path):
    ch = yaml.safe_load(CauHinh().tep.read_text(encoding="utf-8"))
    ch["duong_dan"]["hop_nhat"] = ch["duong_dan"]["iem"]
    p = tmp_path / "loi.yaml"
    p.write_text(yaml.safe_dump(ch), encoding="utf-8")
    with pytest.raises(CauHinhError, match="hop_nhat"):
        CauHinh(p)


def test_nap_du_lieu_giao_dien():
    assert flight_weather.__all__ == [
        "nap_du_lieu",
        "lam_sach",
        "thong_ke_lam_sach",
        "tong_hop",
        "tra_loi_cau_hoi",
        "ve_bieu_do",
    ]


def test_nap_du_lieu_quy_trinh_doc_lap(tmp_path):
    """Chạy từng bước bằng cấu hình riêng, không cần dữ liệu thật."""
    import json
    import subprocess
    import sys

    goc = MAU.parents[1]
    shutil.copytree(goc / "src", tmp_path / "src")
    shutil.copytree(MAU, tmp_path / "mau")
    shutil.copyfile(goc / "chay.py", tmp_path / "chay.py")
    ch = yaml.safe_load(CauHinh().tep.read_text(encoding="utf-8"))
    ch["duong_dan"].update(bts="mau/bts", iem="mau/iem_mau.csv")
    ch["phan_tich"]["tre_phut"] = 30
    (tmp_path / "mau.yaml").write_text(yaml.safe_dump(ch, sort_keys=False), encoding="utf-8")
    cmd = [sys.executable, "-X", "utf8", "chay.py", "--cau-hinh", "mau.yaml", "--giai-doan"]
    for buoc in ("nap", "lam-sach", "phan-tich", "bieu-do"):
        p = subprocess.run([*cmd, buoc], capture_output=True, cwd=tmp_path, encoding="utf-8")
        assert p.returncode == 0, p.stderr
        assert p.stdout.splitlines() == [f"[xong] {buoc}"]
        if buoc == "phan-tich":
            import pandas as pd

            thu_muc = tmp_path / ch["duong_dan"]["bang"]
            muc_luc = thu_muc / "MUC_LUC.csv"
            cu = thu_muc / "03_thoi_tiet" / "luong_mua.csv"
            rieng = cu.with_name("ghi_chu_rieng.csv")
            cu.touch()
            rieng.touch()
            ds = pd.read_csv(muc_luc)
            ds.loc[len(ds)] = [cu.relative_to(thu_muc).as_posix(), "Bảng cũ", 0]
            ds.to_csv(muc_luc, index=False, encoding="utf-8-sig")
    assert not cu.exists() and rieng.exists()
    thong_tin = json.loads((tmp_path / ch["duong_dan"]["tom_tat"]).read_text(encoding="utf-8"))
    assert thong_tin["so_dong_tho"] == 5 and thong_tin["so_dong_sach"] == 4
    assert thong_tin["ket_qua"]["so_chuyen_cham"] == 1
    assert all((tmp_path / p).is_file() for p in thong_tin["bang"] + thong_tin["hinh"])
    loi = subprocess.run([*cmd, "sai"], capture_output=True, cwd=tmp_path, encoding="utf-8")
    assert loi.returncode != 0 and "Traceback" not in loi.stderr
