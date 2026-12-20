import pandas as pd



def loc_jfk(df: pd.DataFrame) -> pd.DataFrame:
    """ta Lọc các chuyến bay có origin từ jfk 
    (lưu ý là ta không xét các chuyến có arrival mà chỉ xét departure)
    và ta trả về một dataframe là các chuyến bay chỉ có jfk"""

    #check sự tồn tại của cột origin
    if "Origin" not in df.columns:
        raise ValueError("thiếu cột ORIGIN")
    #lọc các chuyến bay khởi hành từ jfk
    df_jfk = df[df['Origin'] == "JFK"]
    return df_jfk.copy()


def thong_ke_missing(df: pd.DataFrame) -> pd.DataFrame:
    """hàm này trả về một bảng cho biết mỗi cột thiếu bao nhiêu giá trị và missing_rate là  baon hiêu """
    missing_count = df.isna().sum()
    if len(df) > 0:
        missing_rate = (missing_count / len(df)) * 100
    else:
        missing_rate = missing_count.astype(float)
    result = pd.DataFrame({
        'column': missing_count.index,
        'missing_count': missing_count.values,
        'missing_rate': missing_rate.values
    })
    return result 


#series là bảng 1 chiều có gắn index nhãn cho từng loại
def kiem_tra_trung(df: pd.DataFrame, subset: list[str] | None = None) -> pd.Series: 
    """ta kiểm tra xem dữ liệu có bị trùng hay không, có một vài chuyến bay sẽ có thông tin rất giống nhau
    nhưng vì ta có tận 110 cột nên sẽ rất khó để có 2 dòng thông tin y hệt nhau nên ta sẽ lấy subset làm mốc kiểm tra"""
    #check xem các cột trong subset có tồn tại hay không
    if subset is not None:
        missing_cols = [col for col in subset if col not in df.columns]

        if missing_cols:
            raise ValueError(f"khong tim thay cac cot: {missing_cols}")
    #check các dòng trùng
    duplicate_mask = df.duplicated(subset= subset)
    return duplicate_mask

def xu_ly_trung(df, subset: list[str] | None = None, keep: str = 'first') -> pd.DataFrame:
    if keep not in ['first','last',False]:
        raise ValueError("keep is not legit")

    #drop cac duplicates
    df_clean = df.drop_duplicates(subset = subset, keep = keep)
    return df_clean


def chuan_hoa_du_lieu(df: pd.DataFrame,
                       date_cols: list[str] | None = None,
                         categorical_cols: list[str] | None = None)-> pd.DataFrame:

    df_clean = df.copy()

    if date_cols:
        for col in date_cols:
            df_clean[col] = pd.to_datetime(df_clean[col], errors = 'coerce')
            #ta chuyển từng cột liên quan đến ngày tháng sang ngày tháng tức dạng "2025-01-01" → ngày 01/01/2025

    if categorical_cols:
        for col in categorical_cols:
            df_clean[col] = (df_clean[col].astype("string").str.strip().str.upper())
            #chuyển về string có khoảng cách và upper lên hết 

    return df_clean 

def loc_chuyen_khong_huy(df: pd.DataFrame) -> pd.DataFrame:
    """trả về copy của các chuyến bay không bị huy"""
    if 'Cancelled' not in df.columns:
        raise ValueError("Thiếu cột cancelled")
    df_khong_huy = df[df['Cancelled'] == 0]
    return df_khong_huy.copy()


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Chuẩn hóa dữ liệu và chọn chuyến bay khởi hành từ JFK." """
    df_chuan_hoa = chuan_hoa_du_lieu(df, date_cols= ['FlightDate'], categorical_cols= ['Origin', "Dest", 'Reporting_Airline'])
    df_jfk = loc_jfk(df_chuan_hoa)
    return df_jfk


def tao_gio_khoi_hanh_utc(df: pd.DataFrame)-> pd.DataFrame:
    """chuyển thời điểm khởi hành từ giờ NY sang UTC"""
    df_clean = df.copy()

    #ta chuyển thời gian sang kiểu số,
    thoi_gian = pd.to_numeric(df_clean['CRSDepTime'], errors= 'raise')

    gio = thoi_gian // 100
    phut = thoi_gian %  100 

    """chúng ta cần kiểm tra giờ crsdeptike có hợp lệ không trước khi chuyển sang utc"""
    #check trước khi chuyển 
    gio_thong_thuong = (gio.between(0,23) & phut.between(0,59))
    hop_le = ((gio_thong_thuong | thoi_gian.eq(2400)) & thoi_gian.mod(1).eq(0))


    khong_hop_le = thoi_gian.notna() & ~ hop_le
    if khong_hop_le.any():
        raise ValueError("CRSDepTime chứa giá trị không hợp lệ")

    ngay_bay = pd.to_datetime(df_clean['FlightDate'])
    gio_local = (ngay_bay.dt.normalize() + pd.to_timedelta(gio * 60 + phut, unit = 'min'))
    df_clean['scheduled_departure_utc'] = (
        gio_local.dt.tz_localize("America/New_York", ambiguous = 'NaT', nonexistent= 'NaT').dt.tz_convert("UTC")
    )

    return df_clean


def chon_cot_de_phan_tich(df: pd.DataFrame) -> pd.DataFrame:
    cot_bts = [
        "Year", "Month", "DayOfWeek",
        "FlightDate", "Origin", "Dest",
        "Reporting_Airline", "DOT_ID_Reporting_Airline",
        "IATA_CODE_Reporting_Airline",
        "Flight_Number_Reporting_Airline", "Tail_Number",
        "CRSDepTime", "DepTime", "DepDelay",
        "DepDelayMinutes", "DepDel15", "Cancelled",
        "Diverted", "ArrDelay", "ArrDelayMinutes",
        "ArrDel15", "TaxiOut", "Distance",
        "CancellationCode", "CarrierDelay",
        "WeatherDelay", "NASDelay", "SecurityDelay",
        "LateAircraftDelay"
    ]
    cot_ghep = ['scheduled_departure_utc','weather_time_utc', 'weather_age_min']
    cot_trung_gian = [
        "p01i_trace", "wxcodes", "metar",
        "skyc1", "skyc2", "skyc3", "skyc4",
        "skyl1", "skyl2", "skyl3", "skyl4"
    ]
    cot_thoi_tiet = [
        "tmpf", "relh", "sknt",
        "p01i", "vsby", "gust"
    ]
    cot_can_giu = cot_bts + cot_ghep + cot_thoi_tiet + cot_trung_gian
    return df[cot_can_giu].copy()

def tao_dac_trung_thoi_gian(df: pd.DataFrame)-> pd.DataFrame:
    """tạo đặc trưng thời gian """

    df_clean = df.copy()
    # Giờ khởi hành dự kiến tại JFK
    df_clean["local_hour"] = (df_clean["CRSDepTime"] // 100) % 24

    #nam-thang:
    ngay_bay = pd.to_datetime(df_clean['FlightDate'])
    df_clean['month'] = ngay_bay.dt.strftime('%Y-%m')

    df_clean['weekday'] = df_clean['DayOfWeek']
    # Chuyến không bị hủy được đánh dấu True
    df_clean["eligible_departure"] = df_clean["Cancelled"] == 0

    # Nhóm tháng theo mùa
    mua_theo_thang = {
        12: "DJF", 1: "DJF", 2: "DJF",
        3: "MAM", 4: "MAM", 5: "MAM",
        6: "JJA", 7: "JJA", 8: "JJA",
        9: "SON", 10: "SON", 11: "SON",
    }
    df_clean['season'] = df_clean['Month'].map(mua_theo_thang)
    return df_clean

def tao_nhom_thoi_tiet(df: pd.DataFrame) -> pd.DataFrame:
    df_clean = df.copy()

    df_clean['rain_class'] = pd.Series(
        pd.NA, index = df_clean.index, dtype = 'string'
    )

    df_clean.loc[df_clean['p01i'] == 0, 'rain_class'] = "Khô"
    df_clean.loc[df_clean['p01i'] > 0, 'rain_class'] = 'Có mưa đo được'

    trace = (
        df_clean["p01i_trace"].astype("string")
        .str.lower().eq("true").fillna(False)
    )

    df_clean.loc[trace, "rain_class"] = "Vết"
    # Phân nhóm tầm nhìn (dặm)
    df_clean["visibility_band"] = pd.cut(
        df_clean["vsby"],
        bins=[0, 3, 6, float("inf")],
        labels=["< 3", "3 - < 6", "≥ 6"],
        right=False
    )

    # Phân nhóm tốc độ gió (knot)
    df_clean["wind_band"] = pd.cut(
        df_clean["sknt"],
        bins=[0, 10, 20, float("inf")],
        labels=["< 10", "10 - < 20", "≥ 20"],
        right=False
    )

    return df_clean

def tao_tran_may(df: pd.DataFrame) -> pd.DataFrame:
    df_clean = df.copy()
    cac_tang = []

    co_thong_tin = pd.Series(False, index=df_clean.index)
    co_tran = pd.Series(False, index=df_clean.index)

    for i in range(1, 5):
        ma_may = df_clean[f"skyc{i}"].astype("string").str.strip()
        do_cao = pd.to_numeric(df_clean[f"skyl{i}"], errors ='coerce')

        la_tran = ma_may.isin(["BKN", "OVC", "VV"])

        co_thong_tin |= ma_may.isin(
            ["CLR", "FEW", "SCT", "BKN", "OVC", "VV"]
        )
        co_tran |= la_tran

        cac_tang.append(do_cao.where(la_tran))

    tran_may = pd.concat(cac_tang, axis=1).min(axis=1 )

    df_clean["tran_may_ft"] = tran_may.mask(
        co_thong_tin & ~co_tran, 99999
    )

    return df_clean
def tao_hien_tuong_thoi_tiet(df: pd.DataFrame) -> pd.DataFrame:
    """Tạo các cột mô tả hiện tượng thời tiết từ METAR."""

    df_clean = df.copy()

    metar = (
        df_clean["metar"].astype("string")
        .str.split(r"\bRMK\b", n=1, regex=True)
        .str[0]
    )

    ma_hien_tuong = {
        "ht_dong": "TS",
        "ht_tuyet": "SN|PL",
        "ht_mua_dong_bang": "FZRA|FZDZ",
        "ht_mua": "RA|DZ",
        "ht_suong_mu": r"\b(?:FG|VCFG)\b",
        "ht_mu_nhe": r"\bBR\b",
        "ht_khoi_mu": r"\b(?:HZ|FU)\b",
    }

    for cot, mau in ma_hien_tuong.items():
        df_clean[cot] = metar.str.contains(
            mau, regex=True
        ).astype("Int64")

    return df_clean

COT_CUOI = ["FlightDate","Origin","Dest","Reporting_Airline","DOT_ID_Reporting_Airline","IATA_CODE_Reporting_Airline","Flight_Number_Reporting_Airline","Tail_Number","CRSDepTime","DepTime","DepDelay","DepDelayMinutes","DepDel15","Cancelled","Diverted","ArrDelay","ArrDelayMinutes","ArrDel15","TaxiOut","Distance","CancellationCode","CarrierDelay","WeatherDelay","NASDelay","SecurityDelay","LateAircraftDelay","scheduled_departure_utc","local_hour","month","weekday","season","eligible_departure","weather_time_utc","p01i","sknt","vsby","rain_class","tmpf","relh","gust","tran_may_ft","ht_dong","ht_tuyet","ht_mua_dong_bang","ht_mua","ht_suong_mu","ht_mu_nhe","ht_khoi_mu","weather_age_min","visibility_band","wind_band"]

def chuan_bi_phan_tich(df: pd.DataFrame) -> pd.DataFrame:
    df = chon_cot_de_phan_tich(df)
    df = tao_dac_trung_thoi_gian(df)
    df = tao_nhom_thoi_tiet(df)
    df = tao_tran_may(df)
    df = tao_hien_tuong_thoi_tiet(df)
    return df[COT_CUOI].copy()