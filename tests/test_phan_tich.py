import sys
from pathlib import Path
import pandas as pd
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from flight_weather.phan_tich import dem_chuyen_theo_nam

def test_dem_chuyen_theo_nam():
    df = pd.DataFrame({
        "Year": [2023, 2023, 2023],
        "Cancelled": [0, 0, 1],
        "DepDel15": [0, 1, None],
        "DepDelayMinutes": [0, 20, None],
    })
    result = dem_chuyen_theo_nam(df)
    nam_2023 = result.iloc[0]

    assert nam_2023["so_chuyen"] == 2
    assert nam_2023["so_chuyen_cham"] == 1
    assert nam_2023["ty_le_cham_pct"] == 50

    # Tỷ lệ quan sát phải nằm trong khoảng tin cậy
    assert nam_2023["ci95_duoi"] <= 50 <= nam_2023["ci95_tren"]
