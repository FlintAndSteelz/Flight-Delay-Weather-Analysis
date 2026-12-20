from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from flight_weather.lam_sach import tao_gio_khoi_hanh_utc, chuan_bi_phan_tich
from flight_weather.hop_nhat import ghep_bts_va_iem

def main():
    files = sorted((ROOT / "data/interim/jfk").glob("*.parquet"))
    iem_path = ROOT / "data/interim/iem_clean.parquet"

    if not files:
        raise FileNotFoundError("Không tìm thấy parquet JFK trong data/interim/jfk")
    if not iem_path.is_file():
        raise FileNotFoundError(f"Không tìm thấy IEM: {iem_path}")
    
    iem = pd.read_parquet(iem_path)
    output = ROOT / "data/processed/jfk_flights_weather.csv"
    output.parent.mkdir(parents=True, exist_ok=True)

    # Write to a temporary file and replace after every month succeeds.

    temporary = output.with_suffix(".tmp")

    total = unmatched = 0
    try:
        for i, file in enumerate(files):
            #chuyển giờ từ NY sang UTC
            bts = tao_gio_khoi_hanh_utc(pd.read_parquet(file))
            #merge iem và bts
            merged = ghep_bts_va_iem(bts, iem)
            total += len(merged)
            unmatched += int(merged["weather_time_utc"].isna().sum())
            result = chuan_bi_phan_tich(merged)
            #chuyển về csv
            result.to_csv(temporary, mode="w" if i == 0 else "a", header=(i == 0), index=False, encoding="utf-8")
            print(f"Đã xử lý {file.name}: {len(result)} dòng")
        temporary.replace(output)
        
    except Exception:
        temporary.unlink(missing_ok=True)
        raise

    print(f"Số chuyến: {total}; chưa ghép thời tiết: {unmatched}")
    print(f"Đã lưu: {output}")

if __name__ == "__main__":
    main()
