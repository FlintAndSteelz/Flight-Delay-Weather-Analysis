import zipfile
from pathlib import Path
import pandas as pd

base = Path("tests/du_lieu_mau")
bts_dir = base / "bts"
bts_dir.mkdir(parents=True, exist_ok=True)

# 1. Tao du lieu BTS mau (5 dong, 1 dong trung -> sau khi lam sach con 4 dong)
df_bts = pd.DataFrame([
    {
        "Year": 2025, "Month": 1, "FlightDate": "2025-01-10",
        "Reporting_Airline": "DL", "Origin": "JFK", "Dest": "ATL",
        "CRSDepTime": 815, "DepDelay": 4.0, "DepDelayMinutes": 4.0,
        "Cancelled": 0, "TaxiOut": 14.0, "Distance": 760.0,
        "LateAircraftDelay": 0.0, "CarrierDelay": 0.0,
        "NASDelay": 0.0, "WeatherDelay": 0.0, "SecurityDelay": 0.0,
    },
    # Dong trung lap de test_thong_ke_lam_sach_bat_bien kiem tra ban_ghi_trung == 1
    {
        "Year": 2025, "Month": 1, "FlightDate": "2025-01-10",
        "Reporting_Airline": "DL", "Origin": "JFK", "Dest": "ATL",
        "CRSDepTime": 815, "DepDelay": 4.0, "DepDelayMinutes": 4.0,
        "Cancelled": 0, "TaxiOut": 14.0, "Distance": 760.0,
        "LateAircraftDelay": 0.0, "CarrierDelay": 0.0,
        "NASDelay": 0.0, "WeatherDelay": 0.0, "SecurityDelay": 0.0,
    },
    {
        "Year": 2025, "Month": 1, "FlightDate": "2025-01-10",
        "Reporting_Airline": "B6", "Origin": "JFK", "Dest": "BOS",
        "CRSDepTime": 930, "DepDelay": 25.0, "DepDelayMinutes": 25.0,
        "Cancelled": 0, "TaxiOut": 22.0, "Distance": 187.0,
        "LateAircraftDelay": 15.0, "CarrierDelay": 10.0,
        "NASDelay": 0.0, "WeatherDelay": 0.0, "SecurityDelay": 0.0,
    },
    {
        "Year": 2025, "Month": 1, "FlightDate": "2025-01-10",
        "Reporting_Airline": "AA", "Origin": "JFK", "Dest": "MIA",
        "CRSDepTime": 1045, "DepDelay": 55.0, "DepDelayMinutes": 55.0,
        "Cancelled": 0, "TaxiOut": 38.0, "Distance": 1089.0,
        "LateAircraftDelay": 0.0, "CarrierDelay": 0.0,
        "NASDelay": 20.0, "WeatherDelay": 35.0, "SecurityDelay": 0.0,
    },
    {
        "Year": 2025, "Month": 1, "FlightDate": "2025-01-10",
        "Reporting_Airline": "B6", "Origin": "JFK", "Dest": "ORD",
        "CRSDepTime": 1050, "DepDelay": 0.0, "DepDelayMinutes": 0.0,
        "Cancelled": 1, "TaxiOut": None, "Distance": 740.0,
        "LateAircraftDelay": 0.0, "CarrierDelay": 0.0,
        "NASDelay": 0.0, "WeatherDelay": 0.0, "SecurityDelay": 0.0,
    },
])

zip_path = bts_dir / "bts_mau_2025_01.zip"
with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
    z.writestr("bts_mau_2025_01.csv", df_bts.to_csv(index=False))

# 2. Tao du lieu thoi tiet IEM mau (dung 3 dong, co 'M' de test gia tri thieu)
df_iem = pd.DataFrame([
    {
        "station": "JFK", "valid": "2025-01-10 13:00", "tmpf": "38", "dwpf": "28",
        "relh": "67", "sknt": "8", "gust": "M", "alti": "30.18", "vsby": "10",
        "p01i": "0.00", "wxcodes": "M", "metar": "KJFK 101300Z 29008KT 10SM CLR",
    },
    {
        "station": "JFK", "valid": "2025-01-10 14:00", "tmpf": "M", "dwpf": "31",
        "relh": "74", "sknt": "14", "gust": "20", "alti": "30.08", "vsby": "6",
        "p01i": "0.05", "wxcodes": "RA", "metar": "KJFK 101400Z 28014G20KT 6SM -RA",
    },
    {
        "station": "JFK", "valid": "2025-01-10 15:00", "tmpf": "36", "dwpf": "35",
        "relh": "96", "sknt": "22", "gust": "32", "alti": "29.82", "vsby": "1.5",
        "p01i": "0.30", "wxcodes": "+RA TS", "metar": "KJFK 101500Z 27022G32KT 1 1/2SM +TSRA",
    },
])
df_iem.to_csv(base / "iem_mau.csv", index=False)

print("Da tao xong tests/du_lieu_mau/!")