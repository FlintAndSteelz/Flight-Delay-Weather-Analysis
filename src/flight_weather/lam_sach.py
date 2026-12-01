"""Làm sạch dữ liệu BTS - CHUYẾN BAY"""
import logging
import re
import pandas as pd
from sklearn.impute import KNNImputer
from sklearn.preprocessing import StandardScaler

from .lop_co_so import DuLieuHongError, ThieuCotError

logger = logging.getLogger(__name__)


def lam_sach_chuyen_bay(df_jfk: pd.DataFrame) -> pd.DataFrame:
    if df_jfk.empty:
        raise DuLieuHongError("Bang du lieu chuyen bay dau vao bi rong.")

    cot_bat_buoc = {
        "Origin",
        "FlightDate",
        "Cancelled",
        "Diverted",
        "Flight_Number_Reporting_Airline",
        "CancellationCode",
        "Tail_Number",
        "DepTimeBlk",
    }
    cot_thieu = cot_bat_buoc - set(df_jfk.columns)
    if cot_thieu:
        raise ThieuCotError(f"Thieu cot bat buoc: {sorted(cot_thieu)}")

    df_jfk = df_jfk.copy()
    so_dong_vao = len(df_jfk)

    """-Do ta đã giới hạn ở điểm xuất phát là JFK nên cột ở phần Origin sẽ coi như là không có ý nghĩa - không đóng góp gì 
    lắm cho việc phân tích hay học máy"""
    df_jfk = df_jfk.drop(columns=[f for f in df_jfk.columns if f.startswith("Origin") and f != "Origin"], errors="ignore")

    cot_den_can_bo = [
        # 8 cột thông tin địa lý / ID sân bay đến thừa (chỉ giữ lại cột 'Dest')
        "DestAirportID", "DestAirportSeqID", "DestCityMarketID",
        "DestCityName", "DestState", "DestStateFips", "DestStateName", "DestWac",
        # 6 cột giờ giấc và lăn bánh tại sân bay đích
        "CRSArrTime", "ArrTime", "ArrTimeBlk",
        "WheelsOn", "TaxiIn", "ArrivalDelayGroups"
    ]
    df_jfk = df_jfk.drop(columns=cot_den_can_bo, errors="ignore")

    """Ta xóa những cột chỉ có 1 giá trị - hằng số vì nó không đóng góp gì hết"""
    df_jfk = df_jfk.drop(columns=[f for f in df_jfk.columns if df_jfk[f].nunique() <= 1 and f != "Origin"], errors="ignore")

    """
    Ta chỉ giữ cột diverted lại vì nó tổng hợp được rằng flight có bị chuyển hướng do thời tiết chứ không cần giữ lại mấy cái Div (chuyển hướng)
    Nhóm 2 cột mã hãng bay (DOT_ID_Reporting_Airline, IATA_CODE_Reporting_Airline), hai cột này lưu mã định danh của hãng hàng không nhưng trùng lặp thông tin 100% (ánh xạ 1–1) với cột Reporting_Airline
    Nhóm 3 cột quay đầu cổng (FirstDepTime, TotalAddGTime, LongestAddGTime), 3 cột này chỉ có 474/400000+ nên tỉ lệ null gần như là 99%, với cả thời gian trễ do quay đầu đều đã được cộng vào DepDelay"""
    cot_thua = [f for f in df_jfk.columns
                if f.startswith("Div") and f != "Diverted" 
                or f in ["DOT_ID_Reporting_Airline", "IATA_CODE_Reporting_Airline", "FirstDepTime", "TotalAddGTime", "LongestAddGTime"]]
    df_jfk = df_jfk.drop(columns=cot_thua, errors="ignore")

    """Xóa bản trùng lặp"""
    df_jfk = df_jfk.drop_duplicates()

    """Điền khuyết"""
    df_jfk["CancellationCode"] = df_jfk["CancellationCode"].fillna("Not_Cancelled")
    df_jfk["Tail_Number"] = df_jfk["Tail_Number"].fillna("Unknown")
    cot_delay = [c for c in ["CarrierDelay", "WeatherDelay", "NASDelay", "SecurityDelay", "LateAircraftDelay"] if c in df_jfk.columns]
    if cot_delay:
        df_jfk.loc[(df_jfk["Cancelled"] == 0) & (df_jfk["Diverted"] == 0), cot_delay] = df_jfk.loc[(df_jfk["Cancelled"] == 0) & (df_jfk["Diverted"] == 0), cot_delay].fillna(0)

    """Chuẩn hóa kiểu dữ liệu về đúng kiểu để xử lý, đặc biệt là Flight Date để merge với Weather"""
    df_jfk["FlightDate"] = pd.to_datetime(df_jfk["FlightDate"])
    df_jfk["Cancelled"] = df_jfk["Cancelled"].astype(int)
    df_jfk["Diverted"] = df_jfk["Diverted"].astype(int)
    df_jfk["Flight_Number_Reporting_Airline"] = df_jfk["Flight_Number_Reporting_Airline"].astype(int)

    """Xủ lý lý do hủy chuyến, điền khuyết"""
    ly_do_huy = {"A": "Carrier", "B": "Weather", "C": "NAS", "D": "Security", "NOT_CANCELLED": "Not_Cancelled"}
    df_jfk["CancellationReason"] = df_jfk["CancellationCode"].astype(str).str.strip().str.upper().map(ly_do_huy).fillna("Not_Cancelled")

    # Trích xuất giờ cất cánh dự kiến từ DepTimeBlk (VD: '0800-0859' -> 8) để làm khóa merge với thời tiết
    df_jfk["Sched_Dep_Hour"] = df_jfk["DepTimeBlk"].astype(str).str.extract(r"^(\d{2})\d{2}-")[0].astype(int)

    logger.info("Lam sach chuyen bay: vao=%d, ra=%d, bi_loai=%d", so_dong_vao, len(df_jfk), so_dong_vao - len(df_jfk))
    return df_jfk


def _chuan_hoa_wx_tu_metar(row) -> str:
    """Khôi phục mã thời tiết từ METAR (nếu bị #NAME?/NaN) và chuẩn hóa về 5 nhóm thời tiết chính."""
    wx = str(row["wxcodes"]) if pd.notna(row["wxcodes"]) else ""
    # Nếu wxcodes bị lỗi Excel '#NAME?' hoặc trống thì trích xuất lại từ cột metar gốc
    if wx == "" or wx == "#NAME?":
        metar = str(row["metar"]) if pd.notna(row["metar"]) else ""
        phan_chinh = metar.split(" RMK")[0]
        mau_wx = r"(?:^|\s)((?:\+|-|VC)?(?:MI|PR|BC|DR|BL|SH|TS|FZ)?(?:DZ|RA|SN|SG|IC|PL|GR|GS|UP|BR|FG|FU|VA|DU|SA|HZ|PY|PO|SQ|FC|SS|DS)+)(?=\s|$)"
        wx = " ".join(re.findall(mau_wx, phan_chinh))
    if not wx:
        return "Clear"
    if any(k in wx for k in ["TS", "SQ", "FC"]):
        return "Thunderstorm"
    if any(k in wx for k in ["SN", "FZ", "PL", "GR", "GS", "IC", "BLSN"]):
        return "Snow_Ice"
    if any(k in wx for k in ["RA", "DZ", "SH", "UP"]):
        return "Rain"
    if any(k in wx for k in ["FG", "BR", "HZ", "FU", "VA", "DU", "SA"]):
        return "Fog_Mist"
    return "Clear"


def lam_sach_thoi_tiet(df_weather: pd.DataFrame) -> pd.DataFrame:
    if df_weather.empty:
        raise DuLieuHongError("Bang du lieu thoi tiet dau vao bi rong.")

    cot_bat_buoc = {
        "valid", "wxcodes", "metar", "gust", "peak_wind_gust",
        "snowdepth", "p01i", "tmpf", "dwpf", "relh", "sknt", "alti", "vsby"
    }
    cot_thieu = cot_bat_buoc - set(df_weather.columns)
    if cot_thieu:
        raise ThieuCotError(f"Thieu cot bat buoc: {sorted(cot_thieu)}")

    df_weather = df_weather.copy()
    so_dong_vao = len(df_weather)

    """Tách cột valid để merge với dữ liệu chuyến bay"""
    gio_ny = pd.to_datetime(df_weather["valid"], utc=True).dt.tz_convert("America/New_York")
    df_weather["FlightDate"] = gio_ny.dt.normalize().dt.tz_localize(None)
    df_weather["Time"] = gio_ny.dt.hour.astype(int)
    df_weather["_thang"] = gio_ny.dt.month

    """Chuẩn hóa cột wxcodes thành 5 nhóm hiện tượng rõ ràng & ánh xạ mức độ nghiêm trọng (0 -> 4)"""
    df_weather["wxcodes"] = df_weather.apply(_chuan_hoa_wx_tu_metar, axis=1)
    muc_do_wx = {"Clear": 0, "Fog_Mist": 1, "Rain": 2, "Snow_Ice": 3, "Thunderstorm": 4}
    df_weather["Weather_Severity"] = df_weather["wxcodes"].map(muc_do_wx)

    """Điền khuyết Nan cho gust là 0"""
    """Gộp gust và peak_wind_gust lấy max rồi xóa cả 2 cột gốc"""
    df_weather["Max_Gust_Kt"] = df_weather[["gust", "peak_wind_gust"]].fillna(0.0).max(axis=1)

    """Điền 0 cho snowdepth và quy đổi lượng mưa p01i ('T' -> 0.001, NaN -> 0)"""
    df_weather["snowdepth"] = df_weather["snowdepth"].fillna(0.0)
    df_weather["p01i"] = df_weather["p01i"].replace("T", 0.001).astype(float).fillna(0.0)

    """Loại bỏ các cột không cần thiết:
- Xóa station (hằng JFK), mslp (giữ alti vì máy bay dùng QNH khi cất cánh), ice_accretion (rỗng 100%)
- Xóa gust & peak_wind_gust (đã gộp vào Max_Gust_Kt), metar (đã trích xuất xong wxcodes) và các cột mây/hướng phụ
    """
    cot_weather_can_bo = [
        "station", "valid", "mslp",
        "gust", "peak_wind_gust", "peak_wind_drct", "peak_wind_time",
        "ice_accretion_1hr", "ice_accretion_3hr", "ice_accretion_6hr",
        "skyc1", "skyc2", "skyc3", "skyc4",
        "skyl1", "skyl2", "skyl3", "skyl4",
        "drct", "feel", "metar"
    ]
    df_weather = df_weather.drop(columns=cot_weather_can_bo, errors="ignore")

    """Điền khuyết các dữ liệu bằng KNN và dựa vào 2 cột phụ để tính toán cho chính xác
    Trước đó ta cần chuẩn hóa kiểu dữ liệu vì khi các dữ liệu có phân bố không đều nhau: quá lớn và quá bé ta cần chuẩn hóa phương sai của nó"""
    cot_knn = ["tmpf", "dwpf", "relh", "sknt", "alti", "vsby"]
    if df_weather[cot_knn].isna().all().any():
        raise DuLieuHongError("Co cot thoi tiet bi thieu toan bo gia tri.")

    cot_dua_vao_knn = cot_knn + ["_thang", "Time"]
    scaler = StandardScaler()
    du_lieu_chuan_hoa = scaler.fit_transform(df_weather[cot_dua_vao_knn])
    imputer = KNNImputer(n_neighbors=min(5, len(df_weather)), weights="distance")
    du_lieu_da_dien = imputer.fit_transform(du_lieu_chuan_hoa)
    df_da_dien = pd.DataFrame(scaler.inverse_transform(du_lieu_da_dien), columns=cot_dua_vao_knn, index=df_weather.index)
    df_weather[cot_knn] = df_da_dien[cot_knn]
    df_weather = df_weather.drop(columns=["_thang"])
    df_weather["relh"] = df_weather["relh"].clip(0, 100)
    df_weather["sknt"] = df_weather["sknt"].clip(lower=0)
    df_weather["vsby"] = df_weather["vsby"].clip(0, 10)

    df_weather_gio = (
        df_weather.sort_values(["FlightDate", "Time", "Weather_Severity"])
        .groupby(["FlightDate", "Time"], as_index=False)
        .agg(
            tmpf=("tmpf", "mean"),
            dwpf=("dwpf", "mean"),
            relh=("relh", "mean"),
            alti=("alti", "mean"),
            sknt=("sknt", "max"),
            vsby=("vsby", "min"),
            Max_Gust_Kt=("Max_Gust_Kt", "max"),
            p01i=("p01i", "max"),
            snowdepth=("snowdepth", "max"),
            Weather_Severity=("Weather_Severity", "max"),
            wxcodes=("wxcodes", "last"),
        )
    )

    logger.info("Lam sach thoi tiet: vao=%d, ra=%d", so_dong_vao, len(df_weather_gio))
    return df_weather_gio


# --- Hai ham giao dien cong khai bat buoc theo muc 5.2 ---

def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach bang du lieu tho (chuyen bay hoac thoi tiet).

    Tham so:
        df: bang du lieu tho can lam sach.

    Tra ve:
        Bang du lieu da lam sach, khong lam thay doi df truyen vao.

    Ngoai le:
        DuLieuHongError: khi bang rong hoac cot thieu toan bo gia tri.
        ThieuCotError: khi bang thieu cot bat buoc.
    """
    if df.empty:
        raise DuLieuHongError("Bang du lieu dau vao bi rong.")
    if "metar" in df.columns or "valid" in df.columns:
        return lam_sach_thoi_tiet(df)
    return lam_sach_chuyen_bay(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Thong ke so luong khuyet tat da xu ly giua hai bang truoc va sau khi lam sach.

    Tham so:
        truoc: bang du lieu truoc khi lam sach.
        sau: bang du lieu sau khi lam sach.

    Tra ve:
        Tu dien gom 4 khoa: gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.
    """
    cot_chung = [c for c in truoc.columns if c in sau.columns]
    gia_tri_thieu = max(0, int(truoc[cot_chung].isna().sum().sum() - sau[cot_chung].isna().sum().sum()))
    ban_ghi_trung = int(truoc.duplicated().sum())
    kieu_sai = sum(int(truoc[c].notna().sum()) for c in cot_chung if truoc[c].dtype != sau[c].dtype)

    danh_muc_chuan_hoa = 0
    if "CancellationCode" in truoc.columns:
        danh_muc_chuan_hoa += int(truoc["CancellationCode"].notna().sum())
    if "wxcodes" in truoc.columns:
        danh_muc_chuan_hoa += int(truoc["wxcodes"].notna().sum())

    return {
        "gia_tri_thieu": gia_tri_thieu,
        "ban_ghi_trung": ban_ghi_trung,
        "kieu_sai": kieu_sai,
        "danh_muc_chuan_hoa": danh_muc_chuan_hoa,
    }