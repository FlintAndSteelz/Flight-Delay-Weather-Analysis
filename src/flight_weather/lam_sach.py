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