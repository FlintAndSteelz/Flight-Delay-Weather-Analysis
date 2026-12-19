"""Làm sạch BTS và IEM theo phương án 3, trước khi ghép hai nguồn."""

import pandas as pd

from .cau_hinh import doc_cau_hinh
from .lop_co_so import DuLieuHongError, NguonDuLieu

# Tên và thứ tự 25 cột BTS gốc. Ba cột cuối là phần mở rộng.
COT_BTS = (
    "FlightDate", "Reporting_Airline", "Flight_Number_Reporting_Airline",
    "Tail_Number", "Origin", "Dest", "CRSDepTime", "DepTime", "DepDelay",
    "DepDelayMinutes", "DepDel15", "DepTimeBlk", "TaxiOut", "Cancelled",
    "CancellationCode", "Diverted", "Distance", "CarrierDelay",
    "WeatherDelay", "NASDelay", "SecurityDelay", "LateAircraftDelay",
    "ArrDelay", "ArrDel15", "WheelsOff",
)
COT_MA_MAY = ("skyc1", "skyc2", "skyc3", "skyc4")
COT_CAO_MAY = ("skyl1", "skyl2", "skyl3", "skyl4")

# 15 cột thời tiết chính và 8 cột mô tả 4 tầng mây.
COT_IEM = (
    "station", "valid", "tmpf", "dwpf", "relh", "drct", "sknt", "gust",
    "peak_wind_gust", "vsby", "p01i", "alti", "snowdepth", "wxcodes", "metar",
    *COT_MA_MAY, *COT_CAO_MAY,
)
KHOA_IEM = ["station", "valid"]
SO_DO_IEM = (
    "tmpf", "dwpf", "relh", "drct", "sknt", "gust", "peak_wind_gust",
    "vsby", "p01i", "alti", "snowdepth", *COT_CAO_MAY,
)


def _dem(mat_na: pd.Series) -> int:
    """Đếm số ô hoặc số dòng thỏa một điều kiện."""
    return int(mat_na.sum())


class LamSachDuLieu:
    """Dùng cấu hình hiện hành và lưu số đếm tại thời điểm xử lý từng lỗi."""

    def __init__(self, cau_hinh: dict) -> None:
        self.cau_hinh = cau_hinh

    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tạo bản sao các cột cần dùng, nhận diện nguồn qua tên cột."""
        la_bts = "FlightDate" in df.columns or "CRSDepTime" in df.columns
        la_iem = "station" in df.columns or "valid" in df.columns
        if la_bts == la_iem:
            raise DuLieuHongError("Cần một bảng BTS hoặc một bảng IEM.")

        if la_bts:
            nguon, cot = "bts", COT_BTS
        else:
            nguon, cot = "iem", COT_IEM
        quy_tac = self.cau_hinh["inspect"][nguon]
        NguonDuLieu.kiem_tra_cot(df, list(cot))
        bang = df.loc[:, list(cot)].copy().reset_index(drop=True)

        # Chụp mặt nạ trùng BTS trên giá trị gốc trước khi ép kiểu.
        # Hai giá trị sai khác nhau có thể cùng biến thành NA sau khi ép kiểu.
        trung_bts = bang.duplicated() if la_bts else None
        dem = {
            "gia_tri_thieu": 0,
            "ban_ghi_trung": 0,
            "kieu_sai": 0,
            "danh_muc_chuan_hoa": 0,
        }

        # Đếm các ô thiếu trong phạm vi 25/23 cột và chuẩn hóa thành pd.NA.
        # Số 0 luôn được giữ. Chuỗi chỉ có khoảng trắng được xem như ô trống.
        ky_hieu_thieu = {s.strip().upper() for s in quy_tac["ky_hieu_thieu"]} | {""}
        for ten in cot:
            goc = bang[ten]
            thieu = goc.isna()
            if not pd.api.types.is_numeric_dtype(goc):
                chuoi = goc.astype("string").str.strip().str.upper()
                thieu = thieu | chuoi.isin(ky_hieu_thieu)
            dem["gia_tri_thieu"] += _dem(thieu)
            bang[ten] = goc.mask(thieu)

        if la_bts:
            self._bts(bang, quy_tac, dem)
            dem["ban_ghi_trung"] = _dem(trung_bts)
            bang = bang.loc[~trung_bts]
            cot_thiet_yeu = ["thoi_diem_khoi_hanh_du_kien", "Origin", "Dest"]
        else:
            self._iem(bang, quy_tac, dem)
            cot_thiet_yeu = KHOA_IEM

        # Dòng thiếu khóa không thể ghép đúng. Các ô đo thiếu vẫn được giữ.
        thieu_khoa = bang[cot_thiet_yeu].isna().any(axis=1)
        bang = bang.loc[~thieu_khoa]
        if la_bts:
            # Lọc sau khi chuẩn hóa mã và loại dòng thiếu khóa để tránh đếm hai lần.
            du_an = self.cau_hinh["project"]
            cot_loc = "Origin" if du_an["flight_direction"] == "departures" else "Dest"
            san_bay = du_an["airport"].strip().upper()
            anh_xa = self.cau_hinh["cleaning"]["chuan_hoa_ma_san_bay"]
            san_bay = anh_xa.get(san_bay, san_bay)
            dung_san_bay = bang[cot_loc].eq(san_bay)
            bang = bang.loc[dung_san_bay]
            bang.attrs["so_dong_ngoai_pham_vi"] = _dem(~dung_san_bay)
        else:
            # Một quan trắc cho mỗi (trạm, thời điểm). Ưu tiên dòng đầy đủ
            # số đo, kể cả mã mưa vết. Khi bằng điểm, giữ dòng đến trước.
            day_du = bang[list(SO_DO_IEM)].notna()
            day_du["p01i"] = day_du["p01i"] | bang["mua_vet"].fillna(False)
            so_o_hop_le = day_du.sum(axis=1)
            thu_tu = so_o_hop_le.sort_values(ascending=False, kind="stable")
            xep = bang.loc[thu_tu.index]
            trung_iem = xep.duplicated(KHOA_IEM)
            dem["ban_ghi_trung"] = _dem(trung_iem)
            bang = xep.loc[~trung_iem].sort_index()

        bang = bang.reset_index(drop=True)
        # Metadata cho phép lấy thống kê sau khi reset index và loại dòng.
        bang.attrs["thong_ke_lam_sach"] = dem
        bang.attrs["so_dong_thieu_khoa"] = _dem(thieu_khoa)
        return bang

    def _ma(self, bang, ten, dem, anh_xa=None) -> None:
        """Bỏ khoảng trắng, viết hoa và áp dụng ánh xạ mã trong YAML."""
        goc = bang[ten].astype("string")
        sach = goc.str.strip().str.upper()
        if anh_xa:
            sach = sach.replace(anh_xa)
        dem["danh_muc_chuan_hoa"] += _dem((goc != sach).fillna(False))
        bang[ten] = sach

    @staticmethod
    def _gan_gia_tri(bang, ten, sach, dem) -> None:
        """Đếm ô có giá trị gốc nhưng sai kiểu hoặc sai miền hợp lệ."""
        dem["kieu_sai"] += _dem(bang[ten].notna() & sach.isna())
        bang[ten] = sach

    def _bts(self, bang, quy_tac, dem) -> None:
        """Chuẩn hóa mã, ngày, giờ HHMM và các chỉ số chuyến bay."""
        anh_xa = self.cau_hinh["cleaning"]["chuan_hoa_ma_san_bay"]
        for ten in ("Origin", "Dest"):
            self._ma(bang, ten, dem, anh_xa)
        for ten in ("Reporting_Airline", "Tail_Number", "CancellationCode", "DepTimeBlk"):
            self._ma(bang, ten, dem)

        ngay = pd.to_datetime(
            bang["FlightDate"], format=quy_tac["dinh_dang_thoi_gian"], errors="coerce"
        )
        self._gan_gia_tri(bang, "FlightDate", ngay, dem)

        # Giữ HHMM dạng số nguyên. 2400 là 00:00 của ngày kế tiếp.
        # Chỉ giờ dự kiến được ghép với FlightDate vì giờ thực có thể qua ngày.
        for ten in ("CRSDepTime", "DepTime", "WheelsOff"):
            gio = pd.to_numeric(bang[ten], errors="coerce")
            trong_khoang = gio.between(0, 2359)
            la_so_nguyen = gio % 1 == 0
            phut_hop_le = gio % 100 < 60
            gio_qua_dem = gio == 2400
            hop_le = (trong_khoang & la_so_nguyen & phut_hop_le) | gio_qua_dem
            sach = gio.where(hop_le).astype("Int64")
            self._gan_gia_tri(bang, ten, sach, dem)
        gio = bang["CRSDepTime"]
        phan_gio = gio // 100
        phan_phut = gio % 100
        so_phut = phan_gio * 60 + phan_phut
        bang["thoi_diem_khoi_hanh_du_kien"] = ngay + pd.to_timedelta(
            so_phut.astype("float64"), unit="min"
        )

        # DepDelay và ArrDelay có thể âm. Không điền độ trễ cho chuyến hủy.
        cot_co = ("DepDel15", "ArrDel15", "Cancelled", "Diverted")
        cot_khong_am = (
            "DepDelayMinutes", "TaxiOut", "Distance", "CarrierDelay",
            "WeatherDelay", "NASDelay", "SecurityDelay", "LateAircraftDelay",
        )
        for ten in ("DepDelay", "ArrDelay", *cot_co, *cot_khong_am):
            so = pd.to_numeric(bang[ten], errors="coerce").replace(
                [float("inf"), float("-inf")], pd.NA
            )
            if ten in cot_co:
                so = so.where(so.isin([0, 1])).astype("Int8")
            if ten in cot_khong_am:
                so = so.where(so.ge(0))
            self._gan_gia_tri(bang, ten, so, dem)
        # Số hiệu dùng để nhận diện, giữ dạng chuỗi.
        bang["Flight_Number_Reporting_Airline"] = (
            bang["Flight_Number_Reporting_Airline"].astype("string").str.strip()
        )

    def _iem(self, bang, quy_tac, dem) -> None:
        """Chuẩn hóa quan trắc và tính trần mây từ các tầng có độ cao."""
        anh_xa = self.cau_hinh["cleaning"]["chuan_hoa_ma_san_bay"]
        self._ma(bang, "station", dem, anh_xa)
        for ten in ("wxcodes", *COT_MA_MAY):
            self._ma(bang, ten, dem)
        gio = pd.to_datetime(
            bang["valid"], format=quy_tac["dinh_dang_thoi_gian"], errors="coerce"
        )
        self._gan_gia_tri(bang, "valid", gio, dem)

        # Mưa vết có cờ riêng. p01i chỉ biểu diễn số đo bằng inch.
        mua_vet = self.cau_hinh["cleaning"]["ky_hieu_mua_vet"].strip().upper()
        gia_tri_mua = bang["p01i"].astype("string").str.strip().str.upper()
        la_mua_vet = (gia_tri_mua == mua_vet).fillna(False)
        bang.loc[la_mua_vet, "p01i"] = pd.NA

        for ten in SO_DO_IEM:
            so = pd.to_numeric(bang[ten], errors="coerce").replace(
                [float("inf"), float("-inf")], pd.NA
            )
            if ten in ("relh", "drct"):
                gioi_han = 100 if ten == "relh" else 360
                so = so.where(so.between(0, gioi_han))
            elif ten not in ("tmpf", "dwpf"):
                so = so.where(so.ge(0))
            self._gan_gia_tri(bang, ten, so, dem)
        co_thong_tin_mua = la_mua_vet | bang["p01i"].notna()
        bang["mua_vet"] = la_mua_vet.where(co_thong_tin_mua)

        # Trần mây là độ cao thấp nhất của BKN, OVC hoặc VV.
        # Các tầng FEW/SCT vẫn được giữ để nghiên cứu độ che phủ.
        do_cao_tinh_tran = pd.DataFrame(index=bang.index)
        for cot_ma, cot_cao in zip(COT_MA_MAY, COT_CAO_MAY):
            tinh_tran = bang[cot_ma].isin(["BKN", "OVC", "VV"])
            do_cao_tinh_tran[cot_cao] = bang[cot_cao].where(tinh_tran)
        bang["tran_may_ft"] = do_cao_tinh_tran.min(axis=1)


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Giao diện công khai của đề, dùng cau_hinh.yaml ở gốc dự án."""
    return LamSachDuLieu(doc_cau_hinh()).xu_ly(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Lấy bốn bộ đếm của phép làm sạch từ bảng sau.

    Nếu metadata bị mất, chạy lại với YAML mặc định và đối chiếu dữ liệu.
    """
    dem = sau.attrs.get("thong_ke_lam_sach")
    if dem is None:
        du_kien = lam_sach(truoc)
        if not sau.equals(du_kien):
            raise ValueError("Bảng sau không khớp kết quả làm sạch với YAML mặc định.")
        dem = du_kien.attrs["thong_ke_lam_sach"]
    return dict(dem)
