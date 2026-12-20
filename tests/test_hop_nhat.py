import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from flight_weather.hop_nhat import ghep_bts_va_iem


def test_ghep_bts_iem():
    df_bts = pd.DataFrame({
        "scheduled_departure_utc": pd.to_datetime(
            ["2023-01-01 10:30", "2023-01-01 12:00"],
            utc=True
        ),
        "Cancelled": [0, 1]
    })

    df_iem = pd.DataFrame({
        "weather_time_utc": pd.to_datetime(
            ["2023-01-01 10:20", "2023-01-01 10:40"],
            utc=True
        ),
        "tmpf": [50, 55]
    })

    result = ghep_bts_va_iem(df_bts, df_iem)

    # Chuyến 10:30 ghép với quan trắc 10:20
    assert result["tmpf"].iloc[0] == 50
    assert result["weather_age_min"].iloc[0] == 10

    # Chuyến bị hủy vẫn được giữ, nhưng không tìm được thời tiết trong 60 phút
    assert len(result) == 2
    assert result["Cancelled"].iloc[1] == 1
    assert pd.isna(result["weather_time_utc"].iloc[1])