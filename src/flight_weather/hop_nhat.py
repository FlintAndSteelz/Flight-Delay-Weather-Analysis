import pandas as pd


def ghep_bts_va_iem(df_bts: pd.DataFrame,df_iem: pd.DataFrame) -> pd.DataFrame:
    """ghép chuyến bay jfk với trạm đo thời tiết với khung giờ gần nhất trước giờ bay không qua 60 phút"""

    #nếu có time bị thiếu
    if df_bts["scheduled_departure_utc"].isna().any():
        raise ValueError("BTS có thời điểm khởi hành UTC bị thiếu")

    if df_iem["weather_time_utc"].isna().any():
        raise ValueError("IEM có thời điểm quan trắc UTC bị thiếu")

    #sắp giờ theo utc từ cũ đến mới
    bts_sorted = df_bts.sort_values("scheduled_departure_utc") 
    iem_sorted = df_iem.sort_values("weather_time_utc")

    df_ghep = pd.merge_asof(
        bts_sorted,
        iem_sorted,
        left_on= 'scheduled_departure_utc', #bts dùng giờ đã được chuyển từ NY sang UTC để ghpeps
        right_on = 'weather_time_utc',#iem thì cũng dùng giờ utc để ghép 
        direction = 'backward',  #ta chọn quan trắc gần nhất và trước khi bay
        tolerance = pd.Timedelta('60min') #và thời gian ghép không lệch quá 60p
    )
    df_ghep["weather_age_min"] = (
        df_ghep["scheduled_departure_utc"]
        - df_ghep["weather_time_utc"]
    ).dt.total_seconds() / 60
    return df_ghep