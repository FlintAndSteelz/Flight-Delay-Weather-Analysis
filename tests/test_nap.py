
from pathlib import Path
import zipfile

import pandas as pd

from src.flight_weather.nap import (
    NguonBTS,
    NguonThoiTiet,
    nap_du_lieu
)


def test_doc_nhieu_file_bts(tmp_path: Path) -> None: 
    """Kiểm tra đọc và ghép nhiều file ZIP BTS."""

    # Tạo hai file ZIP mẫu
    for ten_file, noi_dung in [
        ("2023_01.zip", "flight,delay\nAA101,10\n"),
        ("2023_02.zip", "flight,delay\nAA102,20\n")
    ]:
        with zipfile.ZipFile(
            tmp_path / ten_file, "w"
        ) as archive:
            archive.writestr(
                "data.csv",
                noi_dung
            )

    # Đọc dữ liệu BTS
    nguon = NguonBTS(tmp_path)
    df = nguon.doc_du_lieu()

    assert len(df) == 2
    assert list(df.columns) == ["flight", "delay"] #assert cho dừng ngay nếu test fail 
    assert df["flight"].tolist() == ["AA101", "AA102"]


def test_doc_du_lieu_weather(tmp_path: Path) -> None:
    """Kiểm tra đọc file CSV thời tiết."""

    file_path = tmp_path / "weather.csv"

    file_path.write_text(
        "station,temp\nJFK,25\nJFK,27\n",
        encoding="utf-8"
    )

    nguon = NguonThoiTiet(file_path)
    df = nguon.doc_du_lieu()

    assert len(df) == 2
    assert list(df.columns) == ["station", "temp"]


def test_nap_du_lieu(tmp_path: Path) -> None:
    """Kiểm tra hàm nạp đồng thời dữ liệu BTS và weather."""

    # Tạo thư mục BTS
    bts_dir = tmp_path / "bts"
    bts_dir.mkdir()

    with zipfile.ZipFile(
        bts_dir / "2023_01.zip", "w"
    ) as archive:
        archive.writestr(
            "data.csv",
            "flight,delay\nAA101,10\n"
        )

    # Tạo file weather
    weather_file = tmp_path / "weather.csv"

    weather_file.write_text(
        "station,temp\nJFK,25\n",
        encoding="utf-8"
    )

    # Gọi hàm nạp dữ liệu
    df_bts, df_weather = nap_du_lieu(
        bts_dir,
        weather_file
    )

    assert isinstance(df_bts, pd.DataFrame)
    assert isinstance(df_weather, pd.DataFrame)

    assert len(df_bts) == 1
    assert len(df_weather) == 1
