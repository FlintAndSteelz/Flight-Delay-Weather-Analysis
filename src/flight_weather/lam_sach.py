"""Chuẩn hóa từng nguồn, sau đó ghép theo sân bay và thời điểm UTC."""

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import DuLieuError, _kiem_tra_cot


class BoLamSach:
    """Xử lý lỗi và lưu số đếm tại thời điểm sửa từng ô.

    Tham so:
        cau_hinh: quy tắc cho hai nguồn.
    Tra ve:
        Đối tượng làm sạch và ghép.
    Ngoai le:
        DuLieuError: khi nguồn không có dữ liệu hợp lệ.
    """

    def __init__(self, cau_hinh: CauHinh) -> None:
        self.ch = cau_hinh

    def _ma(self, bang, ten, dem):
        goc = bang[ten].astype("string")
        # Tối ưu: chuẩn hóa trên tập giá trị duy nhất rồi map lại
        duy_nhat = goc.dropna().unique()
        bang_anh_xa = {
            v: v.strip().upper() for v in duy_nhat
        }
        if ten in ("Origin", "Dest", "station"):
            ma_sb = self.ch["ma_san_bay"]
            bang_anh_xa = {k: ma_sb.get(v, v) for k, v in bang_anh_xa.items()}
        sach = goc.map(bang_anh_xa).astype("string")
        dem["danh_muc_chuan_hoa"] += int((goc != sach).sum())
        bang[ten] = sach

    @staticmethod
    def _gan_gia_tri(bang, ten, sach, dem):
        dem["kieu_sai"] += int((bang[ten].notna() & sach.isna()).sum())
        bang[ten] = sach

    def _chuan_hoa(self, bang, qt, dem):
        tap_thieu = set(qt["thieu"])
        for ten in bang:
            goc = bang[ten]
            if not pd.api.types.is_numeric_dtype(goc):
                duy_nhat = goc.dropna().unique()
                la_thieu = {
                    v for v in duy_nhat if str(v).strip().upper() in tap_thieu
                }
                if la_thieu:
                    thieu = goc.isin(la_thieu)
                    dem["gia_tri_thieu"] += int(thieu.sum())
                    bang[ten] = goc.mask(thieu)
            if ten in qt["ma"]:
                self._ma(bang, ten, dem)
            if ten == "wxcodes":
                ma_loi = bang[ten].isin(qt["ma_loi"])
                self._gan_gia_tri(bang, ten, bang[ten].mask(ma_loi), dem)
            if ten == "p01i":
                vet = bang[ten].astype("string").str.strip().str.upper().eq(qt["mua_vet"])
                bang["mua_vet"] = vet.fillna(False)
                bang[ten] = bang[ten].mask(vet.fillna(False))
            if ten in qt["so"]:
                so = pd.to_numeric(bang[ten], errors="coerce").astype(float)
                so = so.where(np.isfinite(so))
                if ten in qt["khong_am"]:
                    so = so.where(so.ge(0))
                if ten in ("Cancelled", "Diverted"):
                    so = so.where(so.isin([0, 1]))
                if ten == "relh":
                    so = so.where(so.between(0, 100))
                self._gan_gia_tri(bang, ten, so, dem)

    def _bts(self, bang, dem):
        ngay = pd.to_datetime(
            bang.FlightDate, format=self.ch["bts"]["dinh_dang"], errors="coerce"
        )
        self._gan_gia_tri(bang, "FlightDate", ngay, dem)
        gio = pd.to_numeric(bang.CRSDepTime, errors="coerce").astype(float)
        hop_le = (gio.between(0, 2359) & (gio % 1 == 0) & (gio % 100 < 60)) | gio.eq(2400)
        gio = gio.where(hop_le)
        self._gan_gia_tri(bang, "CRSDepTime", gio, dem)
        # 2400 là 00:00 ngày kế tiếp. DST không xác định thì bỏ khóa và ghi nhật ký.
        dia_phuong = ngay.dt.normalize() + pd.to_timedelta(
            gio // 100 * 60 + gio % 100, unit="min"
        )
        utc = dia_phuong.dt.tz_localize(
            self.ch["pham_vi"]["mui_gio"], ambiguous="NaT", nonexistent="NaT"
        ).dt.tz_convert("UTC")
        dem["kieu_sai"] += int((dia_phuong.notna() & utc.isna()).sum())
        bang["scheduled_departure_utc"] = utc.astype("datetime64[ns, UTC]")
        bang["local_hour"] = dia_phuong.dt.hour
        bang["DepDelayMinutes"] = bang.DepDelay.clip(lower=0).where(bang.Cancelled.eq(0))

    def _iem(self, bang, dem):
        gio = pd.to_datetime(
            bang.valid,
            format=self.ch["iem"]["dinh_dang"],
            utc=True,
            errors="coerce",
            dayfirst=False,
        )
        self._gan_gia_tri(bang, "valid", gio.astype("datetime64[ns, UTC]"), dem)
        qt = self.ch["iem"]
        cac_tang = []
        co_tran = pd.Series(False, index=bang.index)
        co_tin = co_tran.copy()
        for i in range(1, 5):
            ma = bang[f"skyc{i}"]
            la_tran = ma.isin(qt["ma_tran_may"])
            co_tran |= la_tran
            co_tin |= ma.isin(qt["khong_tran"])
            cac_tang.append(bang[f"skyl{i}"].where(la_tran))
        bang["tran_may_ft"] = pd.concat(cac_tang, axis=1).min(axis=1)
        bang["khong_tran"] = co_tin & ~co_tran
        # Chỉ xem phần trước RMK, không dùng ghi chú về hiện tượng đã kết thúc.
        metar = bang.metar.astype("string").str.upper().str.split(r"\bRMK\b", n=1).str[0]
        mau = (
            r"(?:^|\s)((?:\+|-|VC)?(?:MI|PR|BC|DR|BL|SH|TS|FZ)?"
            r"(?:DZ|RA|SN|SG|IC|PL|GR|GS|UP|BR|FG|FU|VA|DU|SA|HZ|PY|PO|SQ|FC|SS|DS)+"
            r"|(?:VC)?TS)(?=\s|$)"
        )
        wx = bang.wxcodes.fillna(metar.str.findall(mau).str.join(" "))
        hien_tuong = pd.Series("Khác", index=bang.index, dtype="string").where(wx.notna())
        hien_tuong.loc[wx.eq("")] = "Không ghi nhận hiện tượng"
        for nhan, mau_nhom in reversed(qt["hien_tuong"].items()):
            hien_tuong.loc[wx.str.contains(mau_nhom, na=False)] = nhan
        bang["hien_tuong"] = hien_tuong

    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        """Làm sạch bản sao và ghi riêng số dòng bị loại theo lý do.

        Tham so:
            df: một bảng BTS hoặc IEM chưa làm sạch.
        Tra ve:
            Bảng sạch có thống kê trong attrs.
        Ngoai le:
            ThieuCotError: thiếu cột bắt buộc.
            DuLieuError: bảng rỗng hoặc không còn khóa hợp lệ.
        """
        if df.empty:
            raise DuLieuError("Bảng dữ liệu rỗng")
        iem = "station" in df or "valid" in df
        ten = "iem" if iem else "bts"
        qt = self.ch[ten]
        _kiem_tra_cot(df, qt["bat_buoc"], ten)
        cot = qt["ma"] + qt["so"] + qt["khac"]
        bang = df.reindex(columns=cot).copy().reset_index(drop=True)
        dem = dict.fromkeys(
            ["gia_tri_thieu", "ban_ghi_trung", "kieu_sai", "danh_muc_chuan_hoa"], 0
        )
        self._chuan_hoa(bang, qt, dem)
        if iem:
            self._iem(bang, dem)
            khoa = ["station", "valid"]
        else:
            self._bts(bang, dem)
            khoa = [
                "Origin",
                "Dest",
                "Reporting_Airline",
                "scheduled_departure_utc",
                "Cancelled",
            ]
        # Đếm ô vốn trống ở các khóa bị loại, tránh đếm lại giá trị sai kiểu.
        nguon_khoa = ["station", "valid"] if iem else qt["bat_buoc"]
        for c in nguon_khoa:
            if c != "DepDelay":
                dem["gia_tri_thieu"] += int(df[c].isna().sum())
        thieu = bang[khoa].isna().any(axis=1)
        hop_le = bang.loc[~thieu].copy()
        if iem:
            du = hop_le[qt["so"]].notna()
            du["p01i"] |= hop_le.mua_vet
            du["metar"] = hop_le.metar.notna()
            hop_le = hop_le.loc[
                du.sum(axis=1).sort_values(ascending=False, kind="stable").index
            ]
            trung = hop_le.duplicated(khoa)
            pham_vi = hop_le.station.eq(self.ch.san_bay)
        else:
            nam = hop_le.FlightDate.dt.year.between(*self.ch["pham_vi"]["nam"])
            pham_vi = hop_le.Origin.eq(self.ch.san_bay) & nam
            # Chỉ dò trùng sau khi đã lọc phạm vi để tiết kiệm thời gian & RAM
            trung = pd.Series(False, index=hop_le.index)
            trong_pham_vi = hop_le.loc[pham_vi]
            trung.loc[trong_pham_vi.index] = trong_pham_vi.duplicated(cot)
        dem["ban_ghi_trung"] = int(trung.sum())
        sach = hop_le.loc[~trung & pham_vi].sort_index().reset_index(drop=True)
        if sach.empty:
            raise DuLieuError(
                f"{ten} không còn dòng hợp lệ, kiểm tra {', '.join(khoa)} và phạm vi"
            )
        if iem:
            sach = sach.rename(columns={"valid": "weather_time_utc"})
            sach = sach.drop(
                columns=["wxcodes", "metar", *[f"sky{c}{i}" for c in "cl" for i in range(1, 5)]]
            )
        sach.attrs.update(
            thong_ke_lam_sach=dem,
            so_dong_tho=len(df),
            thieu_khoa=int(thieu.sum()),
            ngoai_pham_vi=int((~trung & ~pham_vi).sum()),
        )
        return sach

    def ghep(self, bts: pd.DataFrame, iem: pd.DataFrame) -> pd.DataFrame:
        """Ghép trái với quan trắc cùng trạm gần nhất tại hoặc trước giờ bay.

        Tham so:
            bts: bảng chuyến bay sạch.
            iem: bảng quan trắc sạch.
        Tra ve:
            Một dòng cho mỗi chuyến, gồm tuổi quan trắc theo phút.
        Ngoai le:
            DuLieuError: trùng khóa phải hoặc thay đổi số chuyến.
        """
        trai, phai = "scheduled_departure_utc", "weather_time_utc"
        _kiem_tra_cot(bts, ["Origin", trai])
        _kiem_tra_cot(iem, ["station", phai])
        if iem.duplicated(["station", phai]).any():
            raise DuLieuError("IEM trùng station, weather_time_utc")
        if bts[trai].isna().any() or iem[phai].isna().any():
            raise DuLieuError(f"Thiếu {trai} hoặc {phai}")
        ket_qua = pd.merge_asof(
            bts.sort_values(trai, kind="stable"),
            iem.sort_values(phai, kind="stable"),
            left_by="Origin",
            right_by="station",
            left_on=trai,
            right_on=phai,
            direction="backward",
            tolerance=pd.Timedelta(minutes=self.ch["pham_vi"]["lech_toi_da_phut"]),
        )
        if len(ket_qua) != len(bts):
            raise DuLieuError("Ghép làm thay đổi số chuyến")
        ket_qua["weather_age_min"] = (ket_qua[trai] - ket_qua[phai]).dt.total_seconds() / 60
        return ket_qua


class ThongKeLamSach:
    """Đọc số đếm ghi trong quá trình xử lý.

    Tham so:
        truoc: bảng gốc.
        sau: bảng do lam_sach trả về.
    Tra ve:
        Bộ kiểm tra thống kê.
    Ngoai le:
        DuLieuError: thiếu thông tin khi lấy kết quả.
    """

    def __init__(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> None:
        self.truoc, self.sau = truoc, sau

    def ket_qua(self) -> dict[str, int]:
        """Đọc bốn số đếm của lần làm sạch.

        Tham so:
            Không có.
        Tra ve:
            Từ điển bốn số nguyên.
        Ngoai le:
            DuLieuError: số dòng không khớp hoặc thiếu thống kê.
        """
        meta = self.sau.attrs
        if meta.get("so_dong_tho") != len(self.truoc) or "thong_ke_lam_sach" not in meta:
            raise DuLieuError("Bảng sau cần được tạo bằng lam_sach từ bảng trước")
        return dict(meta["thong_ke_lam_sach"])


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Chuẩn hóa BTS hoặc IEM mà không sửa dữ liệu truyền vào.

    Tham so:
        df: nguồn thô.
    Tra ve:
        Bảng mới đã làm sạch.
    Ngoai le:
        ThieuCotError: thiếu cột bắt buộc.
        DuLieuError: không có dữ liệu hợp lệ.
    """
    return BoLamSach(CauHinh()).xu_ly(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Trả số lỗi được xử lý.

    Tham so:
        truoc: bảng ban đầu.
        sau: kết quả lam_sach(truoc).
    Tra ve:
        Từ điển bốn khóa thống kê.
    Ngoai le:
        DuLieuError: thiếu dấu vết làm sạch.
    """
    return ThongKeLamSach(truoc, sau).ket_qua()