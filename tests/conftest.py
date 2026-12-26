"""Nap du lieu mau tu tests/du_lieu_mau/ phuc vu kiem thu tu dong pytest."""
import sys
from pathlib import Path
import pandas as pd
import pytest

# BAT BUOC: Them thu muc src vao sys.path TRUOC khi import flight_weather
THU_MUC_GOC = Path(__file__).resolve().parents[1]
DUONG_DAN_SRC = THU_MUC_GOC / "src"
if str(DUONG_DAN_SRC) not in sys.path:
    sys.path.insert(0, str(DUONG_DAN_SRC))

from flight_weather import nap_du_lieu  # noqa: E402

THU_MUC_DU_LIEU_MAU = Path(__file__).resolve().parent / "du_lieu_mau"


@pytest.fixture
def nguon_du_lieu_tho() -> tuple[Path, Path]:
    """Tra ve duong dan thu muc BTS mau va tep CSV thoi tiet IEM mau."""
    return THU_MUC_DU_LIEU_MAU / "bts", THU_MUC_DU_LIEU_MAU / "iem_mau.csv"


@pytest.fixture
def df_chuyen_bay_mau(nguon_du_lieu_tho: tuple[Path, Path]) -> pd.DataFrame:
    """Bang du lieu chuyen bay mau da loc san bay JFK (2023-2025)."""
    thu_muc_bts, _ = nguon_du_lieu_tho
    return nap_du_lieu(thu_muc_bts, nam_bat_dau=2023, nam_ket_thuc=2025)


@pytest.fixture
def df_thoi_tiet_mau(nguon_du_lieu_tho: tuple[Path, Path]) -> pd.DataFrame:
    """Bang du lieu quan trac thoi tiet IEM mau (2023-2025)."""
    _, tep_iem = nguon_du_lieu_tho
    return nap_du_lieu(tep_iem, nam_bat_dau=2023, nam_ket_thuc=2025)