#file này được dùng để test các chương trình trong lam_sach.py

#thật ra thì hàm đầu tiên ta viết là check jfk nhưng cnay thì ko có gì để check nên ta bỏ qua
#cái ta sẽ chekc là thong_ke_missing()

import pandas as pd
from pathlib import Path
import sys
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))
import pytest


from flight_weather.lam_sach import thong_ke_missing
from flight_weather.lam_sach import kiem_tra_trung 
from flight_weather.lam_sach import xu_ly_trung
from flight_weather.lam_sach import chuan_hoa_du_lieu
from flight_weather.lam_sach import loc_chuyen_khong_huy
from flight_weather.lam_sach import lam_sach
from flight_weather.lam_sach import tao_gio_khoi_hanh_utc


def test_thong_ke_missing():
    #tao du lieu mau
    df = pd.DataFrame({
        "DepDelay": [10, None, 20, None],
        "ArrDelay": [5, 10, None, 15],
        "Distance": [100, 200, 300, 400]
    })
    result = thong_ke_missing(df)
    # #check số lượng missing
    assert result.loc[
        result['column'] == 'DepDelay',
        'missing_count'
    ].iloc[0] == 2

    #check missing rate cua depdelay
    assert result.loc[
        result['column'] == 'DepDelay',
        'missing_rate'
    ].iloc[0] ==  50
    #assert condition: condition -> true: bth nothing, false: assertionerror 


def test_kiem_tr_trung_missing_cols():
    df = pd.DataFrame({
        "ORIGIN": ['JFK', 'LAX']
    })
    with pytest.raises(ValueError):
        kiem_tra_trung(df, subset=["DEST"])

def test_kiem_tra_trung():
    df = pd.DataFrame({
        "FlightDate": ["2023-01-01", "2023-01-01", "2023-01-01", "2023-01-02"],
        "Flight_Number": [100, 100, 200, 300],
        "ORIGIN": ["JFK", "JFK", "JFK", "JFK"],
        "DEST": ["LAX", "LAX", "ATL", "ORD"],
        "DEP_DELAY": [15, 20, 10, 5]
    })

    result = kiem_tra_trung(df, subset =["FlightDate", "Flight_Number", "ORIGIN", "DEST"] )
    assert result.tolist() == [False, True, False, False]
    assert result.sum() == 1



def test_xu_ly_trung():

    df = pd.DataFrame({
        "FlightDate": ["2023-01-01", "2023-01-01", "2023-01-01", "2023-01-02"],
        "Flight_Number": [100, 100, 200, 300],
        "ORIGIN": ["JFK", "JFK", "JFK", "JFK"],
        "DEST": ["LAX", "LAX", "ATL", "ORD"],
        "DEP_DELAY": [15, 20, 10, 5]
    })

    result = xu_ly_trung(
        df,
        subset=["FlightDate", "Flight_Number", "ORIGIN", "DEST"]
    )

    # Kiểm tra số dòng sau khi xóa
    assert len(result) == 3

    # Kiểm tra không còn duplicate theo subset
    assert xu_ly_trung(result,
        subset=["FlightDate", "Flight_Number", "ORIGIN", "DEST"]
    ).duplicated(
        subset=["FlightDate", "Flight_Number", "ORIGIN", "DEST"]
    ).sum() == 0


def test_chuan_hoa_du_lieu():
    df = pd.DataFrame({
        "FlightDate": ["2023-01-01", "2023-01-02"],
        "Reporting_Airline": [" aa ", "dl "],
        "Origin": [" jfk", "JFK "],
        "Dest": ["lax", " ATL "]
    })

    #luu ban goc lai
    df_original = df.copy(deep= True)

    result = chuan_hoa_du_lieu(
        df, 
        date_cols = ['FlightDate'],
        categorical_cols= ['Reporting_Airline', 'Origin', 'Dest']
    )
    #test 1 check dtype cua flightdate
    assert pd.api.types.is_datetime64_any_dtype(result['FlightDate'])

    #test 2 check ket qua chuan hoa
    assert result['Reporting_Airline'].tolist() == ['AA', 'DL']
    assert result['Origin'].tolist() == ['JFK','JFK']
    assert result["Dest"].tolist() == ['LAX', 'ATL']

    pd.testing.assert_frame_equal(df_original,df )

    
def test_loc_chuyen_khong_huy():
    df = pd.DataFrame({
        "Cancelled": [0, 1, 0],
        "DepDelay": [10, None, 20]
    })

    result = loc_chuyen_khong_huy(df)

    # Kiểm tra chỉ còn 2 chuyến không bị hủy
    assert len(result) == 2

    # Kiểm tra cả hai giá trị Cancelled đều bằng 0
    assert result["Cancelled"].tolist() == [0, 0]

    # Kiểm tra dữ liệu đầu vào vẫn có 3 dòng
    assert len(df) == 3


from flight_weather.lam_sach import lam_sach


def test_lam_sach():
    df = pd.DataFrame({
        "FlightDate": ["2023-01-01", "2023-01-02", "2023-01-03"],
        "Origin": [" jfk ", "LAX", "JFK"],
        "Dest": ["lax", "JFK", "atl"],
        "Reporting_Airline": ["aa", "dl", "b6"],
        "Cancelled": [0, 0, 1],
        "DepDelay": [10, 5, None]
    })

    df_goc = df.copy(deep=True)
    result = lam_sach(df)

    # Hai chuyến khởi hành từ JFK được giữ lại
    assert len(result) == 2

    # Mã sân bay đã được chuẩn hóa
    assert result["Origin"].tolist() == ["JFK", "JFK"]

    # Chuyến JFK bị hủy vẫn được giữ
    assert result["Cancelled"].tolist() == [0, 1]

    # Dữ liệu gốc không thay đổi
    pd.testing.assert_frame_equal(df, df_goc)


def test_tao_gio_khoi_hanh_utc():
    df = pd.DataFrame({
        "FlightDate": ["2023-01-08", "2023-07-08"],
        "CRSDepTime": [2200, 2200],
        "Cancelled": [0, 1]
    })

    df_goc = df.copy(deep=True)
    result = tao_gio_khoi_hanh_utc(df)

    # Mùa đông: 22h New York = 03h UTC ngày hôm sau
    assert result["scheduled_departure_utc"].iloc[0] == pd.Timestamp(
        "2023-01-09 03:00:00", tz="UTC"
    )

    # Mùa hè: 22h New York = 02h UTC ngày hôm sau
    assert result["scheduled_departure_utc"].iloc[1] == pd.Timestamp(
        "2023-07-09 02:00:00", tz="UTC"
    )

    # Giữ cả chuyến bị hủy và không thay đổi dữ liệu đầu vào
    assert result["Cancelled"].tolist() == [0, 1]
    pd.testing.assert_frame_equal(df, df_goc)



def test_gio_khong_hop_le():
    df = pd.DataFrame({
        "FlightDate": ["2023-01-08"],
        "CRSDepTime": [2365]
    })

    with pytest.raises(ValueError):
        tao_gio_khoi_hanh_utc(df)


def test_gio_2400():
    df = pd.DataFrame({
        "FlightDate": ["2023-01-08"],
        "CRSDepTime": [2400]
    })

    result = tao_gio_khoi_hanh_utc(df)

    # 24:00 ngày 08/01 = 00:00 ngày 09/01 tại New York
    assert result["scheduled_departure_utc"].iloc[0] == pd.Timestamp(
        "2023-01-09 05:00:00", tz="UTC"
    )


def test_gio_bi_thieu():
    df = pd.DataFrame({
        "FlightDate": ["2023-01-08"],
        "CRSDepTime": [None]
    })

    result = tao_gio_khoi_hanh_utc(df)

    assert pd.isna(result["scheduled_departure_utc"].iloc[0])