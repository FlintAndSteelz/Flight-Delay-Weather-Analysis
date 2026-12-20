import pandas as pd


def bo_sung_cot_thoi_gian(df: pd.DataFrame) -> pd.DataFrame:
    """bổ sung year và month từ Flight date """
    df_clean = df.copy()
    if "Year" not in df_clean.columns or 'Month' not in df_clean.columns:
        ngay_bay = pd.to_datetime(df_clean['FlightDate'], errors = 'raise')

        if "Year" not in df_clean.columns:
            df_clean["Year"] = ngay_bay.dt.year

        if "Month" not in df_clean.columns:
            df_clean["Month"] = ngay_bay.dt.month

    return df_clean

def dem_chuyen_theo_nam(df: pd.DataFrame, nhom = None) -> pd.DataFrame:
    """đếm số chuyến KO bị hủy theo năm"""
    if nhom is None:
        nhom = ['Year']
    if "Year" not in df.columns or ("Month" in nhom and "Month" not in df.columns):
        df = bo_sung_cot_thoi_gian(df)
    df_ko_huy = df.loc[df['Cancelled'] == 0]

    ket_qua = (
        df_ko_huy.groupby(nhom)
        .agg(
            so_chuyen = ('Year', 'size'),
            so_chuyen_co_thong_tin = ('DepDel15', 'count'),
            so_chuyen_cham = ('DepDel15', 'sum'),
            phut_cham_tb = ("DepDelayMinutes", 'mean'),
            phut_cham_trung_vi = ('DepDelayMinutes', 'median'),
            phut_cham_p90= ('DepDelayMinutes', lambda x: x.quantile(0.9)) #Đánh giá ngưỡng của nhóm 10% chuyến trễ nhất
            #ta dùng p90 vì có thể có những chuyến trễ rất nhiều sẽ làm kéo giá trị trung bình lên nhưng nó sẽ ít ảnh 
            #hưởng đến p90
        ).reset_index()
    )

    ket_qua["ty_le_cham_pct"] = (ket_qua['so_chuyen_cham']/ ket_qua['so_chuyen_co_thong_tin']) * 100

    n = ket_qua['so_chuyen_co_thong_tin']
    p = ket_qua['so_chuyen_cham'] / n
    z = 1.96

    """ 
    Phần này là công thức tin cậy wilson: 
    mau_so = 1 + z ** 2 / n
    +n càng lớn thì mau_so càng gần 1
    +n cảng nhỏ thì mức hiệu chỉnh sẽ càng lớn

    tam = (p + z**2 / (2*n)) / mau_so
    đây là trung điểm của khoảng tin cậy. Wilson hiệu chỉnh tỉ lệ quan sát p nhẹ về phía 0.5
    

    bien = z * (p*(1-p)/n + z**2/(4*n**2))**0.5 / mau_so
    biểu thị khoảng cách từ tâm đến hai giới hạn của khoảng tin cậy. Mẫu càng lớn thì
    biên sai số càng nhỏ 
    """

    mau_so = 1 + z**2 / n
    tam = (p + z**2 / (2*n)) / mau_so
    bien  = z * (p*(1-p)/n + z**2/(4*n **2)) ** 0.5 / mau_so

    ket_qua['ci95_duoi'] = (tam-bien) * 100
    ket_qua['ci95_tren'] = (tam+bien)  * 100

    return ket_qua


#tiếp theo chúng ta phân tích chất lượng phép thời tiết vào bts
def chat_luong_ghep_theo_thang(df: pd.DataFrame) -> pd.DataFrame:
    """Thống kê chuyến được ghép thời tiết vào tháng"""
    df = bo_sung_cot_thoi_gian(df)
    ket_qua = (df.groupby(['Year', 'Month'])
               .agg(
                   so_chuyen = ('Year', 'size'),
                   so_chuyen_ghep_duoc = ('weather_time_utc', 'count')
               ).reset_index()
            )

    ket_qua['so_chuyen_chua_ghep'] = (ket_qua['so_chuyen'] - ket_qua['so_chuyen_ghep_duoc'])
    ket_qua['ty_le_ghep_pct'] = (ket_qua['so_chuyen_ghep_duoc'] / ket_qua['so_chuyen']) * 100
    return ket_qua


def phan_phoi_khoang_tre(df: pd.DataFrame) -> pd.DataFrame:
    """Thống kê số chuyến theo mức trễ khởi hành"""
    df_ko_huy = df.loc[df['Cancelled'] == 0].copy()
    df_ko_huy = df_ko_huy.dropna(subset=['DepDelayMinutes'])

    khoang_tre = pd.cut(
        df_ko_huy['DepDelayMinutes'],
        bins = [-1,0,14,29,59, 119, 239, float('inf')],
        labels = [
            'Đúng giờ/sớm','1-14','15-29','30-59',
            '60-119','120-239','>=240 phút'
        ]
    )

    ket_qua = khoang_tre.value_counts(sort = False).reset_index()
    ket_qua.columns = ['khoang_tre','so_chuyen']

    ket_qua['ti_trong_pct'] =  (ket_qua['so_chuyen'] / len(df_ko_huy)) * 100
    return ket_qua


def bang_thong_tin_co_ban(df: pd.DataFrame)-> dict[str, pd.DataFrame]:
    """tạo các bảng thống kê thông tin cơ bản """
    cac_bang = {
        "theo_nam": dem_chuyen_theo_nam(df, nhom=["Year"]),
        "theo_thang": dem_chuyen_theo_nam(df, nhom=['Month']),
        "theo_gio": dem_chuyen_theo_nam(df, nhom=['local_hour']),
        "theo_thu": dem_chuyen_theo_nam(df, nhom=["weekday"]),
        "theo_mua": dem_chuyen_theo_nam(df, nhom =['season']),
        "theo_hang": dem_chuyen_theo_nam(df, nhom=['Reporting_Airline']),
    }
    return cac_bang