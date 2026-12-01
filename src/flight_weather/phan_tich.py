"""Hop nhat du lieu chuyen bay JFK - thoi tiet IEM va phan tich thong ke."""
import logging
import numpy as np
import pandas as pd
from scipy import stats

from .lop_co_so import DuLieuHongError, ThieuCotError

logger = logging.getLogger(__name__)


class BoPhanTichChuyenBayThoiTiet:
    """Lop thuc hien ghep bang chuyen bay - thoi tiet va tinh toan chi so anh huong."""

    def __init__(
        self,
        nguong_tre_phut: int = 15,
        khoa_chuyen_bay: tuple[str, str] = ("FlightDate", "Sched_Dep_Hour"),
        khoa_thoi_tiet: tuple[str, str] = ("FlightDate", "Time"),
        nhom_troi_quang: str = "Clear",
    ) -> None:
        """Khoi tao bo phan tich voi cac tham so nghiep vu.

        Tham so:
            nguong_tre_phut: nguong so phut de tinh la tre chuyen (mac dinh 15 phut).
            khoa_chuyen_bay: cap cot khoa ghep ben bang chuyen bay.
            khoa_thoi_tiet: cap cot khoa ghep ben bang thoi tiet.
            nhom_troi_quang: ten nhom thoi tiet chuan de so sanh (mac dinh 'Clear').
        """
        self.nguong_tre_phut = nguong_tre_phut
        self.khoa_chuyen_bay = list(khoa_chuyen_bay)
        self.khoa_thoi_tiet = list(khoa_thoi_tiet)
        self.nhom_troi_quang = nhom_troi_quang

    def hop_nhat(self, df_chuyen_bay: pd.DataFrame, df_thoi_tiet: pd.DataFrame) -> pd.DataFrame:
        """Ghep bang chuyen bay da lam sach voi bang thoi tiet theo ngay va gio cat canh.

        Tham so:
            df_chuyen_bay: bang du lieu chuyen bay da lam sach.
            df_thoi_tiet: bang du lieu thoi tiet da lam sach theo gio.

        Tra ve:
            Bang du lieu hop nhat giua chuyen bay va thoi tiet.

        Ngoai le:
            DuLieuHongError: khi mot trong hai bang dau vao rong hoac bi nhan ban dong sau ghep.
            ThieuCotError: khi thieu cot khoa ghep hoac cot nghiep vu bat buoc.
        """
        if df_chuyen_bay.empty or df_thoi_tiet.empty:
            raise DuLieuHongError("Bang chuyen bay hoac bang thoi tiet dau vao bi rong.")

        cot_cb_can = set(self.khoa_chuyen_bay) | {"Cancelled", "DepDelay", "DepDelayMinutes"}
        thieu_cb = cot_cb_can - set(df_chuyen_bay.columns)
        if thieu_cb:
            raise ThieuCotError(f"Bang chuyen bay thieu cot: {sorted(thieu_cb)}")

        cot_tt_can = set(self.khoa_thoi_tiet) | {"wxcodes", "Weather_Severity"}
        thieu_tt = cot_tt_can - set(df_thoi_tiet.columns)
        if thieu_tt:
            raise ThieuCotError(f"Bang thoi tiet thieu cot: {sorted(thieu_tt)}")

        cb = df_chuyen_bay.copy()
        tt = df_thoi_tiet.copy()

        # Chuan hoa khoa ngay va gio ve cung kieu du lieu truoc khi merge
        cb[self.khoa_chuyen_bay[0]] = pd.to_datetime(cb[self.khoa_chuyen_bay[0]]).dt.normalize()
        tt[self.khoa_thoi_tiet[0]] = pd.to_datetime(tt[self.khoa_thoi_tiet[0]]).dt.normalize()
        cb[self.khoa_chuyen_bay[1]] = cb[self.khoa_chuyen_bay[1]].astype(int)
        tt[self.khoa_thoi_tiet[1]] = tt[self.khoa_thoi_tiet[1]].astype(int)

        # Dam bao bang thoi tiet la duy nhat tren moi cap (Ngay, Gio) de tranh nhan ban dong
        tt = tt.drop_duplicates(subset=self.khoa_thoi_tiet, keep="last")

        so_dong_truoc = len(cb)
        df_hop_nhat = pd.merge(
            cb,
            tt,
            left_on=self.khoa_chuyen_bay,
            right_on=self.khoa_thoi_tiet,
            how="left",
        )

        # Xoa cot khoa gio trung lap neu ten 2 cot khoa khac nhau (VD: giu Sched_Dep_Hour, bo Time)
        cot_gio_tt = self.khoa_thoi_tiet[1]
        if cot_gio_tt != self.khoa_chuyen_bay[1] and cot_gio_tt in df_hop_nhat.columns:
            df_hop_nhat = df_hop_nhat.drop(columns=[cot_gio_tt])

        if len(df_hop_nhat) != so_dong_truoc:
            raise DuLieuHongError(
                f"So dong thay doi bat thuong sau khi ghep bang: truoc={so_dong_truoc}, sau={len(df_hop_nhat)}."
            )

        # Bo sung cac co phan tich nghiep vu (chi tinh tre tren chuyen bay thuc te cat canh)
        chuyen_cat_canh = df_hop_nhat["Cancelled"] == 0
        df_hop_nhat["Is_Delayed"] = np.where(
            chuyen_cat_canh,
            (df_hop_nhat["DepDelay"] >= self.nguong_tre_phut).astype(float),
            np.nan,
        )
        df_hop_nhat["Is_Adverse_Weather"] = np.where(
            df_hop_nhat["wxcodes"].notna(),
            (df_hop_nhat["wxcodes"] != self.nhom_troi_quang).astype(int),
            np.nan,
        )

        so_khop_tt = int(df_hop_nhat["wxcodes"].notna().sum())
        logger.info(
            "Hop nhat du lieu hoan tat: tong_chuyen=%d, khop_thoi_tiet=%d (%.2f%%)",
            len(df_hop_nhat),
            so_khop_tt,
            (so_khop_tt / len(df_hop_nhat)) * 100,
        )
        return df_hop_nhat

    def doi_chung_clear_vs_not_clear(self, df_hop_nhat: pd.DataFrame) -> pd.DataFrame:
        """So sanh truc tiep 2 kich ban: Troi quang (Clear) vs Thoi tiet bat loi (Not Clear).

        Tham so:
            df_hop_nhat: bang du lieu da hop nhat giua chuyen bay va thoi tiet.

        Tra ve:
            Bang DataFrame doi chung 2 nhom kich ban thoi tiet.

        Ngoai le:
            DuLieuHongError: khi khong co du lieu thoi tiet hop le de doi chung.
        """
        df_co_tt = df_hop_nhat.dropna(subset=["wxcodes"]).copy()
        if df_co_tt.empty:
            raise DuLieuHongError("Khong co du lieu thoi tiet hop le de doi chung.")

        df_co_tt["Trang_Thai_Thoi_Tiet"] = np.where(
            df_co_tt["wxcodes"] == self.nhom_troi_quang,
            "Clear (Troi quang)",
            "Not Clear (Thoi tiet bat loi)",
        )

        ket_qua = []
        for trang_thai in ["Clear (Troi quang)", "Not Clear (Thoi tiet bat loi)"]:
            sub = df_co_tt[df_co_tt["Trang_Thai_Thoi_Tiet"] == trang_thai]
            if sub.empty:
                continue

            tong_chuyen = len(sub)
            so_huy = int(sub["Cancelled"].sum())
            ty_le_huy = (so_huy / tong_chuyen) * 100

            cat_canh = sub[sub["Cancelled"] == 0]
            so_cat_canh = len(cat_canh)
            so_tre = int((cat_canh["DepDelay"] >= self.nguong_tre_phut).sum())
            ty_le_tre = (so_tre / so_cat_canh) * 100 if so_cat_canh > 0 else 0.0

            ket_qua.append(
                {
                    "Kich_Ban_Thoi_Tiet": trang_thai,
                    "Tong_Chuyen_Bay": tong_chuyen,
                    "Ty_Trong_Chuyen_Bay_Phan_Tram": round((tong_chuyen / len(df_co_tt)) * 100, 2),
                    "So_Chuyen_Cat_Canh": so_cat_canh,
                    "So_Chuyen_Bi_Tre": so_tre,
                    "Ty_Le_Tre_Phan_Tram": round(ty_le_tre, 2),
                    "So_Chuyen_Bi_Huy": so_huy,
                    "Ty_Le_Huy_Phan_Tram": round(ty_le_huy, 2),
                    "Phut_Tre_Trung_Binh": round(float(cat_canh["DepDelayMinutes"].mean()), 2),
                    "Phut_Tre_Trung_Vi": round(float(cat_canh["DepDelayMinutes"].median()), 2),
                    "Phut_Tre_Phan_Vi_90": round(float(cat_canh["DepDelayMinutes"].quantile(0.90)), 2),
                }
            )

        return pd.DataFrame(ket_qua)

    def bang_tong_hop_thoi_tiet(self, df_hop_nhat: pd.DataFrame) -> pd.DataFrame:
        """Tong hop ty le tre, huy va phan bo phut tre theo tung loai hinh thoi tiet.

        Tham so:
            df_hop_nhat: bang du lieu da hop nhat giua chuyen bay va thoi tiet.

        Tra ve:
            Bang DataFrame thong ke chi tiet theo tung nhom wxcodes.

        Ngoai le:
            DuLieuHongError: khi khong co ban ghi nao khop duoc thong tin thoi tiet.
        """
        df_co_tt = df_hop_nhat.dropna(subset=["wxcodes"]).copy()
        if df_co_tt.empty:
            raise DuLieuHongError("Khong co ban ghi nao khop duoc thong tin thoi tiet de tong hop.")

        ket_qua = []
        thu_tu_wx = (
            df_co_tt[["wxcodes", "Weather_Severity"]]
            .drop_duplicates()
            .sort_values("Weather_Severity")["wxcodes"]
            .tolist()
        )

        for nhom_wx in thu_tu_wx:
            sub = df_co_tt[df_co_tt["wxcodes"] == nhom_wx]
            tong_chuyen = len(sub)
            so_huy = int(sub["Cancelled"].sum())
            ty_le_huy = (so_huy / tong_chuyen) * 100 if tong_chuyen > 0 else 0.0

            # Chi tinh ty le tre va phut tre tren cac chuyen thuc su cat canh (Cancelled == 0)
            cat_canh = sub[sub["Cancelled"] == 0]
            so_cat_canh = len(cat_canh)
            so_tre = int((cat_canh["DepDelay"] >= self.nguong_tre_phut).sum())
            ty_le_tre = (so_tre / so_cat_canh) * 100 if so_cat_canh > 0 else 0.0

            tre_tb = float(cat_canh["DepDelayMinutes"].mean()) if so_cat_canh > 0 else 0.0
            tre_trung_vi = float(cat_canh["DepDelayMinutes"].median()) if so_cat_canh > 0 else 0.0
            tre_p90 = float(cat_canh["DepDelayMinutes"].quantile(0.90)) if so_cat_canh > 0 else 0.0

            ket_qua.append(
                {
                    "Loai_Thoi_Tiet": nhom_wx,
                    "Muc_Do_Nghiem_Trong": int(sub["Weather_Severity"].iloc[0]),
                    "Tong_Chuyen_Bay": tong_chuyen,
                    "So_Chuyen_Cat_Canh": so_cat_canh,
                    "So_Chuyen_Bi_Tre": so_tre,
                    "Ty_Le_Tre_Phan_Tram": round(ty_le_tre, 2),
                    "So_Chuyen_Bi_Huy": so_huy,
                    "Ty_Le_Huy_Phan_Tram": round(ty_le_huy, 2),
                    "Phut_Tre_Trung_Binh": round(tre_tb, 2),
                    "Phut_Tre_Trung_Vi": round(tre_trung_vi, 2),
                    "Phut_Tre_Phan_Vi_90": round(tre_p90, 2),
                }
            )

        return pd.DataFrame(ket_qua)

    def tuong_quan_spearman(
        self,
        df_hop_nhat: pd.DataFrame,
        cot_muc_tieu: str = "DepDelayMinutes",
        danh_sach_bien: list[str] | None = None,
    ) -> pd.DataFrame:
        """Tinh he so tuong quan hang Spearman va p-value giua cac bien thoi tiet voi cot delay.

        Tham so:
            df_hop_nhat: bang du lieu da hop nhat giua chuyen bay va thoi tiet.
            cot_muc_tieu: ten cot do luong do tre (mac dinh 'DepDelayMinutes').
            danh_sach_bien: danh sach cac cot dac trung thoi tiet can kiem dinh.

        Tra ve:
            Bang DataFrame xep hang muc do tuong quan Spearman theo tri tuyet doi giam dan.

        Ngoai le:
            DuLieuHongError: khi du lieu hop le khong du de tinh tuong quan.
            ThieuCotError: khi thieu cot muc tieu.
        """
        if cot_muc_tieu not in df_hop_nhat.columns:
            raise ThieuCotError(f"Khong tim thay cot muc tieu '{cot_muc_tieu}' trong bang du lieu.")

        bien_mac_dinh = [
            "Weather_Severity",
            "vsby",
            "Max_Gust_Kt",
            "sknt",
            "p01i",
            "snowdepth",
            "relh",
            "alti",
            "tmpf",
            "dwpf",
            "Sched_Dep_Hour",
        ]
        cac_bien = [b for b in (danh_sach_bien or bien_mac_dinh) if b in df_hop_nhat.columns]
        if not cac_bien:
            raise DuLieuHongError("Khong co bien thoi tiet hop le nao de tinh tuong quan Spearman.")

        # Chi tinh tren cac chuyen thuc su cat canh (Cancelled == 0) va co du lieu thoi tiet
        df_hop_le = df_hop_nhat[df_hop_nhat["Cancelled"] == 0].dropna(subset=[cot_muc_tieu]).copy()
        if len(df_hop_le) < 3:
            raise DuLieuHongError("So ban ghi cat canh hop le qua it de tinh Spearman.")

        ket_qua = []
        for bien in cac_bien:
            cap_du_lieu = df_hop_le[[bien, cot_muc_tieu]].dropna()
            if len(cap_du_lieu) < 3 or cap_du_lieu[bien].nunique() <= 1:
                continue

            rho, p_val = stats.spearmanr(cap_du_lieu[bien], cap_du_lieu[cot_muc_tieu])
            ket_qua.append(
                {
                    "Bien_Thoi_Tiet": bien,
                    "So_Mau_Hop_Le": int(len(cap_du_lieu)),
                    "He_So_Spearman": round(float(rho), 4),
                    "Tri_Tuyet_Doi_Rho": round(abs(float(rho)), 4),
                    "P_Value": float(p_val),
                    "Co_Y_Nghia_Thong_Ke": bool(p_val < 0.05),
                    "Chieu_Tac_Dong": "Cung chieu (tang -> tre tang)" if rho > 0 else "Nguoc chieu (giam -> tre tang)",
                }
            )

        if not ket_qua:
            raise DuLieuHongError("Khong tinh duoc he so Spearman cho bat ky bien nao.")

        return pd.DataFrame(ket_qua).sort_values("Tri_Tuyet_Doi_Rho", ascending=False).reset_index(drop=True)


# --- Hai ham giao dien cong khai bat buoc theo muc 5.2 ---

def tong_hop(df: pd.DataFrame) -> pd.DataFrame:
    """Tinh bang thong ke tong hop theo loai thoi tiet tu bang du lieu da hop nhat.

    Tham so:
        df: bang du lieu chuyen bay da ghep voi thoi tiet.

    Tra ve:
        Bang tong hop chi so tre/huy theo tung nhom thoi tiet.

    Ngoai le:
        DuLieuHongError: khi bang rong hoac thieu du lieu thoi tiet.
        ThieuCotError: khi bang thieu cac cot bat buoc.
    """
    if df.empty:
        raise DuLieuHongError("Bang du lieu dau vao cho tong_hop bi rong.")
    cot_bat_buoc = {"wxcodes", "Weather_Severity", "Cancelled", "DepDelay", "DepDelayMinutes"}
    cot_thieu = cot_bat_buoc - set(df.columns)
    if cot_thieu:
        raise ThieuCotError(f"Bang du lieu thieu cot bat buoc: {sorted(cot_thieu)}")

    bo_pt = BoPhanTichChuyenBayThoiTiet()
    return bo_pt.bang_tong_hop_thoi_tiet(df)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi cau hoi nghien cuu ve muc do tang ty le tre, huy va tuong quan thoi tiet.

    Tham so:
        df: bang du lieu da hop nhat giua chuyen bay va thoi tiet.

    Tra ve:
        Tu dien chua cac chi so doi chung Clear vs Not Clear, kiem dinh Mann-Whitney U
        va top bien thoi tiet tuong quan Spearman manh nhat voi do tre.

    Ngoai le:
        DuLieuHongError: khi du lieu rong hoac khong du nhom so sanh.
        ThieuCotError: khi thieu cac cot nghiep vu can thiet.
    """
    bang_th = tong_hop(df)
    dong_clear = bang_th[bang_th["Loai_Thoi_Tiet"] == "Clear"]
    if dong_clear.empty:
        raise DuLieuHongError("Khong tim thay nhom thoi tiet chuan 'Clear' de so sanh.")

    df_co_tt = df.dropna(subset=["wxcodes"]).copy()
    nhom_quang = df_co_tt[df_co_tt["wxcodes"] == "Clear"]
    nhom_bat_loi = df_co_tt[df_co_tt["wxcodes"] != "Clear"]

    if nhom_bat_loi.empty:
        raise DuLieuHongError("Khong co ban ghi thoi tiet bat loi trong du lieu.")

    # Ty le huy tren tong so chuyen
    ty_le_huy_quang = float(nhom_quang["Cancelled"].mean() * 100)
    ty_le_huy_bat_loi = float(nhom_bat_loi["Cancelled"].mean() * 100)

    # Ty le tre va phut tre tren so chuyen thuc te cat canh (Cancelled == 0)
    cc_quang = nhom_quang[nhom_quang["Cancelled"] == 0]
    cc_bat_loi = nhom_bat_loi[nhom_bat_loi["Cancelled"] == 0]

    ty_le_tre_quang = float((cc_quang["DepDelay"] >= 15).mean() * 100)
    ty_le_tre_bat_loi = float((cc_bat_loi["DepDelay"] >= 15).mean() * 100)

    he_so_tang_tre = round(ty_le_tre_bat_loi / ty_le_tre_quang, 2) if ty_le_tre_quang > 0 else None
    he_so_tang_huy = round(ty_le_huy_bat_loi / ty_le_huy_quang, 2) if ty_le_huy_quang > 0 else None

    # Kiem dinh phi tham so Mann-Whitney U giua phan bo phut tre Clear vs Not Clear
    _, p_val_mwu = stats.mannwhitneyu(
        cc_quang["DepDelayMinutes"].dropna(),
        cc_bat_loi["DepDelayMinutes"].dropna(),
        alternative="two-sided",
    )

    # Tim loai thoi tiet gay tac dong nang nhat
    nhom_tre_cao_nhat = bang_th.sort_values("Ty_Le_Tre_Phan_Tram", ascending=False).iloc[0]
    nhom_huy_cao_nhat = bang_th.sort_values("Ty_Le_Huy_Phan_Tram", ascending=False).iloc[0]

    # Lay top 3 bien thoi tiet tuong quan Spearman manh nhat voi do tre
    bo_pt = BoPhanTichChuyenBayThoiTiet()
    df_spearman = bo_pt.tuong_quan_spearman(df_co_tt)
    top_spearman = [
        {
            "bien": str(row["Bien_Thoi_Tiet"]),
            "he_so_spearman": float(row["He_So_Spearman"]),
            "p_value": float(row["P_Value"]),
        }
        for _, row in df_spearman.head(3).iterrows()
    ]

    return {
        "tong_so_chuyen_phan_tich": int(len(df_co_tt)),
        "so_chuyen_troi_quang": int(len(nhom_quang)),
        "so_chuyen_thoi_tiet_bat_loi": int(len(nhom_bat_loi)),
        "kich_ban_clear": {
            "ty_le_tre_phan_tram": round(ty_le_tre_quang, 2),
            "ty_le_huy_phan_tram": round(ty_le_huy_quang, 2),
            "phut_tre_trung_binh": round(float(cc_quang["DepDelayMinutes"].mean()), 2),
        },
        "kich_ban_not_clear": {
            "ty_le_tre_phan_tram": round(ty_le_tre_bat_loi, 2),
            "ty_le_huy_phan_tram": round(ty_le_huy_bat_loi, 2),
            "phut_tre_trung_binh": round(float(cc_bat_loi["DepDelayMinutes"].mean()), 2),
        },
        "he_so_tang_ty_le_tre": he_so_tang_tre,
        "he_so_tang_ty_le_huy": he_so_tang_huy,
        "kiem_dinh_mann_whitney_p_value": float(p_val_mwu),
        "thoi_tiet_tre_cao_nhat": {
            "loai": str(nhom_tre_cao_nhat["Loai_Thoi_Tiet"]),
            "ty_le_tre_phan_tram": float(nhom_tre_cao_nhat["Ty_Le_Tre_Phan_Tram"]),
        },
        "thoi_tiet_huy_cao_nhat": {
            "loai": str(nhom_huy_cao_nhat["Loai_Thoi_Tiet"]),
            "ty_le_huy_phan_tram": float(nhom_huy_cao_nhat["Ty_Le_Huy_Phan_Tram"]),
        },
        "top_tuong_quan_spearman": top_spearman,
    }