"""Phân tích khởi hành, nguyên nhân trễ khi đến và thời tiết tại JFK."""

from __future__ import annotations

import argparse
import re
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

from . import bieu_do as ve

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "processed"
OUTPUT_DIR = ROOT / "ket_qua"


def thu_muc(chuong, output):
    bang = output / "bang" / f"chuong_{chuong}"
    hinh = output / "hinh" / f"chuong_{chuong}"
    for folder in (bang, hinh):
        folder.mkdir(parents=True, exist_ok=True)
    return bang, hinh


def chuong1(data=DATA, output=OUTPUT_DIR):
    """Thống kê thời điểm và mức trễ khởi hành."""
    out, hinh = thu_muc(1, output)

    def export(name, table):
        table.to_csv(out / (name + ".csv"), encoding="utf-8-sig", float_format="%.5f")
        return hinh / (name + ".png")

    out.mkdir(exist_ok=True, parents=True)
    cols = ["Origin", "FlightDate", "Cancelled", "DepDelayMinutes", "thoi_diem_khoi_hanh_du_kien"]
    raw = pd.read_csv(data / "bts_sach.csv", usecols=cols)
    dates = pd.to_datetime(raw.FlightDate)
    raw = raw[raw.Origin.eq("JFK") & dates.dt.year.between(2023, 2025)]
    d = raw[raw.Cancelled.eq(0) & raw.DepDelayMinutes.ge(0)].copy()
    day = pd.to_datetime(d.FlightDate)
    hour = pd.to_datetime(d.thoi_diem_khoi_hanh_du_kien).dt.hour
    d["nam"], d["thang"], d["ky"] = day.dt.year, day.dt.month, day.dt.strftime("%Y-%m")
    d["mua"] = pd.Categorical(
        (day.dt.month % 12 // 3).map({0: "Đông", 1: "Xuân", 2: "Hạ", 3: "Thu"}),
        ["Xuân", "Hạ", "Thu", "Đông"],
    )
    week = ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "Chủ nhật"]
    d["thu"] = pd.Categorical(day.dt.day_of_week.map(dict(enumerate(week))), week)
    d["gio"] = hour
    d["ngay"] = day.dt.strftime("%Y-%m-%d")
    d["tre"] = d.DepDelayMinutes.ge(15)
    d["tre60"] = d.DepDelayMinutes.ge(60)
    d["phut_tre"] = d.DepDelayMinutes.where(d.tre)
    d["khung"] = pd.cut(
        hour,
        [0, 5, 9, 12, 15, 18, 21, 24],
        right=False,
        labels=["00–05", "05–09", "09–12", "12–15", "15–18", "18–21", "21–24"],
    )

    def stats(key):
        groups = d.groupby(key, observed=True)
        t = groups.agg(
            n=("tre", "size"),
            tre=("tre", "sum"),
            tre60=("tre60", "sum"),
            tb_phut=("DepDelayMinutes", "mean"),
            tb_khi_tre=("phut_tre", "mean"),
            tong_phut=("DepDelayMinutes", "sum"),
        )
        t["p90"] = groups.DepDelayMinutes.quantile(0.9)
        t["pct"] = 100 * t.tre / t.n
        t["pct_60"] = 100 * t.tre60 / t.n
        return t

    N = len(d)
    d["muc"] = pd.cut(
        d.DepDelayMinutes,
        [0, 15, 30, 60, 120, 180, np.inf],
        right=False,
        labels=["0–14", "15–29", "30–59", "60–119", "120–179", "≥180"],
    )
    s = stats("muc")
    s["pct_chuyen"] = 100 * s.n / N
    s["pct_phut"] = 100 * s.tong_phut / s.tong_phut.sum()
    s["tong_ke_hoach"] = len(raw)
    s["so_huy"] = raw.Cancelled.eq(1).sum()
    ve.muc_do(s, export("01_muc_do", s))
    for i, (key, title) in enumerate(
        [
            ("nam", "Năm"),
            ("ky", "36 tháng"),
            ("thang", "Tháng trong năm"),
            ("mua", "Mùa"),
            ("thu", "Ngày trong tuần"),
            ("khung", "Khung giờ"),
            ("gio", "Giờ dự kiến"),
            ("ngay", "Ngày có tỷ lệ trễ cao"),
        ],
        2,
    ):
        t = stats(key)
        ve.thoi_gian(key, title, t, export(f"{i:02}_{key}", t))
    for i, (row, col, title) in enumerate(
        [
            ("nam", "thang", "Tháng cao điểm từng năm"),
            ("nam", "khung", "Khung giờ cao điểm từng năm"),
            ("thu", "khung", "Ngày trong tuần và khung giờ"),
        ],
        10,
    ):
        t = stats([row, col])
        ve.ma_tran(title, t, export(f"{i}_{row}_{col}", t))


def chuong2(data=DATA, output=OUTPUT_DIR):
    """Phân bổ phút trễ BTS và tính tương quan giữa các nguyên nhân."""
    out, hinh = thu_muc(2, output)

    def export(name, table):
        table.to_csv(out / (name + ".csv"), encoding="utf-8-sig", float_format="%.6f")

    C = ["CarrierDelay", "LateAircraftDelay", "NASDelay", "WeatherDelay", "SecurityDelay"]
    cols = [
        "Origin",
        "FlightDate",
        "Cancelled",
        "Diverted",
        "ArrDelay",
        "DepDelayMinutes",
        "thoi_diem_khoi_hanh_du_kien",
    ]
    d = pd.read_csv(data / "bts_sach.csv", usecols=cols + C)
    d["day"] = pd.to_datetime(d.FlightDate)
    d = d[
        d.Origin.eq("JFK")
        & d.day.dt.year.between(2023, 2025)
        & d.Cancelled.eq(0)
        & d.Diverted.eq(0)
        & d.ArrDelay.notna()
    ].copy()
    late = d.ArrDelay.ge(15)
    ok = late & d[C].notna().all(axis=1) & d[C].ge(0).all(axis=1) & d[C].sum(axis=1).eq(d.ArrDelay)
    x = d.loc[ok, C]
    flags = x.gt(0).astype(int)
    if x.empty:
        raise ValueError("No complete delay records")
    d = d[~late | ok].copy()
    d.loc[d.ArrDelay.lt(15), C] = 0
    daily = d.groupby("day")[C].mean()
    daily.assign(n=d.groupby("day").size()).to_csv(out / "du_lieu_ngay.csv", float_format="%.6f")

    def rho(t):
        return t.rank().corr()

    def metrics(a):
        f = a.gt(0).astype(int)
        n = f.T @ f
        p = f.corr()
        s = rho(a)
        joint = pd.DataFrame(np.nan, index=C, columns=C)
        records = []
        for i, j in combinations(C, 2):
            b = a.loc[(a[i] > 0) & (a[j] > 0), [i, j]]
            r = rho(b).iloc[0, 1] if len(b) >= 2 else np.nan
            if len(b) >= 30:
                joint.loc[i, j] = joint.loc[j, i] = r
            exp = f[i].sum() * f[j].mean()
            records.append(
                [
                    i,
                    j,
                    len(a),
                    n.loc[i, j],
                    exp,
                    len(b) / exp if exp else np.nan,
                    p.loc[i, j],
                    s.loc[i, j],
                    r if len(b) >= 30 else np.nan,
                ]
            )
        return (
            n,
            p,
            s,
            joint,
            pd.DataFrame(
                records,
                columns=[
                    "A",
                    "B",
                    "n",
                    "cung_co",
                    "ky_vong_doc_lap",
                    "ty_so",
                    "phi",
                    "rho_phut",
                    "rho_khi_cung_co",
                ],
            ),
        )

    n, phi, minutes, joint, pairs = metrics(x)
    dr = rho(daily[C])
    periods = []
    for year in [2023, 2024, 2025]:
        a = x.loc[d.loc[x.index, "day"].dt.year.eq(year)]
        b = metrics(a)[-1]
        r = rho(daily.loc[daily.index.year == year, C])
        b["rho_ngay"] = [r.loc[i, j] for i, j in combinations(C, 2)]
        periods.append(b.assign(nam=year))
    yearly = pd.concat(periods, ignore_index=True)
    summary = pd.DataFrame({"so_chuyen": flags.sum(), "phut": x.sum()})
    summary["pct_phut"] = 100 * summary.phut / summary.phut.sum()
    summary["tb_khi_co"] = summary.phut / summary.so_chuyen
    matrices = {
        "02_cung_xuat_hien": n,
        "03_phi": phi,
        "04_phut": minutes,
        "05_cung_duong": joint,
        "06_ngay": dr,
    }
    export("01_ty_trong", summary)
    for name, matrix in matrices.items():
        export(name, matrix.rename_axis("nguyen_nhan"))
    export("07_cap", pairs)
    export("08_nam", yearly)
    ve.nguyen_nhan(hinh, summary, matrices, pairs, yearly)
    h = pd.to_datetime(d.thoi_diem_khoi_hanh_du_kien).dt.hour
    for file, title, u, v, first, second in [
        (
            "09_gio",
            "09 · So sánh buổi tối và buổi sáng",
            h.between(18, 20),
            h.between(5, 8),
            "18–21h",
            "05–09h",
        ),
        (
            "10_thang",
            "10 · Tháng 7 khác các tháng còn lại ra sao?",
            d.day.dt.month.eq(7),
            d.day.dt.month.ne(7),
            "Tháng 7",
            "11 tháng khác",
        ),
    ]:
        t = pd.DataFrame({first: d.loc[u, C].mean(), second: d.loc[v, C].mean()})
        t["chenh_phut"] = t[first] - t[second]
        t["n_1"], t["n_2"] = u.sum(), v.sum()
        export(file, t)
        ve.so_sanh(t, title, hinh / (file + ".png"))


# Chương 3. Ghép đối chứng theo hãng, tháng-năm và giờ dự kiến.
ALIASES = {
    "flight_date": ["FlightDate", "flight_date", "date", "flightdate"],
    "airline": ["Reporting_Airline", "OP_UNIQUE_CARRIER", "airline", "carrier"],
    "scheduled_time": [
        "CRSDepTime",
        "scheduled_dep_time",
        "scheduled_departure_time",
        "crs_dep_time",
    ],
    "delay_minutes": ["DepDelayMinutes", "dep_delay_minutes", "departure_delay_minutes"],
    "delay_raw": ["DepDelay", "dep_delay", "departure_delay"],
    "delay15_flag": ["DepDel15", "dep_del15", "delay_15_flag"],
    "cancelled": ["Cancelled", "canceled", "cancelled", "cancellation_flag"],
    "destination": ["Dest", "destination", "dest_airport"],
    "weather_codes": [
        "wxcodes",
        "wx_codes",
        "weather_codes",
        "present_weather",
        "weather",
        "weather_condition",
    ],
    "visibility": ["vsby", "visibility", "visibility_miles", "vis_miles"],
    "precip_inches": ["p01i", "precipitation", "precip_in", "precip_inches", "hourly_precip"],
    "wind_knots": ["sknt", "wind_speed_kt", "wind_speed_kts", "wind_knots"],
    "gust_knots": ["gust", "wind_gust_kt", "wind_gust_kts", "gust_knots"],
    "temperature_f": ["tmpf", "temp_f", "temperature_f"],
    "temperature_c": ["tmpc", "temp_c", "temperature_c"],
}


def normalize_name(value: object) -> str:
    return re.sub(r"[^a-z0-9]", "", str(value).lower())


def resolve_column(frame: pd.DataFrame, key: str) -> str | None:
    by_normalized_name = {normalize_name(column): column for column in frame.columns}
    for alias in ALIASES[key]:
        found = by_normalized_name.get(normalize_name(alias))
        if found is not None:
            return found
    return None


def load_table(path: Path) -> pd.DataFrame:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(path, low_memory=False)
    if suffix in {".parquet", ".pq"}:
        return pd.read_parquet(path)
    raise ValueError("Đầu vào cần là tệp .csv hoặc .parquet")


def numeric_series(series: pd.Series) -> pd.Series:
    cleaned = series.astype("string").str.replace(",", ".", regex=False)
    cleaned = cleaned.str.replace(r"[^0-9.+-]", "", regex=True)
    return pd.to_numeric(cleaned, errors="coerce")


def scheduled_hour(series: pd.Series) -> pd.Series:
    """Đổi CRSDepTime dạng 5, 0500, 1230 hoặc chuỗi HH:MM thành giờ."""
    as_text = series.astype("string").str.strip()
    has_colon = as_text.str.contains(":", na=False)
    hour = pd.Series(np.nan, index=series.index, dtype="float64")
    if has_colon.any():
        hour.loc[has_colon] = pd.to_numeric(
            as_text.loc[has_colon].str.split(":").str[0], errors="coerce"
        )
    numeric = pd.to_numeric(as_text.loc[~has_colon], errors="coerce")
    numeric = numeric.round().astype("Int64")
    hour.loc[numeric.index] = (numeric // 100).astype("float64")
    hour = hour.where(hour.between(0, 23))
    return hour


def bool_series(series: pd.Series) -> pd.Series:
    numeric = pd.to_numeric(series, errors="coerce")
    textual = series.astype("string").str.strip().str.lower()
    return numeric.eq(1) | textual.isin(["true", "yes", "y", "cancelled", "canceled"])


def make_analysis_frame(
    raw: pd.DataFrame, args: argparse.Namespace
) -> tuple[pd.DataFrame, list[str]]:
    columns = {key: resolve_column(raw, key) for key in ALIASES}
    required = ["flight_date", "airline", "scheduled_time"]
    missing = [key for key in required if columns[key] is None]
    if columns["delay_minutes"] is None and columns["delay_raw"] is None:
        missing.append("DepDelayMinutes (hoặc DepDelay để tính cả tỷ lệ và mức độ trễ)")
    if missing:
        raise ValueError(
            "Thiếu cột bắt buộc: "
            + ", ".join(missing)
            + ". Hãy kiểm tra bảng đã ghép BTS với thời tiết."
        )

    frame = pd.DataFrame(index=raw.index)
    frame["date"] = pd.to_datetime(raw[columns["flight_date"]], errors="coerce")
    frame["airline"] = raw[columns["airline"]].astype("string").str.strip().fillna("UNKNOWN")
    frame["hour"] = scheduled_hour(raw[columns["scheduled_time"]])

    if columns["delay_minutes"]:
        frame["delay_min"] = numeric_series(raw[columns["delay_minutes"]]).clip(lower=0)
    elif columns["delay_raw"]:
        frame["delay_min"] = numeric_series(raw[columns["delay_raw"]]).clip(lower=0)
    else:
        frame["delay_min"] = np.nan

    if columns["delay15_flag"]:
        frame["delay15"] = bool_series(raw[columns["delay15_flag"]])
    else:
        frame["delay15"] = frame["delay_min"].ge(15)
    # Nếu có số phút trễ thì dùng trực tiếp ngưỡng 15 phút cho nhất quán.
    if columns["delay_minutes"] or columns["delay_raw"]:
        frame["delay15"] = frame["delay_min"].ge(15)

    if columns["cancelled"]:
        frame["cancelled"] = bool_series(raw[columns["cancelled"]])
    else:
        frame["cancelled"] = False

    if columns["destination"]:
        frame["destination"] = (
            raw[columns["destination"]].astype("string").str.strip().fillna("UNKNOWN")
        )
    else:
        frame["destination"] = "ALL_DESTINATIONS"

    codes = (
        raw[columns["weather_codes"]].astype("string").str.upper().fillna("")
        if columns["weather_codes"]
        else pd.Series("", index=raw.index)
    )
    visibility = (
        numeric_series(raw[columns["visibility"]])
        if columns["visibility"]
        else pd.Series(np.nan, index=raw.index)
    )
    precip = (
        numeric_series(raw[columns["precip_inches"]])
        if columns["precip_inches"]
        else pd.Series(np.nan, index=raw.index)
    )
    wind = (
        numeric_series(raw[columns["wind_knots"]])
        if columns["wind_knots"]
        else pd.Series(np.nan, index=raw.index)
    )
    gust = (
        numeric_series(raw[columns["gust_knots"]])
        if columns["gust_knots"]
        else pd.Series(np.nan, index=raw.index)
    )

    if columns["temperature_c"]:
        temperature_c = numeric_series(raw[columns["temperature_c"]])
    elif columns["temperature_f"]:
        temperature_c = (numeric_series(raw[columns["temperature_f"]]) - 32) * 5 / 9
    else:
        temperature_c = pd.Series(np.nan, index=raw.index)

    # Các nhóm được gắn cờ độc lập: một chuyến có thể đồng thời gặp nhiều hiện tượng.
    frame["fog_visibility"] = visibility.le(args.low_visibility_miles) | codes.str.contains(
        r"FG|BR|HZ|FOG|MIST|SƯƠNG", regex=True
    )
    frame["thunderstorm"] = codes.str.contains(r"TS|VCTS|THUNDER|STORM|DÔNG", regex=True)
    heavy_rain_code = codes.str.contains(r"\+(?:SH|TS|FZ)?RA|HEAVY RAIN|MƯA LỚN", regex=True)
    frame["heavy_rain"] = heavy_rain_code | (
        codes.str.contains("RA") & precip.ge(args.heavy_rain_inches)
    )
    frame["strong_wind"] = wind.ge(args.wind_knots) | gust.ge(args.gust_knots)
    frame["high_temperature"] = temperature_c.ge(args.hot_temperature_c)

    available = []
    for key, condition in [
        (
            "fog_visibility",
            columns["visibility"] is not None or columns["weather_codes"] is not None,
        ),
        ("thunderstorm", columns["weather_codes"] is not None),
        (
            "heavy_rain",
            columns["weather_codes"] is not None or columns["precip_inches"] is not None,
        ),
        ("strong_wind", columns["wind_knots"] is not None or columns["gust_knots"] is not None),
        (
            "high_temperature",
            columns["temperature_c"] is not None or columns["temperature_f"] is not None,
        ),
    ]:
        if condition:
            available.append(key)

    frame[available] = frame[available].fillna(False)
    frame["reference"] = ~frame[available].any(axis=1)
    if "nhom_thoi_tiet" in raw:
        frame["reference"] &= raw["nhom_thoi_tiet"].eq("Clear") & precip.fillna(0).eq(0)
    frame["year_month"] = frame["date"].dt.strftime("%Y-%m")
    frame["year"] = frame["date"].dt.year
    return frame, available


WEATHER_LABELS = {
    "fog_visibility": "Tầm nhìn thấp / sương mù",
    "thunderstorm": "Dông sét",
    "heavy_rain": "Mưa lớn",
    "strong_wind": "Gió mạnh / gió giật",
    "high_temperature": "Nhiệt độ cao",
}


def strata_columns(include_destination: bool) -> list[str]:
    columns = ["year_month", "airline", "hour"]
    if include_destination:
        columns.append("destination")
    return columns


def matched_effect(
    frame: pd.DataFrame,
    exposure: str,
    outcome: str,
    control_mask: pd.Series,
    strata: list[str],
) -> tuple[float, float, int]:
    """Ước tính chênh lệch có trọng số trong các tầng có cả nhóm so sánh."""
    event = (
        frame.loc[frame[exposure], strata + [outcome]]
        .groupby(strata, dropna=False)[outcome]
        .agg(["mean", "size"])
    )
    control = (
        frame.loc[control_mask, strata + [outcome]]
        .groupby(strata, dropna=False)[outcome]
        .agg(["mean", "size"])
    )
    paired = event.join(control, how="inner", lsuffix="_event", rsuffix="_control")
    if paired.empty:
        return np.nan, np.nan, 0
    difference = paired["mean_event"] - paired["mean_control"]
    weights = paired["size_event"].astype(float)
    adjusted_difference = float(np.average(difference, weights=weights))
    estimated_excess = float((difference * weights).sum())
    comparable_n = int(weights.sum())
    return adjusted_difference, estimated_excess, comparable_n


def summarize_weather(
    frame: pd.DataFrame, weather_types: list[str], include_destination: bool
) -> pd.DataFrame:
    strata = strata_columns(include_destination)
    rows = []
    valid_flights = frame.loc[frame["date"].notna() & frame["hour"].notna()].copy()
    clean = valid_flights["reference"]

    # Hủy chuyến được tính riêng; không đưa chuyến hủy vào mẫu số trễ khởi hành.
    for weather_type in weather_types:
        exposed_all = valid_flights.loc[valid_flights[weather_type]]
        cancel_diff, excess_cancellations, matched_cancel_n = matched_effect(
            valid_flights, weather_type, "cancelled", clean, strata
        )

        departed = valid_flights.loc[
            ~valid_flights["cancelled"] & valid_flights["delay_min"].notna()
        ].copy()
        event_departed = departed.loc[departed[weather_type]]
        control_departed_mask = departed["reference"]
        delay_diff, excess_delays, matched_delay_n = matched_effect(
            departed, weather_type, "delay15", control_departed_mask, strata
        )

        delayed = event_departed.loc[event_departed["delay15"], "delay_min"]
        rows.append(
            {
                "weather_type": WEATHER_LABELS[weather_type],
                "flights_exposed": len(exposed_all),
                "delay_sample_n": len(event_departed),
                "delayed_flights": len(delayed),
                "delay_rate_15min_pct": 100 * event_departed["delay15"].mean()
                if len(event_departed)
                else np.nan,
                "matched_delay_rate_difference_pp": 100 * delay_diff
                if pd.notna(delay_diff)
                else np.nan,
                "estimated_excess_delayed_flights": excess_delays,
                "p90_delay_among_delayed_15min": float(delayed.quantile(0.90))
                if len(delayed)
                else np.nan,
                "median_delay_among_delayed_15min": float(delayed.median())
                if len(delayed)
                else np.nan,
                "matched_flights_for_delay": matched_delay_n,
                "matched_exposure_coverage_pct": 100 * matched_delay_n / len(event_departed)
                if len(event_departed)
                else np.nan,
                "cancellation_rate_pct": 100 * exposed_all["cancelled"].mean()
                if len(exposed_all)
                else np.nan,
                "matched_cancellation_difference_pp": 100 * cancel_diff
                if pd.notna(cancel_diff)
                else np.nan,
                "estimated_excess_cancellations": excess_cancellations,
                "matched_flights_for_cancellation": matched_cancel_n,
            }
        )

    result = pd.DataFrame(rows)
    if not result.empty:
        result["estimated_excess_delayed_flights"] = result[
            "estimated_excess_delayed_flights"
        ].round(1)
        result["estimated_excess_cancellations"] = result["estimated_excess_cancellations"].round(1)
        result = result.sort_values(
            ["estimated_excess_delayed_flights", "p90_delay_among_delayed_15min"],
            ascending=[False, False],
            na_position="last",
        )
    return result


def find_default_input() -> Path | None:
    candidates = [
        ROOT / "data" / "processed" / "chuyen_bay_thoi_tiet.csv",
        ROOT / "data" / "processed" / "flight_weather_merged.csv",
        ROOT / "data" / "processed" / "flight_weather.csv",
        ROOT / "data" / "processed" / "merged_flight_weather.csv",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Phân tích riêng từng loại thời tiết và xếp hạng tần suất/mức độ trễ."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=find_default_input(),
        help="CSV/Parquet đã ghép chuyến bay và thời tiết",
    )
    parser.add_argument(
        "--output-dir", type=Path, default=OUTPUT_DIR, help="Thư mục lưu CSV và biểu đồ"
    )
    parser.add_argument(
        "--low-visibility-miles",
        type=float,
        default=3.0,
        help="Ngưỡng tầm nhìn thấp (dặm), mặc định 3",
    )
    parser.add_argument(
        "--heavy-rain-inches",
        type=float,
        default=0.10,
        help="Ngưỡng mưa tích lũy trên quan sát (inch), mặc định 0.10",
    )
    parser.add_argument(
        "--wind-knots", type=float, default=20.0, help="Ngưỡng gió mạnh (knot), mặc định 20"
    )
    parser.add_argument(
        "--gust-knots", type=float, default=25.0, help="Ngưỡng gió giật (knot), mặc định 25"
    )
    parser.add_argument(
        "--hot-temperature-c",
        type=float,
        default=30.0,
        help="Ngưỡng nhiệt độ cao (°C), mặc định 30",
    )
    parser.add_argument(
        "--include-destination",
        action="store_true",
        help="Ghép đối chứng thêm theo sân bay đến; nhóm ít chuyến có thể bị loại",
    )
    parser.add_argument("--only-thresholds", action="store_true", help="Chỉ xuất mục 03")
    parser.add_argument("--only-recovery", action="store_true", help="Chỉ xuất mục 04")
    parser.add_argument("--only-years", action="store_true", help="Chỉ xuất mục 05 theo mùa và năm")
    parser.add_argument("--only-july", action="store_true", help="Chỉ xuất mục 06 tháng 7")
    parser.add_argument("--only-months", action="store_true", help="Chỉ xuất mục 07")
    return parser.parse_args(argv)


def rain_by_hour(raw, frame, out, hinh, include_destination):
    """Phân nhóm giờ bằng lịch bay trước khi loại chuyến hủy và thiếu thời tiết."""
    if not {"CRSDepTime", "FlightDate", "wxcodes", "nhom_thoi_tiet"} <= set(raw):
        print("Bỏ qua mục 02 vì thiếu lịch bay hoặc mã thời tiết JFK.")
        return
    dates = pd.to_datetime(raw.FlightDate, errors="coerce")
    hours = scheduled_hour(raw.CRSDepTime)[dates.dt.year.between(2023, 2025)]
    volume = hours.value_counts().sort_index() / dates.loc[hours.index].nunique()
    low, high = volume.quantile([1 / 3, 2 / 3])
    levels = ["Thấp điểm", "Trung bình", "Cao điểm"]
    periods = pd.Series(np.select([volume <= low, volume > high], [0, 2], 1), index=volume.index)
    rain = ["Mưa nhẹ", "Mưa vừa", "Mưa lớn"]
    d = frame.loc[frame.hour.notna() & ~frame.cancelled & frame.delay_min.notna()].copy()
    codes = (
        raw.loc[d.index, "metar"].fillna("").str.upper().str.split(" RMK").str[0]
        if "metar" in raw
        else raw.loc[d.index, "wxcodes"].fillna("").str.upper()
    )
    # Chỉ lấy mưa thường và mưa rào. Tách dông, mưa đóng băng và tuyết.
    sign = codes.str.extract(r"(?:^|\s)([+-]?)(?:SH)?RA(?=\s|$)", expand=False)
    d["rain"] = sign.map({"-": rain[0], "": rain[1], "+": rain[2]}).mask(
        codes.str.contains(r"(?<!\S)[+-]?(?:VC|SH)?(?:TS|FZ|SN|PL|GR|GS)")
    )
    # Chỉ đọc nhóm mã thời tiết, tránh nhầm TS với mã trạm hay ghi chú.
    storm = codes.str.contains(r"(?:^|\s)[+-]?(?:VC)?TS[A-Z]*(?=\s|$)")
    fog = codes.str.contains(r"(?:^|\s)(?:MI|BC|PR|FZ)?FG(?=\s|$)")
    mist = codes.str.contains(r"(?:^|\s)BR(?=\s|$)")
    other = ["Dông (kể cả lân cận)", "Sương mù", "Sương nhẹ"]
    d["rain"] = d.rain.mask(mist & sign.isna(), other[2]).mask(fog, other[1]).mask(storm, other[0])
    keys = strata_columns(include_destination)
    d["delay15"] = d.delay15.astype(float)
    baseline = d.loc[d.reference & d.rain.isna()].groupby(keys)[["delay15", "delay_min"]].mean()
    wet = d.dropna(subset=["rain"]).join(baseline.add_suffix("_ref"), on=keys)
    rows = []
    for scope, groups in [("Theo giờ", volume.index), ("Theo mật độ", range(3))]:
        for k in groups:
            hs = [k] if scope == "Theo giờ" else periods.index[periods.eq(k)].tolist()
            group = levels[periods[k] if scope == "Theo giờ" else k]
            for label in rain + other:
                sample = wet.loc[wet.hour.isin(hs) & wet.rain.eq(label)]
                m = sample.dropna(subset=["delay15_ref"])
                rows.append(
                    [
                        scope,
                        group,
                        ", ".join(f"{int(h):02}h" for h in hs),
                        volume.loc[hs].mean(),
                        label,
                        len(sample),
                        len(m),
                        m.date.nunique(),
                        100 * m.delay15.mean(),
                        100 * m.delay15_ref.mean(),
                        100 * (m.delay15 - m.delay15_ref).mean(),
                        m.delay_min.mean(),
                        m.delay_min_ref.mean(),
                        (m.delay_min - m.delay_min_ref).mean(),
                    ]
                )
    table = pd.DataFrame(
        rows,
        columns=[
            "Phạm vi",
            "Mật độ",
            "Giờ dự kiến",
            "Số chuyến dự kiến trung bình mỗi giờ",
            "Cường độ",
            "Chuyến hợp lệ gặp mưa",
            "Chuyến có đối chứng",
            "Số ngày có mẫu ghép",
            "Tỷ lệ trễ từ 15 phút khi mưa (%)",
            "Tỷ lệ trễ đối chứng (%)",
            "Chênh lệch (điểm %)",
            "Trễ trung bình khi mưa (phút)",
            "Trễ trung bình đối chứng (phút)",
            "Chênh lệch (phút)",
        ],
    )
    table = table.convert_dtypes()
    export_hourly(
        hinh,
        table.loc[table["Cường độ"].isin(rain)],
        out / "02_cuong_do_mua_theo_gio",
        rain,
        include_destination,
    )
    extra = table.loc[table["Cường độ"].isin(other)].rename(
        columns=lambda c: (
            c.replace("Cường độ", "Hiện tượng")
            .replace("gặp mưa", "gặp hiện tượng")
            .replace("khi mưa", "khi có hiện tượng")
        )
    )
    export_hourly(hinh, extra, out / "02b_dong_suong_mu_theo_gio", other, include_destination)


def export_hourly(hinh, table, path, labels, include_destination):
    table.round(3).to_csv(path.with_suffix(".csv"), index=False, encoding="utf-8-sig")
    ve.hourly(table, hinh / path.name, labels, include_destination)


def thresholds(raw, frame, out, hinh, destination):
    """So sánh từng nấc với nấc liền trước, theo cơ cấu chuyến ở nấc cao hơn."""
    if not {"sknt", "vsby", "tmpf", "metar"} <= set(raw):
        return
    d = frame.loc[~frame.cancelled & frame.delay_min.notna() & frame.hour.notna()].copy()
    w = raw.loc[d.index]
    d["delay15"] = d.delay15.astype(float) * 100
    codes = w.metar.str.split(" RMK").str[0]
    rain = (
        codes.str.extract(r"(?:^|\s)([+-]?)(?:SH)?RA(?=\s|$)", expand=False)
        .map({"-": 1, "": 2, "+": 3})
        .mask(d.reference & codes.notna(), 0)
    )
    rain = rain.mask(codes.str.contains(r"(?:^|\s)[+-]?(?:VC|SH)?(?:TS|FZ|SN|PL|GR|GS)", na=True))
    wind = pd.to_numeric(w.sknt, errors="coerce")
    vis = pd.to_numeric(w.vsby, errors="coerce")
    temp = (pd.to_numeric(w.tmpf, errors="coerce") - 32) * 5 / 9
    factors = [
        (
            "Gió (knot)",
            pd.cut(wind, [0, 5, 10, 15, 20, 25, np.inf], right=False, labels=False),
            ["<5", "5–<10", "10–<15", "15–<20", "20–<25", "≥25"],
        ),
        (
            "Tầm nhìn (dặm)",
            4 - pd.cut(vis, [0, 1, 3, 5, 10, np.inf], right=False, labels=False),
            ["≥10", "5–<10", "3–<5", "1–<3", "<1"],
        ),
        (
            "Nhiệt độ (°C)",
            pd.cut(temp, [15, 20, 25, 30, 35, np.inf], right=False, labels=False),
            ["15–<20", "20–<25", "25–<30", "30–<35", "≥35"],
        ),
        ("Mưa theo METAR", rain, ["Đối chứng", "Nhẹ", "Vừa", "Lớn"]),
    ]
    keys = strata_columns(destination)
    metrics = ["delay15", "delay_min"]
    rows = []
    for i, (name, bins, labels) in enumerate(factors):
        prev = None
        for j, label in enumerate(labels):
            g = d.loc[bins.eq(j)]
            record = [name, label, len(g), g.date.nunique(), *g[metrics].mean()]
            if prev is None:
                record.extend([0, 0, np.nan, np.nan, "Mốc đầu"])
            else:
                m = g.join(prev, on=keys, rsuffix="_ref", how="inner")
                days = m.date.nunique()
                delta = [(m[c] - m[c + "_ref"]).mean() if len(m) else np.nan for c in metrics]
                ok = len(m) >= 100 and days >= 10 and len(m) >= 0.5 * len(g)
                record.extend(
                    [len(m), days, *delta, "Đủ mẫu" if ok else "Ít mẫu hoặc ít đối chứng"]
                )
            rows.append(record)
            prev = g.groupby(keys)[metrics].mean()
    table = pd.DataFrame(
        rows,
        columns=[
            "Yếu tố",
            "Mức",
            "Số chuyến",
            "Số ngày",
            "Tỷ lệ trễ ≥15 phút (%)",
            "Trễ trung bình (phút)",
            "Số chuyến ghép với mức trước",
            "Số ngày ghép",
            "Chênh lệch ghép (điểm %)",
            "Chênh lệch ghép (phút)",
            "Điều kiện so sánh",
        ],
    )
    path = out / "03_nguong_thoi_tiet"
    table.round(3).to_csv(path.with_suffix(".csv"), index=False, encoding="utf-8-sig")
    ve.thresholds(table, hinh / path.name)


def storm_recovery(raw, frame, out, hinh, destination, source):
    """Mốc tạnh là quan sát đầu tiên không còn dông hoặc giáng thủy."""
    wx = pd.read_csv(source, usecols=["valid", "metar", "station"])
    wx = wx.loc[wx.station.eq("JFK") & wx.metar.notna()].copy()
    wx["t"] = pd.to_datetime(wx.valid, utc=True)
    wx = wx.sort_values("t").drop_duplicates("t", keep="last")
    code = wx.metar.str.split(" RMK").str[0]
    storm = code.str.contains(r"(?:^|\s)[+-]?(?:VC)?TS[A-Z]*(?=\s|$)")
    wet = storm | code.str.contains(
        r"(?:^|\s)[+-]?(?:VC)?(?:SH|FZ)?(?:RA|DZ|SN|PL|GR|GS|UP|SG)[A-Z]*(?=\s|$)"
    )
    hour = pd.Timedelta(hours=1)
    gap = wx.t.diff().gt(90 * pd.Timedelta(minutes=1))
    segment = gap.cumsum()
    run = (wet.ne(wet.shift()) | gap).cumsum()
    start = wx.t.groupby(run).transform("min")
    first = wx.t.where(storm).groupby(run).transform("min")
    wx["during"] = storm
    wx["dry"] = ~wet
    wx["after"] = start.where(~wet & first.shift().notna() & ~gap).groupby(run).ffill()
    wx["next"] = first.where(wx.t.eq(start)).groupby(segment).bfill()
    wx["end"] = wx.t.groupby(run).transform("max")
    wx["next_wet"] = start.where(wet).groupby(segment).bfill()
    wx["dry_start"] = start
    d = frame.loc[~frame.cancelled & frame.delay_min.notna() & frame.hour.notna()].copy()
    d["time"] = pd.to_datetime(raw.loc[d.index, "gio_bts_utc"], utc=True)
    d = pd.merge_asof(
        d.dropna(subset=["time"]).sort_values("time"),
        wx.drop(columns=["metar", "station", "valid"]),
        left_on="time",
        right_on="t",
        tolerance=pd.Timedelta(minutes=90),
    )
    dry = d.dry.eq(True) & d.reference
    before = (d["next"] - d.time) / hour
    after = (d.time - d.after) / hour
    near = before.between(0, 2) & d.next_wet.eq(d["next"]) & dry
    post = dry & after.between(0, 6, inclusive="left")
    controls = dry & (d.time - d.dry_start >= 6 * hour) & (d.end - d.time >= 2 * hour)
    keys = strata_columns(destination)
    d["delay15"] = d.delay15.astype(float) * 100
    base = d.loc[controls].groupby(keys)[["delay15", "delay_min"]].mean().add_suffix("_ref")
    d = d.join(base, on=keys)
    stages = [
        ("Trước 2–1h", near & before.gt(1)),
        ("Trước 1–0h", near & before.le(1)),
        ("Đang dông", d.during.eq(True)),
    ]
    stages += [(f"Sau {i}–{i + 1}h", post & after.ge(i) & after.lt(i + 1)) for i in range(6)]
    rows = []
    for label, mask in stages:
        sample = d.loc[mask]
        m = sample.dropna(subset=["delay15_ref"])
        row = [label, len(sample), len(m)]
        for c in ["delay15", "delay_min"]:
            row.extend([m[c].mean(), m[c + "_ref"].mean(), (m[c] - m[c + "_ref"]).mean()])
        rows.append(row)
    table = pd.DataFrame(
        rows,
        columns=[
            "Giai đoạn",
            "Số chuyến",
            "Ghép được",
            "Trễ ≥15 phút (%)",
            "Đối chứng (%)",
            "Chênh lệch (điểm %)",
            "Trễ TB (phút)",
            "Đối chứng (phút)",
            "Chênh lệch (phút)",
        ],
    )
    path = out / "04_sau_dong"
    table.round(2).to_csv(path.with_suffix(".csv"), index=False, encoding="utf-8-sig")
    ve.storm_recovery(table, hinh / path.name)


def monthly_factors(b, causes, labels, m, raw, out, hinh):
    b["Tháng"] = b.date.dt.month
    m["Tháng"] = m.date.dt.month
    summary, weather = [], []
    for keys in [["Tháng"], ["Năm", "Tháng"]]:
        g = b.groupby(keys)
        means = g[causes].mean().set_axis(labels, axis=1)
        totals = means.sum(axis=1)
        result = means.copy()
        result["Chuyến hợp lệ khi đến"] = g.size()
        result["Tổng phút phân bổ mỗi chuyến"] = totals
        result["Tác nhân đứng đầu"] = means.idxmax(axis=1)
        result["Tỷ trọng thời tiết (%)"] = 100 * means["Thời tiết"] / totals
        # Ngày dông tính theo giờ địa phương của trạm JFK.
        if len(keys) == 1:
            wx = pd.read_csv(raw, usecols=["station", "metar", "valid"])
            ts = wx.station.eq("JFK") & wx.metar.str.split(" RMK").str[0].str.contains(
                r"(?:^|\s)[+-]?(?:VC)?TS[A-Z]*(?=\s|$)", na=False
            )
            days = (
                pd.to_datetime(wx.loc[ts, "valid"], utc=True)
                .dt.tz_convert("America/New_York")
                .dt.date
            )
            quiet = b.loc[~b.date.dt.date.isin(days)]
        q = quiet.groupby(keys)
        result = result.join(
            q[causes].mean().set_axis(["Ngày không ghi nhận dông - " + x for x in labels], axis=1)
        )
        result["Chuyến ngày không ghi nhận dông"] = q.size()
        w = m.groupby(keys + ["Hiện tượng"]).agg(
            **{
                "Chuyến ghép": ("date", "size"),
                "Ngày": ("date", "nunique"),
                "Chênh lệch (phút)": ("minutes", "mean"),
                "Chênh lệch (điểm %)": ("pp", "mean"),
            }
        )
        if len(keys) == 1:
            chart = means
            result["Năm"] = "Toàn kỳ"
            w["Năm"] = "Toàn kỳ"
        summary.append(result.reset_index())
        weather.append(w.reset_index())
    pd.concat(summary).round(4).to_csv(
        out / "07a_phut_tre_moi_chuyen_theo_thang.csv", index=False, encoding="utf-8-sig"
    )
    pd.concat(weather).round(3).to_csv(
        out / "07b_thoi_tiet_theo_thang.csv", index=False, encoding="utf-8-sig"
    )
    ve.monthly_factors(chart, hinh)


def seasonal_years(raw, frame, out, hinh, source, monthly_only=False):
    seasons = ["Xuân", "Hè", "Thu", "Đông"]
    causes = ["CarrierDelay", "LateAircraftDelay", "NASDelay", "WeatherDelay", "SecurityDelay"]
    labels = ["Hãng bay", "Máy bay đến muộn", "Hệ thống NAS", "Thời tiết", "An ninh"]
    b = pd.read_csv(
        source, usecols=["Origin", "FlightDate", "Cancelled", "Diverted", "ArrDelay"] + causes
    )
    b["date"] = pd.to_datetime(b.FlightDate)
    b = b.loc[b.Origin.eq("JFK") & b.date.dt.year.between(2023, 2025)].copy()
    b["Năm"] = b.date.dt.year
    b["Mùa"] = ((b.date.dt.month // 3 - 1) % 4).map(dict(enumerate(seasons)))
    traffic = b.groupby("Năm").agg(Chuyến=("date", "size"), Ngày=("date", "nunique"))
    traffic["Chuyến/ngày"] = traffic.Chuyến / traffic.Ngày
    b = b.loc[b.Cancelled.eq(0) & b.Diverted.eq(0) & b.ArrDelay.notna()].copy()
    b.loc[b.ArrDelay.lt(15), causes] = 0
    b = b.loc[
        b[causes].ge(0).all(axis=1)
        & b[causes].sum(axis=1).eq(b.ArrDelay.where(b.ArrDelay.ge(15), 0))
    ]

    def shares(keys):
        totals = b.groupby(keys)[causes].sum()
        return totals.div(totals.sum(axis=1), axis=0).mul(100).set_axis(labels, axis=1)

    s = shares(["Mùa"]).reindex(seasons)
    detail = pd.concat(
        [s.assign(Năm="Toàn kỳ").reset_index(), shares(["Năm", "Mùa"]).reset_index()]
    )
    if not monthly_only:
        detail.rename(columns={c: c + " (%)" for c in labels}).round(3).to_csv(
            out / "05a_ty_trong_phut_tre_khi_den.csv", index=False, encoding="utf-8-sig"
        )
    d = frame.loc[~frame.cancelled & frame.delay_min.notna() & frame.hour.notna()].copy()
    codes = raw.loc[d.index, "metar"].str.split(" RMK").str[0]
    wx = pd.Series(index=d.index, dtype="string")
    for name, pattern in [
        ("Sương mù", r"(?:MI|BC|PR|FZ)?FG"),
        ("Mưa nhẹ", r"-(?:SH)?RA"),
        ("Mưa vừa", r"(?:SH)?RA"),
        ("Mưa lớn", r"\+(?:SH)?RA"),
        ("Tuyết/băng", r"[+-]?(?:SH)?(?:SN|PL|FZRA|FZDZ|RASN)[A-Z]*"),
        ("Dông", r"[+-]?(?:VC)?TS[A-Z]*"),
    ]:
        wx.loc[codes.str.contains(r"(?:^|\s)" + pattern + r"(?=\s|$)", na=False)] = name
    d["Hiện tượng"] = wx
    d["Năm"] = d.year
    d["Mùa"] = ((d.date.dt.month // 3 - 1) % 4).map(dict(enumerate(seasons)))
    d["delay15"] = d.delay15.astype(float) * 100
    keys = ["year_month", "airline", "hour"]
    base = (
        d.loc[d.reference & wx.isna() & codes.notna()]
        .groupby(keys)[["delay_min", "delay15"]]
        .mean()
    )
    m = d.loc[wx.notna()].join(base.add_suffix("_ref"), on=keys, how="inner")
    m["minutes"] = m.delay_min - m.delay_min_ref
    m["pp"] = m.delay15 - m.delay15_ref
    if source.with_name("iem_sach.csv").exists():
        monthly_factors(b, causes, labels, m, source.with_name("iem_sach.csv"), out, hinh)
    if monthly_only:
        return

    def stats(keys):
        return m.groupby(keys).agg(
            **{
                "Chuyến": ("date", "size"),
                "Ngày": ("date", "nunique"),
                "Trễ ≥15 phút (%)": ("delay15", "mean"),
                "Trễ TB (phút)": ("delay_min", "mean"),
                "Chênh lệch (điểm %)": ("pp", "mean"),
                "Chênh lệch (phút)": ("minutes", "mean"),
            }
        )

    annual = stats(["Hiện tượng", "Năm"])
    annual.join(traffic[["Chuyến/ngày"]]).round(3).to_csv(
        out / "05b_thoi_tiet_theo_nam.csv", encoding="utf-8-sig"
    )
    stats(["Mùa", "Hiện tượng"]).round(3).to_csv(
        out / "05c_thoi_tiet_theo_mua.csv", encoding="utf-8-sig"
    )
    ve.seasonal_years(s, annual, hinh)


def july(raw, out, hinh, source):
    # Giữ cả chuyến không ghép được thời tiết để đối chiếu Chương 1.
    date = pd.to_datetime(raw.FlightDate)
    d = raw.loc[
        date.dt.year.between(2023, 2025) & raw.Cancelled.eq(0) & raw.DepDelayMinutes.ge(0)
    ].copy()
    d["Năm"] = date.loc[d.index].dt.year
    d["Tháng"] = date.loc[d.index].dt.month
    d["late"] = d.DepDelayMinutes.ge(15) * 100
    d = d.loc[d["Tháng"].isin([6, 7, 8])].copy()
    pattern = r"(?:^|\s)[+-]?(?:VC)?TS[A-Z]*(?=\s|$)"
    wx = pd.read_csv(source, usecols=["valid", "station", "metar"])
    wx = wx.loc[wx.station.eq("JFK") & wx.metar.notna()]
    local = pd.to_datetime(wx.valid, utc=True).dt.tz_convert("America/New_York").dt.date
    storms = local[wx.metar.str.split(" RMK").str[0].str.contains(pattern)]
    d["Ngày dông"] = date.loc[d.index].dt.date.isin(storms)
    codes = d.metar.fillna("").str.split(" RMK").str[0]
    d["Nhóm"] = np.select(
        [
            d.valid.isna() | d.metar.isna(),
            codes.str.contains(pattern),
            codes.str.contains(r"(?:^|\s)[+-]?(?:SH)?RA(?=\s|$)"),
            d.nhom_thoi_tiet.eq("Clear").fillna(False),
        ],
        ["Thiếu", "Dông", "Mưa", "Clear"],
        default="Khác",
    )
    d["Kỳ"] = np.where(d["Tháng"].eq(7), "T7", "T6+8")

    def summary(keys):
        return (
            d.groupby(keys)
            .agg(
                n=("late", "size"),
                days=("FlightDate", "nunique"),
                rate=("late", "mean"),
                minutes=("DepDelayMinutes", "mean"),
            )
            .reset_index()
        )

    tables = []
    for key in ["Ngày dông", "Nhóm"]:
        for years in [[], ["Năm"]]:
            keys = years + ["Kỳ"]
            t = summary(keys + [key])
            t["share"] = 100 * t.n / t.groupby(keys).n.transform("sum")
            t["contribution"] = t.share * t.rate / 100
            t["Phân loại"] = key
            tables.append(t.rename(columns={key: "Nhóm"}))
    result = pd.concat(tables, ignore_index=True)
    result["Năm"] = result["Năm"].astype("Int64").astype("string").fillna("Toàn kỳ")
    names = {
        "n": "Số chuyến",
        "days": "Số ngày",
        "rate": "Tỷ lệ trễ ≥15 phút (%)",
        "minutes": "Trễ TB (phút)",
        "share": "Tỷ trọng chuyến (%)",
        "contribution": "Đóng góp vào tỷ lệ trễ chung (điểm %)",
    }
    result["Nhóm"] = result["Nhóm"].replace(
        {
            True: "Ngày có dông",
            False: "Ngày không ghi nhận dông",
            "Clear": "Không ghi nhận hiện tượng",
        }
    )
    result.rename(columns=names).round(3).to_csv(
        out / "06_thang_7.csv", index=False, encoding="utf-8-sig"
    )
    monthly = summary(["Năm", "Tháng"])
    monthly.rename(columns=names).round(3).to_csv(
        out / "06_theo_thang.csv", index=False, encoding="utf-8-sig"
    )
    ve.july(monthly, tables[0], hinh)


def save_compact_csv(table: pd.DataFrame, csv_path: Path) -> None:
    """Bản đọc nhanh giữ tối đa 10 chữ số có nghĩa và 9 số sau dấu phẩy."""

    def format_number(value):
        if abs(value) < 1:
            return f"{value:.9f}".rstrip("0").rstrip(".")
        return f"{value:.10g}"

    table.to_csv(
        csv_path.with_stem(csv_path.stem + "_tieng_viet"),
        index=False,
        encoding="utf-8-sig",
        float_format=format_number,
    )


def chuong3(argv=None):
    """So sánh các hiện tượng thời tiết với nhóm đối chứng."""
    args = parse_args(argv)
    out, hinh = thu_muc(3, args.output_dir)
    if args.input is None:
        print(
            "Chưa tìm thấy bảng đã ghép. Chạy lại với --input <đường_dẫn_csv_hoặc_parquet>.",
            file=sys.stderr,
        )
        return 2
    if not args.input.exists():
        print(f"Không tìm thấy tệp đầu vào: {args.input}", file=sys.stderr)
        return 2

    try:
        raw = load_table(args.input)
        if "Origin" in raw:
            raw = raw.loc[raw["Origin"].eq("JFK")]
        schedule = raw
        if args.only_months:
            subset = raw.loc[raw.valid.notna()]
            f, _ = make_analysis_frame(subset, args)
            seasonal_years(
                raw,
                f.loc[f.year.between(2023, 2025)],
                out,
                hinh,
                args.input.with_name("bts_sach.csv"),
                True,
            )
            return 0
        iem = args.input.with_name("iem_sach.csv")
        if args.only_july or (
            iem.exists()
            and "nhom_thoi_tiet" in raw
            and not any([args.only_years, args.only_thresholds, args.only_recovery])
        ):
            july(schedule, out, hinh, iem)
            if args.only_july:
                return 0
        if "valid" in raw:
            raw = raw.loc[raw["valid"].notna()]
        frame, weather_types = make_analysis_frame(raw, args)
        frame = frame.loc[frame["year"].between(2023, 2025)]
        if frame.empty:
            raise ValueError("Không có dữ liệu JFK hợp lệ trong giai đoạn 2023–2025.")
        if not weather_types:
            raise ValueError(
                "Không tìm thấy cột thời tiết để nhận diện sương mù, dông, mưa, gió hoặc nhiệt độ."
            )
        if not args.only_thresholds and not args.only_recovery and not args.only_years:
            summary = summarize_weather(frame, weather_types, args.include_destination)
    except (ValueError, OSError, ImportError) as error:
        print(f"Không thể phân tích: {error}", file=sys.stderr)
        return 2

    bts = args.input.with_name("bts_sach.csv")
    if args.only_years or (
        bts.exists() and "metar" in schedule and not args.only_thresholds and not args.only_recovery
    ):
        seasonal_years(schedule, frame, out, hinh, bts)
    if args.only_years:
        return 0
    source = args.input.with_name("iem_sach.csv")
    if not args.only_thresholds and source.exists() and "gio_bts_utc" in schedule:
        storm_recovery(schedule, frame, out, hinh, args.include_destination, source)
    elif args.only_recovery:
        raise ValueError("Cần iem_sach.csv và cột gio_bts_utc")
    if args.only_recovery:
        return 0
    thresholds(schedule, frame, out, hinh, args.include_destination)
    if args.only_thresholds:
        return 0
    rain_by_hour(schedule, frame, out, hinh, args.include_destination)
    csv_path = out / "01_tan_suat_va_muc_do_theo_thoi_tiet.csv"
    png_path = hinh / "01_tan_suat_va_muc_do_theo_thoi_tiet.png"
    bang_tieng_viet = summary.rename(
        columns={
            "weather_type": "Loại thời tiết",
            "flights_exposed": "Tổng số chuyến gặp điều kiện này",
            "delay_sample_n": "Số chuyến có dữ liệu trễ khởi hành (không tính chuyến hủy)",
            "delayed_flights": "Số chuyến trễ từ 15 phút",
            "delay_rate_15min_pct": "Tỷ lệ trễ từ 15 phút (%)",
            "matched_delay_rate_difference_pp": "Chênh lệch tỷ lệ trễ so với nhóm đối chứng (điểm %)",
            "estimated_excess_delayed_flights": "Số chuyến trễ vượt mức tham chiếu (ước tính)",
            "p90_delay_among_delayed_15min": "Phân vị 90 của số phút trễ trong nhóm trễ từ 15 phút",
            "median_delay_among_delayed_15min": "Trung vị số phút trễ trong nhóm trễ từ 15 phút",
            "matched_flights_for_delay": "Số chuyến ghép được đối chứng khi phân tích trễ",
            "matched_exposure_coverage_pct": "Tỷ lệ chuyến ghép được đối chứng khi phân tích trễ (%)",
            "cancellation_rate_pct": "Tỷ lệ hủy chuyến (%)",
            "matched_cancellation_difference_pp": "Chênh lệch tỷ lệ hủy so với nhóm đối chứng (điểm %)",
            "estimated_excess_cancellations": "Số chuyến hủy vượt mức tham chiếu (ước tính)",
            "matched_flights_for_cancellation": "Số chuyến ghép được đối chứng khi phân tích hủy",
        },
        errors="raise",
    )
    bang_tieng_viet.to_csv(csv_path, index=False, encoding="utf-8-sig")
    save_compact_csv(bang_tieng_viet, csv_path)
    ve.plot_summary(summary, png_path)
    return 0
