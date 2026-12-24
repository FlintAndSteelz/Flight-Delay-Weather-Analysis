"""Thống kê mô tả chuyến khởi hành và thời tiết. Không ghi tệp ở đây."""

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import DuLieuError, _kiem_tra_cot


def _phan_tram(tu, mau):
    return 100 * tu / mau if mau else np.nan


def _khoang(so, moc):
    nhan = [f"< {moc[0]}"] + [f"{a} – < {b}" for a, b in zip(moc, moc[1:])] + [f"≥ {moc[-1]}"]
    return pd.cut(so, [-np.inf, *moc, np.inf], labels=nhan, right=False)


class BoTongHop:
    """Tính cùng một bộ chỉ số cho mọi nhóm chuyến.
    Tham so:
        cau_hinh: ngưỡng trễ và cỡ mẫu.
    Tra ve:
        Bộ tổng hợp chỉ số.
    Ngoai le:
        DuLieuError: dữ liệu không hợp lệ khi tổng hợp.
    """

    def __init__(self, cau_hinh: CauHinh) -> None:
        self.a = cau_hinh["phan_tich"]

    def _chi_so(self, df):
        if df.empty:
            raise DuLieuError("Không có chuyến bay")
        _kiem_tra_cot(df, ["Cancelled", "DepDelayMinutes"])

        d = df.copy(deep=False)

        if "FlightDate" in d:
            ngay = pd.to_datetime(d.FlightDate, errors="coerce") #chuyển ngày thành datetime trong python
            d["Year"], d["Month"] = ngay.dt.year, ngay.dt.month #tách tháng và năm 
        phut = pd.to_numeric(d.DepDelayMinutes, errors="coerce").where(d.Cancelled.eq(0)) #chuyển phút thành số
        d["phut"] = phut
        d["tre"] = phut.ge(self.a["tre_phut"]).astype("Float64").where(phut.notna())
        d["tre_dai"] = phut.ge(self.a["tre_dai_phut"]).where(phut.notna()).astype(float)
        d["phut_khi_tre"] = phut.where(d.tre.eq(1))
        d["khong_huy"] = d.Cancelled.eq(0)
        return d

    def _nhom(self, d, theo):
        if not theo or len(set(theo)) != len(theo):
            raise DuLieuError("Cần cột nhóm khác nhau và không rỗng")
        _kiem_tra_cot(d, theo)
        nhom = d.groupby(theo, observed=True, dropna=False)
        t = nhom.agg(
            so_chuyen_lich=("Cancelled", "size"),
            so_huy=("Cancelled", "sum"),
            so_chuyen=("khong_huy", "sum"),
            co_du_lieu_tre=("phut", "count"),
            so_chuyen_cham=("tre", "sum"),
            so_tre_dai=("tre_dai", "sum"),
            phut_cham_tb=("phut", "mean"),
            trung_vi_phut=("phut", "median"),
            phut_tb_khi_tre=("phut_khi_tre", "mean"),
            tong_phut_tre=("phut", "sum"),
        )
        t["p90_phut"] = nhom.phut.quantile(0.9)
        for c in ("so_huy", "so_chuyen_cham", "so_tre_dai"):
            t[c] = t[c].astype(int)
        n = t.co_du_lieu_tre.replace(0, np.nan)

        t["ty_le_cham_pct"] = 100 * t.so_chuyen_cham.astype(float) / n
        t["ty_le_tre_dai_pct"] = 100 * t.so_tre_dai / n
        t["ty_le_huy_pct"] = 100 * t.so_huy / t.so_chuyen_lich
        t["mau_tre_nho"] = t.co_du_lieu_tre.lt(self.a["mau_nho"])
        return t.reset_index()

    def tong_hop(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Tính số chuyến, tỷ lệ và phân vị theo nhóm.

        Tham so:
            df: bảng sạch.
            theo: các cột nhóm.
        Tra ve:
            Bảng có mẫu số trễ và hủy riêng biệt.
        Ngoai le:
            ThieuCotError: thiếu cột.
            DuLieuError: bảng hoặc danh sách nhóm rỗng.
        """
        return self._nhom(self._chi_so(df), theo)


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tổng hợp số liệu theo các cột được chỉ định.
    Tham so:
        df: bảng dữ liệu đã làm sạch.
        theo: danh sách tên cột dùng để nhóm.
    Tra ve:
        Bảng mới, mỗi dòng là một nhóm kèm thống kê mô tả.
    Ngoai le:
        ThieuCotError: thiếu cột phân tích hoặc cột nhóm.
        DuLieuError: bảng hoặc danh sách nhóm rỗng.
    """
    return BoTongHop(CauHinh()).tong_hop(df, theo)


class PhanTichJFK:
    """Xây dựng các bảng trả lời câu hỏi nghiên cứu từ cùng một bảng ghép.

    Tham so:
        df: chuyến bay đã ghép IEM.
        cau_hinh: tham số phân nhóm.
    Tra ve:
        Đối tượng phân tích có bộ nhớ đệm bảng cho khâu vẽ.
    Ngoai le:
        DuLieuError: không có chuyến đủ dữ liệu trễ.
        ThieuCotError: thiếu trường bắt buộc.
    """

    def __init__(self, df: pd.DataFrame, cau_hinh: CauHinh) -> None:
        self.ch = cau_hinh
        self.a = cau_hinh["phan_tich"]
        self.bo = BoTongHop(cau_hinh)
        self.df = self.bo._chi_so(df)
        if not self.df.tre.notna().any():
            raise DuLieuError("Không có DepDelayMinutes hợp lệ của chuyến không hủy")
        _kiem_tra_cot(
            df,
            [
                "FlightDate",
                "Reporting_Airline",
                "Dest",
                "local_hour",
                "weather_time_utc",
                "p01i",
                "sknt",
                "vsby",
            ],
        )
        self._thoi_gian()
        self._thoi_tiet()
        self.bang = {}
        self.mo_ta = {}

    def _thoi_gian(self):
        d = self.df
        ngay = pd.to_datetime(d.FlightDate, errors="coerce")
        if ngay.isna().any():
            raise DuLieuError("FlightDate thiếu hoặc không hợp lệ")
        
        d["FlightDate"] = ngay
        d["nam_thang"] = ngay.dt.strftime("%Y-%m")
        d["thu"] = ngay.dt.day_of_week + 1
        mua = self.a["mua"]
        d["mua_nam"] = pd.Categorical((ngay.dt.month % 12 // 3).map(dict(enumerate(mua))), mua)
        moc = self.a["khung_gio"]
        d["khung_gio"] = pd.cut(
            d.local_hour,
            moc,
            right=False,
            labels=[f"{a:02d} – < {b:02d}" for a, b in zip(moc, moc[1:])],
        )
        for c in ("TaxiOut", "tran_may_ft", "tmpf", "gust"):
            if c not in d:
                d[c] = np.nan

    def _thoi_tiet(self):
        d = self.df
        khop = d.weather_time_utc.notna()
        # Sau ghép trái, cờ có thể là boolean chứa NA hoặc object khi đọc lại CSV.
        vet = pd.Series(False, index=d.index)
        if "mua_vet" in d:
            vet = d.mua_vet.eq(True).fillna(False).astype(bool)
        for c in ("p01i", "sknt", "vsby", "tran_may_ft"):
            d[c] = pd.to_numeric(d[c], errors="coerce").astype(float).where(khop)
        if "hien_tuong" not in d:
            d["hien_tuong"] = pd.NA
        d["hien_tuong"] = d.hien_tuong.astype("string").fillna("Thiếu thông tin").where(khop)
        d["giang_thuy"] = np.select(
            [d.p01i.eq(0), d.p01i.gt(0), vet], ["Khô", "Đo được", "Vết"], default="Thiếu số đo"
        )
        d["giang_thuy"] = d.giang_thuy.where(khop)
        for c in ("p01i", "vsby", "sknt", "gust", "tmpf", "tran_may_ft"):
            moc = self.a["moc"][c]
            d["muc_" + c] = _khoang(d[c], moc)
        mua = d.muc_p01i.cat.rename_categories(
            {d.muc_p01i.cat.categories[0]: f"> 0 – < {self.a['moc']['p01i'][0]}"}
        )
        d["muc_p01i"] = mua.cat.add_categories(["Khô", "Vết"]).cat.reorder_categories(
            ["Khô", "Vết", *mua.cat.categories]
        )
        d.loc[d.p01i.eq(0), "muc_p01i"] = "Khô"
        d.loc[vet, "muc_p01i"] = "Vết"
        d["muc_gust"] = d.muc_gust.cat.add_categories(["Không có số đo"]).fillna(
            "Không có số đo"
        )
        tran = d.tran_may_ft
        if "khong_tran" in d:
            trong = d.khong_tran.eq(True).fillna(False).astype(bool)
            tran = tran.mask(trong, np.inf)
            d["muc_tran_may_ft"] = d.muc_tran_may_ft.cat.add_categories(["Không có trần"])
            d.loc[trong, "muc_tran_may_ft"] = "Không có trần"
        c1, c2, c3 = self.a["dieu_kien_bay"]["tran_ft"]
        v1, v2, v3 = self.a["dieu_kien_bay"]["tam_nhin_dam"]
        dk = np.select(
            [
                (tran < c1) | (d.vsby < v1),
                (tran < c2) | (d.vsby < v2),
                (tran <= c3) | (d.vsby <= v3),
            ],
            ["LIFR", "IFR", "MVFR"],
            default="VFR",
        )
        d["dieu_kien_bay"] = pd.Categorical(dk, ["VFR", "MVFR", "IFR", "LIFR"])
        d.loc[tran.isna() | d.vsby.isna() | ~khop, "dieu_kien_bay"] = np.nan
        # Cả ba số đo phải biết để mẫu so sánh dùng cùng định nghĩa.
        n = self.a["bat_loi"]
        du = khop & (d.p01i.notna() | vet) & d.sknt.notna() & d.vsby.notna()
        yeu_to = pd.DataFrame(
            {
                "Mưa": d.p01i.ge(n["mua_in"]),
                "Gió": d.sknt.ge(n["gio_kt"]),
                "Tầm nhìn": d.vsby.lt(n["tam_nhin_dam"]),
            }
        )
        d["so_yeu_to"] = yeu_to.sum(axis=1).where(du).astype("Int64")
        d["bat_loi"] = d.so_yeu_to.gt(0).map({True: "Bất lợi", False: "Tham chiếu"})
        d["to_hop"] = (
            (yeu_to.astype(int) * [1, 2, 4])
            .sum(axis=1)
            .where(du)
            .map(
                {
                    0: "Tham chiếu",
                    1: "Mưa",
                    2: "Gió",
                    3: "Mưa + gió",
                    4: "Tầm nhìn",
                    5: "Mưa + tầm nhìn",
                    6: "Gió + tầm nhìn",
                    7: "Cả ba",
                }
            )
        )
        d["khop"] = khop
        d["gap_bat_loi"] = d.so_yeu_to.gt(0).fillna(False)
        d["du_so_do"] = du

    def _them(self, ten, bang, mo_ta):
        if not bang.empty:
            self.bang[ten] = bang.reset_index(drop=True)
            self.mo_ta[ten] = mo_ta

    def _nhom(self, muc, bang, danh_sach):
        for ten, (cot, mo_ta) in danh_sach.items():
            khoa = cot.split()
            da_biet = bang.dropna(subset=khoa)
            if not da_biet.empty:
                self._them(muc + "/" + ten, self.bo._nhom(da_biet, khoa), mo_ta)

    def _tong_quan(self):
        d = self.df
        thang = self.bo._nhom(d, ["nam_thang"])
        phu = d.groupby("nam_thang").agg(da_ghep=("khop", "sum"), du_ba_so_do=("du_so_do", "sum"))
        thang = thang.join(phu, on="nam_thang", validate="one_to_one")
        thang["chua_ghep"] = thang.so_chuyen_lich - thang.da_ghep
        thang["ty_le_ghep_pct"] = 100 * thang.da_ghep / thang.so_chuyen_lich
        self._them("02_thoi_gian/nam_thang", thang, "Trễ, hủy và độ phủ IEM từng năm-tháng")

        moc = sorted(set([self.a["tre_phut"], self.a["tre_dai_phut"], *self.a["moc_tre"]]))
        phut = d.phut.dropna()
        t = phut.groupby(_khoang(phut, moc), observed=True).agg(["size", "sum"])
        t.columns = ["so_chuyen", "tong_phut_tre"]
        t["ty_trong_chuyen_pct"] = 100 * t.so_chuyen / len(phut)
        t["ty_trong_phut_pct"] = 100 * t.tong_phut_tre / (phut.sum() or np.nan)
        self._them(
            "01_tong_quan/phan_phoi_muc_tre",
            t.rename_axis("muc_phut").reset_index(),
            "Tỷ trọng số chuyến và tổng số phút theo độ dài trễ",
        )
        self._nhom(
            "02_thoi_gian",
            d,
            {
                "nam": ("Year", "So sánh các năm"),
                "thu": ("thu", "Thứ trong tuần, 1 là thứ Hai"),
                "gio": ("local_hour", "Giờ dự kiến tại sân bay"),
                "khung_gio": ("khung_gio", "Khung giờ địa phương"),
                "mua": ("mua_nam", "Mùa trong năm"),
                "gio_thang": ("Month local_hour", "Giờ và tháng"),
            },
        )
        # Theo yêu cầu hình 2: phân bố hiện tượng theo tháng, giữ cả phần thiếu.
        thang = d[["Month", "hien_tuong"]].copy()
        thang["hien_tuong"] = thang.hien_tuong.fillna("Chưa ghép IEM")
        t = thang.groupby(["Month", "hien_tuong"], observed=True).size()
        t = t.rename("so_chuyen_lich").reset_index()
        t["tong_chuyen_thang"] = t.groupby("Month").so_chuyen_lich.transform("sum")
        t["ty_trong_chuyen_pct"] = 100 * t.so_chuyen_lich / t.tong_chuyen_thang
        self._them(
            "03_thoi_tiet/hien_tuong_theo_thang", t,
            "Hiện tượng chính của chuyến theo tháng; mẫu số là toàn bộ lịch bay trong tháng",
        )
        w = d.loc[d.khop]
        self._nhom(
            "03_thoi_tiet",
            w,
            {
                "bat_loi": ("bat_loi", "Đối chiếu trễ và hủy theo ba ngưỡng thời tiết"),
                "so_yeu_to": ("so_yeu_to", "Số ngưỡng bất lợi đồng thời"),
                "to_hop": ("to_hop", "Tổ hợp mưa, gió và tầm nhìn bất lợi"),
                "dieu_kien_bay": ("dieu_kien_bay", "Nhóm tầm nhìn và trần mây"),
                "thang_bat_loi": ("Month bat_loi", "So sánh hai nhóm trong từng tháng"),
                "gio_bat_loi": ("local_hour bat_loi", "So sánh hai nhóm trong từng giờ"),
            },
        )

        if w.empty:
            return
        hien_tuong = self.bo._nhom(w, ["hien_tuong"])
        lan = w.loc[w.khong_huy].groupby("hien_tuong").TaxiOut.agg(
            so_chuyen_co_taxi="count", phut_lan_banh_tb="mean", trung_vi_lan_banh="median"
        )
        hien_tuong = hien_tuong.join(lan, on="hien_tuong", validate="one_to_one")
        hien_tuong["so_chuyen_co_taxi"] = hien_tuong.so_chuyen_co_taxi.fillna(0).astype(int)
        self._them("03_thoi_tiet/hien_tuong", hien_tuong, "Trễ, hủy và lăn bánh theo hiện tượng")

        cac_muc = []
        for cot, don_vi in [
            ("p01i", "inch"), ("vsby", "dặm"), ("sknt", "kt"),
            ("gust", "kt"), ("tmpf", "°F"), ("tran_may_ft", "ft"),
        ]:
            khoa = "muc_" + cot
            du = w.dropna(subset=[khoa])
            if not du.empty:
                t = self.bo._nhom(du, [khoa]).rename(columns={khoa: "muc"})
                t.insert(0, "yeu_to", cot)
                t.insert(1, "don_vi", don_vi)
                cac_muc.append(t)
        if cac_muc:
            self._them("03_thoi_tiet/nguong_thoi_tiet", pd.concat(cac_muc),
                       "Trễ và hủy theo từng yếu tố, đơn vị và khoảng giá trị")

    def _doi_chieu(self):
        d = self.df
        n = self.a["bat_loi"]
        cac_cap = {
            "Bất lợi so với tham chiếu": (d.bat_loi.eq("Bất lợi"), d.bat_loi.eq("Tham chiếu")),
            "Có giáng thủy đo được so với khô": (d.p01i.gt(0), d.p01i.eq(0)),
            f"Gió ≥ {n['gio_kt']} kt so với thấp hơn": (
                d.sknt.ge(n["gio_kt"]),
                d.sknt.lt(n["gio_kt"]),
            ),
            f"Tầm nhìn < {n['tam_nhin_dam']} dặm so với cao hơn hoặc bằng": (
                d.vsby.lt(n["tam_nhin_dam"]),
                d.vsby.ge(n["tam_nhin_dam"]),
            ),
            "IFR/LIFR so với VFR": (
                d.dieu_kien_bay.isin(["IFR", "LIFR"]),
                d.dieu_kien_bay.eq("VFR"),
            ),
        }
        dong = []
        khoa = ["nam_thang", "local_hour"]
        for ten, (co, khong) in cac_cap.items():
            a = d.loc[co & d.khop & d.tre.notna(), [*khoa, "tre"]]
            b = d.loc[khong & d.khop & d.tre.notna(), [*khoa, "tre"]]
            nen = b.groupby(khoa).tre.mean().rename("nen")
            chung = a.join(nen, on=khoa, how="inner")
            if len(chung):
                dong.append(
                    [
                        ten,
                        len(a),
                        len(b),
                        len(chung),
                        100 * (a.tre.mean() - b.tre.mean()),
                        100 * chung.tre.mean(),
                        100 * chung.nen.mean(),
                        100 * (chung.tre - chung.nen).mean(),
                    ]
                )
        t = pd.DataFrame(
            dong,
            columns=[
                "so_sanh",
                "n_nhom_xet",
                "n_nhom_nen",
                "n_xet_co_doi_chieu",
                "chenh_tho_diem_pct",
                "tre_nhom_xet_pct",
                "tre_nen_cung_lich_pct",
                "chenh_cung_lich_diem_pct",
            ],
        )
        self._them(
            "04_so_sanh/cung_thang_gio", t, "Chênh lệch trong cùng năm-tháng và giờ dự kiến"
        )
        for cot, ten in [
            ("Reporting_Airline", "hang"),
            ("local_hour", "gio"),
        ]:
            da_biet = d.dropna(subset=["bat_loi", "tre"])
            if da_biet.empty:
                continue
            t = da_biet.groupby([cot, "bat_loi"]).tre.agg(["mean", "size"]).unstack()
            if not {"Tham chiếu", "Bất lợi"}.issubset(t["mean"].columns):
                continue
            t = t.dropna()
            x = pd.DataFrame(
                {
                    "n_tham_chieu": t["size"]["Tham chiếu"],
                    "n_bat_loi": t["size"]["Bất lợi"],
                    "tre_tham_chieu_pct": 100 * t["mean"]["Tham chiếu"],
                    "tre_bat_loi_pct": 100 * t["mean"]["Bất lợi"],
                }
            )
            x["chenh_diem_pct"] = x.tre_bat_loi_pct - x.tre_tham_chieu_pct
            x["mau_nho"] = x[["n_tham_chieu", "n_bat_loi"]].min(axis=1) < self.a["mau_nho"]
            self._them(
                "04_so_sanh/chenh_lech_" + ten,
                x.reset_index(),
                "Chênh lệch tỷ lệ trễ giữa hai nhóm thời tiết (điểm phần trăm)",
            )

    def _hang_va_tuyen(self):
        d = self.df
        h = "Reporting_Airline"
        hang = self.bo._nhom(d.dropna(subset=[h]), [h])
        khoa = ["nam_thang", "local_hour"]
        g = d.dropna(subset=["tre"]).groupby([*khoa, h]).tre.agg(["sum", "count"]).reset_index()
        tong = g.groupby(khoa)[["sum", "count"]].transform("sum")
        khac = tong - g[["sum", "count"]]
        g["tre_nen"] = g["count"] * khac["sum"] / khac["count"].replace(0, np.nan)
        nen = g.dropna(subset=["tre_nen"]).groupby(h).agg(
            n_cung_lich=("count", "sum"),
            so_tre_cung_lich=("sum", "sum"),
            so_tre_theo_nen=("tre_nen", "sum"),
        )
        nen["tre_cung_lich_pct"] = 100 * nen.so_tre_cung_lich / nen.n_cung_lich
        nen["nen_hang_khac_pct"] = 100 * nen.so_tre_theo_nen / nen.n_cung_lich
        nen["chenh_cung_lich_diem_pct"] = nen.tre_cung_lich_pct - nen.nen_hang_khac_pct
        self._them("05_hang_bay/tong_hop", hang.join(nen, on=h, validate="one_to_one"),
                   "Trễ, hủy từng hãng và đối chiếu với hãng khác cùng năm-tháng, giờ")
        self._nhom("06_diem_den", d, {"tong_hop": ("Dest", "Trễ và hủy từng điểm đến")})

    def _nguyen_nhan(self):
        d = self.df
        huy = d.loc[d.Cancelled.eq(1)].copy()
        if not huy.empty and "CancellationCode" in d:
            huy["ly_do"] = (
                huy.CancellationCode.map(self.ch["bts"]["ly_do_huy"])
                .astype("string")
                .fillna("Chưa rõ")
            )
            t = huy.groupby(["Year", "ly_do"]).size().reset_index(name="so_chuyen_huy")
            t["ty_trong_pct"] = 100 * t.so_chuyen_huy / t.groupby("Year").so_chuyen_huy.transform("sum")
            self._them("07_huy/ly_do_theo_Year", t, "Cơ cấu lý do trong các chuyến hủy theo năm")
        ma = self.a["nguyen_nhan"]
        cot = list(ma)
        if not set(cot).issubset(d):
            return
        hop_le = d.khong_huy & d[cot].notna().all(axis=1) & d[cot].sum(axis=1).gt(0)
        x = d.loc[hop_le, cot]
        if x.empty:
            return
        co = x.gt(0)
        t = pd.DataFrame(
            {"nguyen_nhan": pd.Series(ma), "so_chuyen_co": co.sum(), "phut": x.sum()}
        )
        t["ty_trong_phut_pct"] = 100 * t.phut / t.phut.sum()
        t["phut_tb_khi_co"] = t.phut / t.so_chuyen_co.replace(0, np.nan)
        self._them(
            "08_nguyen_nhan_bts/co_cau",
            t.sort_values("phut", ascending=False),
            "Phân bổ phút trễ khi đến theo BTS trên bản ghi đủ năm nguyên nhân",
        )
        nhom = d.loc[hop_le].groupby("Year", observed=True)
        t = nhom[cot].sum()
        tong = t.sum(axis=1)
        for k in cot:
            t[k + "_pct"] = 100 * t[k] / tong
        t["tong_phut"] = tong
        t["so_chuyen_phan_bo"] = nhom.size()
        self._them(
            "08_nguyen_nhan_bts/theo_nam",
            t.reset_index(),
            "Số phút và tỷ trọng theo nguyên nhân trễ khi đến",
        )

    def _van_hanh(self):
        d = self.df
        if "Tail_Number" in d and "scheduled_departure_utc" in d:
            x = d.loc[d.khong_huy & d.Tail_Number.notna()].sort_values(
                "scheduled_departure_utc"
            )
            g = x.groupby(["Tail_Number", "FlightDate"])
            x["chuyen_truoc"] = g.tre.shift().map({1: "Trễ", 0: "Dưới ngưỡng"})
            self._nhom(
                "09_van_hanh",
                x,
                {
                    "chuyen_truoc": (
                        "chuyen_truoc khung_gio",
                        "Chuyến trước của cùng máy bay tại sân bay đi",
                    ),
                },
            )

    def _su_kien(self):
        d = self.df
        ngay = self.bo._nhom(d, ["FlightDate"])
        thoi_tiet = (
            d.groupby("FlightDate")
            .agg(
                du_so_do=("du_so_do", "sum"),
                so_bat_loi=("gap_bat_loi", "sum"),
                gio_max_kt=("sknt", "max"),
                tam_nhin_min_dam=("vsby", "min"),
                mua_max_in=("p01i", "max"),
            )
            .reset_index()
        )
        t = ngay.merge(thoi_tiet, on="FlightDate", validate="one_to_one")
        t["bat_loi_pct"] = t.so_bat_loi * 100 / t.du_so_do.replace(0, np.nan)
        du = t.loc[~t.mau_tre_nho]
        top = du.nlargest(self.a["top_ngay"], "ty_le_cham_pct")
        t["hang_ty_le_tre"] = pd.Series(range(1, len(top) + 1), index=top.index, dtype="Int64")
        tong = t.tong_phut_tre.sum()
        ds = []
        for pct in self.a["ty_trong_ngay"]:
            nhom = t.nlargest(int(np.ceil(len(t) * pct / 100)), "tong_phut_tre")
            ds.append(
                [
                    pct,
                    len(nhom),
                    nhom.tong_phut_tre.sum(),
                    _phan_tram(nhom.tong_phut_tre.sum(), tong),
                ]
            )
        self._them(
            "10_ngay/tap_trung",
            pd.DataFrame(
                ds, columns=["top_ngay_pct", "so_ngay", "phut_tre", "ty_trong_phut_pct"]
            ),
            "Tỷ trọng tổng phút trễ ở nhóm ngày có nhiều phút trễ nhất",
        )
        ban_kinh = self.a["cua_so_ngay"]
        moc = []
        t["ngay_moc"] = pd.NaT
        for ngay in (
            du.loc[du.so_bat_loi.gt(0)].sort_values("bat_loi_pct", ascending=False).FlightDate
        ):
            if any(abs((ngay - n).days) <= 2 * ban_kinh for n in moc):
                continue
            moc.append(ngay)
            trong_cua_so = (t.FlightDate - ngay).dt.days.abs().le(ban_kinh)
            t.loc[trong_cua_so, "ngay_moc"] = ngay
            if len(moc) >= self.a["so_su_kien"]:
                break
        t["lech_ngay"] = (t.FlightDate - t.ngay_moc).dt.days.astype("Int64")
        self._them("10_ngay/tung_ngay", t, "Trễ, hủy, thời tiết, hạng trễ và cửa sổ sự kiện từng ngày")
        if "scheduled_departure_utc" in d:
            self._theo_gio()

    def _theo_gio(self):
        d = self.df
        gio = pd.to_datetime(d.scheduled_departure_utc, utc=True).dt.floor("h")
        t = d.groupby(gio).agg(
            so_chuyen=("khop", "size"),
            du=("du_so_do", "sum"),
            so_bat_loi=("gap_bat_loi", "sum"),
            tre=("tre", "sum"),
            co_tre=("tre", "count"),
            huy=("Cancelled", "sum"),
        )
        nguong = self.a["ty_le_bat_loi_gio_pct"]
        bat_loi = t.du.ge(self.a["gio_toi_thieu"]) & (t.so_bat_loi * 100 >= t.du * nguong)
        truoc, sau = self.a["gio_truoc"], self.a["gio_sau"]
        moc = []
        for g in t.index[bat_loi]:
            if not moc or g - moc[-1] > pd.Timedelta(hours=truoc + sau):
                moc.append(g)
        if not moc:
            return
        ds = []
        for buoc in range(-truoc, sau + 1):
            x = t.reindex(pd.DatetimeIndex(moc) + pd.Timedelta(hours=buoc)).dropna()
            if not x.empty:
                ds.append(
                    [
                        buoc,
                        len(x),
                        x.so_chuyen.sum(),
                        _phan_tram(x.tre.sum(), x.co_tre.sum()),
                        _phan_tram(x.huy.sum(), x.so_chuyen.sum()),
                        _phan_tram(x.so_bat_loi.sum(), x.du.sum()),
                    ]
                )
        self._them(
            "10_ngay/quanh_gio_bat_loi",
            pd.DataFrame(
                ds,
                columns=[
                    "lech_gio",
                    "so_moc",
                    "so_chuyen_lich",
                    "ty_le_cham_pct",
                    "ty_le_huy_pct",
                    "bat_loi_pct",
                ],
            ),
            f"Quanh giờ có ít nhất {nguong}% số chuyến đủ số đo gặp bất lợi",
        )

    def tao_bang(self) -> dict[str, pd.DataFrame]:
        """Lập các bảng có dữ liệu và mục lục kèm câu hỏi.

        Tham so:
            Không có.
        Tra ve:
            Ánh xạ tên tương đối chưa kèm đuôi CSV tới bảng.
        Ngoai le:
            DuLieuError: nhóm không hợp lệ.
        """
        if not self.bang:
            self._tong_quan()
            self._doi_chieu()
            self._hang_va_tuyen()
            self._nguyen_nhan()
            self._van_hanh()
            self._su_kien()
            self.bang["MUC_LUC"] = pd.DataFrame(
                [
                    [ten + ".csv", self.mo_ta[ten], len(t)]
                    for ten, t in sorted(self.bang.items())
                ],
                columns=["tep", "noi_dung", "so_dong"],
            )
        return self.bang

    def tra_loi(self) -> dict[str, object]:
        """Tính chỉ số toàn mẫu và chênh lệch giữa hai nhóm có đủ số đo.

        Tham so:
            Không có.
        Tra ve:
            Từ điển số hoặc chuỗi, bỏ qua tỷ lệ không xác định.
        Ngoai le:
            DuLieuError: mẫu trễ rỗng khi khởi tạo.
        """
        d = self.df
        kq = {
            "so_chuyen_lich": len(d),
            "so_chuyen_cham": int(d.tre.sum()),
            "so_chuyen_huy": int(d.Cancelled.sum()),
            "so_chuyen_chua_ghep": int((~d.khop).sum()),
            "so_chuyen_du_so_do": int(d.du_so_do.sum()),
            "so_chuyen_co_do_tre": int(d.tre.count()),
            "nguong_tre_phut": self.a["tre_phut"],
        }
        for ten, x in [
            ("", d),
            ("_tham_chieu", d.loc[d.bat_loi.eq("Tham chiếu")]),
            ("_bat_loi", d.loc[d.bat_loi.eq("Bất lợi")]),
            ("_kho", d.loc[d.giang_thuy.eq("Khô")]),
            ("_mua", d.loc[d.giang_thuy.eq("Đo được")]),
        ]:
            if len(x):
                kq["ty_le_huy" + ten + "_pct"] = float(100 * x.Cancelled.mean())
                if x.tre.count():
                    kq["ty_le_cham" + ten + "_pct"] = float(100 * x.tre.mean())
                    kq["phut_cham_tb" + ten] = float(x.phut.mean())
        for chi_tieu in ["ty_le_huy", "ty_le_cham"]:
            a, b = (kq.get(chi_tieu + s) for s in ("_bat_loi_pct", "_tham_chieu_pct"))
            if a is not None and b is not None:
                kq["chenh_" + chi_tieu + "_diem_pct"] = a - b
                if b:
                    kq["ty_so_" + chi_tieu] = a / b
        if not d.du_so_do.any():
            kq["ghi_chu"] = "Không đủ số đo để so sánh thời tiết"
        return {k: round(v, 3) if isinstance(v, float) else v for k, v in kq.items()}


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tóm tắt tỷ lệ, độ trễ và chênh lệch liên quan tới thời tiết.

    Tham so:
        df: bảng chuyến bay đã ghép IEM.
    Tra ve:
        Các số liệu dùng trong báo cáo.
    Ngoai le:
        DuLieuError: không có dữ liệu phân tích.
        ThieuCotError: thiếu cột.
    """
    return PhanTichJFK(df, CauHinh()).tra_loi()
