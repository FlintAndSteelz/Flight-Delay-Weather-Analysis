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
    categorical_cols: list[str] | None = None
    )-> pd.DataFrame:


    df_clean = df.copy()

    if date_cols:
        for col in date_cols:
            df_clean[col] = pd.to_datetime(df_clean[col], errors = 'coerce')
            #ta chuyển từng cột liên quan đến ngày tháng sang ngày tháng
            df_clean[col] = pd.to_datetime(df_clean[col], errors = 'coerce')

    if categorical_cols:
        for col in categorical_cols:
            df_clean[col] = (df_clean[col].astype("string").str.strip().str.upper())

    return df_clean 