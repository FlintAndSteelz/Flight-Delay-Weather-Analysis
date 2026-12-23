"""Biểu đồ từ đúng các bảng thống kê dùng để xuất CSV."""

from pathlib import Path
from textwrap import fill

import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter, FuncFormatter
from matplotlib.patches import FancyBboxPatch

from .cau_hinh import CauHinh
from .phan_tich import PhanTichJFK


MAU_NEN = "#F5F3EE"
MAU_CHU = "#253630"
MAU_CHU_PHU = "#52635C"
MAU_LUOI = "#E3E8E2"
MAU_VIEN = "#D4DDD5"
MAU_TRUNG_TINH = "#829189"
MAU_MAC_DINH = ("#276D73", "#AE5339", "#756388", "#92702E", "#58764F", "#496489")

THANG_MAU_TRE = LinearSegmentedColormap.from_list(
    "ty_le_tre", ["#EDF5F2", "#87AAA3", "#255963"]
).with_extremes(bad="white")
THANG_MAU_THOI_TIET = LinearSegmentedColormap.from_list(
    "thoi_tiet", [(0, "#FBF1E6"), (0.3, "#DDB49C"), (0.6, "#A9634C"), (1, "#773C30")]
).with_extremes(bad="white")


class BoBieuDo:
    """Vẽ các kết quả có dữ liệu từ một đối tượng phân tích.
    Tham so:
        phan_tich: bộ phân tích dùng chung với bước lập bảng.
    Tra ve:
        Bộ vẽ dùng Matplotlib, không mở cửa sổ.
    Ngoai le:
        DuLieuError: bảng không hợp lệ khi phân tích.
    """

    def __init__(self, phan_tich: PhanTichJFK) -> None:
        self.pt = phan_tich
        self.cfg = phan_tich.ch["bieu_do"]
        self.mau = self.cfg.get("mau", MAU_MAC_DINH)
        self.mau_nhom = {
            "Tham chiếu": self.mau[0], "Bất lợi": self.mau[1],
            "Hãng bay": self.mau[0], "Thời tiết": self.mau[1],
            "Hệ thống hàng không": self.mau[2],
            "Máy bay đến muộn": self.mau[3], "An ninh": self.mau[4],
        }
        self.mau_nhom.update({
            "Dông": self.mau[2], "Mưa": self.mau[0],
            "Sương / mù": self.mau[3], "Tuyết / băng": self.mau[-1],
            "Không ghi nhận hiện tượng": MAU_TRUNG_TINH,
            "Đông": self.mau[0], "Xuân": self.mau[4],
            "Hạ": self.mau[3], "Thu": self.mau[2],
        })
        for cot in ("Reporting_Airline", "Year"):
            for i, v in enumerate(sorted(self.pt.df[cot].dropna().unique())):
                self.mau_nhom[str(v)] = self.mau[i % len(self.mau)]
        self._khung_ghep = None
        self.nhan_tre = f"Trễ từ {self.pt.a['tre_phut']} phút"

    def _mau_cot(self, gia_tri):
        return [self.mau_nhom.get(str(v), self.mau[i % len(self.mau)])
                for i, v in enumerate(gia_tri)]

    def _khung(self, tieu_de, x, y):
        if self._khung_ghep is not None:
            fig = self._khung_ghep
            ax = fig.subplots()
            fig.subplots_adjust(left=0.12, right=0.95, top=0.76, bottom=0.25)
            fig.text(0.08, 0.92, fill(tieu_de, 49), fontsize=12,
                     weight="bold", color=MAU_CHU, va="top")
            self._o_co_du_lieu = True
        else:
            fig = Figure(figsize=self.cfg["kich_thuoc"], facecolor="white")
            ax = fig.subplots()
            fig.subplots_adjust(left=0.10, right=0.96, top=0.79, bottom=0.28)
            fig.text(0.10, 0.93, fill(tieu_de, 68), fontsize=16,
                     weight="bold", color=MAU_CHU)
            d = self.pt.df
            pham_vi = (f"{self.pt.ch.san_bay} / {d.Year.min()}–{d.Year.max()}"
                       "   •   BTS × IEM")
            fig.text(0.10, 0.035, pham_vi, fontsize=9, color=MAU_CHU_PHU)
            fig.text(
                0.10, 0.105,
                f"Trễ ≥ {self.pt.a['tre_phut']} phút / chuyến không hủy có độ trễ; "
                "hủy / tổng lịch bay.\n"
                f"Cột gạch chéo: mẫu trễ < {self.pt.a['mau_nho']} chuyến. "
                "So sánh mô tả, không suy ra quan hệ nhân quả.",
                fontsize=8, color=MAU_CHU_PHU, linespacing=1.5,
            )
        ax.set_xlabel(x, labelpad=8)
        ax.set_ylabel(y, labelpad=9)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color(MAU_VIEN)
        ax.tick_params(length=0, pad=6, colors=MAU_CHU, labelsize=9)
        ax.grid(axis="y", color=MAU_LUOI)
        ax.set_axisbelow(True)
        if "%" in y:
            ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=1))
        return fig, ax

    def _luu(self, fig, ten):
        if self._khung_ghep is not None:
            return
        tep = self.thu_muc / (ten + ".png")
        fig.savefig(tep, dpi=self.cfg["dpi"], bbox_inches="tight", pad_inches=0.2)
        self.tep.append(tep)
        fig.clear()

    def _cot(self, ten, bang, cot, chi_so, tieu_de, truc, don_vi, nhan):
        if bang is None:
            return
        t = bang.dropna(subset=[cot, chi_so])
        if t.empty:
            return
        fig, ax = self._khung(tieu_de, truc, don_vi)
        x = np.arange(len(t))
        y = t[chi_so].to_numpy(dtype=float)
        cot_ve = ax.bar(x, y, width=0.62, color=self._mau_cot(t[cot]), label=nhan)
        if "mau_tre_nho" in t:
            for thanh, nho in zip(cot_ve, t.mau_tre_nho):
                if nho:
                    thanh.set_hatch("///")
                    thanh.set_edgecolor("#FFFFFF")
        if len(t) <= 12:
            ax.bar_label(cot_ve, fmt="%.1f", padding=3, fontsize=9, color=MAU_CHU)
        nhan_x = [
            fill(str(s), 18)
            .replace("Không ghi nhận hiện tượng", "Không ghi nhận\nhiện tượng")
            .replace("Hệ thống hàng không", "Hệ thống\nhàng không")
            .replace("Máy bay đến muộn", "Máy bay\nđến muộn")
            for s in t[cot]
        ]
        ax.set_xticks(x, nhan_x, rotation=25 if len(t) > 12 else 0)
        ax.set_ylim(0, max(max(y) * 1.18, 1))
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1), frameon=False, fontsize=9)
        self._luu(fig, ten)

    def _duong(self, ten, t, cot, tieu_de, truc, nhom=None):
        if t is None or t.ty_le_cham_pct.isna().all():
            return
        fig, ax = self._khung(tieu_de, truc, "Tỷ lệ trễ (%)")
        ds = [(self.nhan_tre, t)] if not nhom else t.groupby(nhom, sort=True)
        for i, (nhan, g) in enumerate(ds):
            ax.plot(
                np.arange(len(g)) if cot == "nam_thang" else g[cot],
                g.ty_le_cham_pct,
                marker="o",
                markersize=4,
                linewidth=2.3,
                color=self.mau_nhom.get(nhan, self.mau[i % len(self.mau)]),
                label=nhan,
            )
        if cot == "nam_thang":
            nhan = t[cot].unique()
            buoc = max(1, int(np.ceil(len(nhan) / 10)))
            ax.set_xticks(np.arange(0, len(nhan), buoc), nhan[::buoc], rotation=25, ha="right")
        else:
            ax.set_xticks(sorted(t[cot].unique()))
        ax.set_ylim(bottom=0)
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1), ncol=3, frameon=False, fontsize=9)
        self._luu(fig, ten)

    def _so_sanh(self, t):
        if t is None or len(t) != 2 or t.ty_le_cham_pct.isna().any():
            return
        fig, ax = self._khung(
            "Trễ khởi hành và hủy chuyến theo điều kiện thời tiết", "Chỉ tiêu", "Tỷ lệ (%)"
        )
        for i, ten in enumerate(["Tham chiếu", "Bất lợi"]):
            dong = t.loc[t.bat_loi.eq(ten)].iloc[0]
            cot = ax.bar(
                np.arange(2) + (i - 0.5) * 0.35,
                [dong.ty_le_cham_pct, dong.ty_le_huy_pct],
                width=0.33,
                color=self.mau[i % len(self.mau)],
                label=ten,
            )
            ax.bar_label(cot, fmt="%.3f%%", padding=4, fontsize=10)
        ax.set_xticks([0, 1], [self.nhan_tre + " trên chuyến đủ dữ liệu", "Hủy trên lịch bay"])
        ax.set_ylim(0, max(1, t.ty_le_cham_pct.max(), t.ty_le_huy_pct.max()) * 1.2)
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1), frameon=False, ncol=2)
        n = self.pt.a["bat_loi"]
        ax.set_xlabel(
            fill(f"Bất lợi: mưa ≥ {n['mua_in']} inch, gió ≥ {n['gio_kt']} kt "
                 f"hoặc tầm nhìn < {n['tam_nhin_dam']} dặm", 68)
        )
        self._luu(fig, "00_so_sanh_thoi_tiet")

    def _ma_tran(self, t):
        t = t.dropna(subset=["Month", "local_hour"]).copy()
        if t.empty:
            return
        t.loc[t.mau_tre_nho, "ty_le_cham_pct"] = np.nan
        mat = t.pivot(index="Month", columns="local_hour", values="ty_le_cham_pct")
        fig, ax = self._khung("Tỷ lệ trễ theo tháng và giờ dự kiến", "Giờ địa phương", "Tháng")
        ax.grid(False)
        anh = ax.imshow(mat.to_numpy(dtype=float), cmap=THANG_MAU_TRE, aspect="auto", vmin=0)
        ax.set_xticks(range(len(mat.columns)), mat.columns.astype(int))
        ax.set_yticks(range(len(mat)), mat.index)
        ax.set_title(
            f"Ô trắng: thiếu dữ liệu hoặc dưới {self.pt.a['mau_nho']} chuyến",
            loc="left",
            fontsize=10,
            pad=10,
        )
        fig.colorbar(anh, ax=ax, label="Tỷ lệ trễ (%)")
        self._luu(fig, "09_thang_gio")

    def _ngang(self, ten, bang, cot, chi_so, tieu_de, don_vi):
        if bang is None:
            return
        t = bang.dropna(subset=[cot, chi_so]).copy()
        if t.empty:
            return
        fig, ax = self._khung(tieu_de, don_vi, "")
        if self._khung_ghep is None:
            fig.set_size_inches(self.cfg["kich_thuoc"][0],
                                max(self.cfg["kich_thuoc"][1], len(t) * 0.32 + 2.8))
        fig.subplots_adjust(left=0.28)
        y = np.arange(len(t))
        thanh = ax.barh(y, t[chi_so], color=self._mau_cot(t[cot]), height=0.64,
                        label=don_vi)
        if "mau_tre_nho" in t:
            for bar, nho in zip(thanh, t.mau_tre_nho):
                if nho:
                    bar.set_hatch("///")
                    bar.set_edgecolor("white")
        ax.set_yticks(y, [fill(str(v), 24) for v in t[cot]])
        ax.invert_yaxis()
        ax.bar_label(thanh, fmt="%.1f", padding=4, fontsize=9)
        ax.grid(False)
        ax.grid(axis="x", color=MAU_LUOI)
        lo, hi = min(0, t[chi_so].min()), max(0, t[chi_so].max())
        ax.set_xlim(lo * 1.3, max(1, hi * 1.25))
        ax.axvline(0, color=MAU_TRUNG_TINH, linewidth=0.8)
        if "%" in don_vi:
            ax.xaxis.set_major_formatter(PercentFormatter(100))
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1), frameon=False, fontsize=9)
        self._luu(fig, ten)

    def _co_cau(self, ten, bang, cot, nhom, gia_tri, tieu_de, ghi_chu):
        if bang is None:
            return
        t = bang.dropna(subset=[cot, nhom, gia_tri])
        if t.empty:
            return
        mat = t.pivot(index=cot, columns=nhom, values=gia_tri)
        fig, ax = self._khung(tieu_de, "Nhóm", "Tỷ trọng (%)")
        x = np.arange(len(mat))
        day = np.zeros(len(mat))
        for i, c in enumerate(mat):
            y = mat[c].fillna(0).to_numpy(dtype=float)
            ax.bar(x, y, bottom=day, color=self.mau_nhom.get(c, self.mau[i % len(self.mau)]),
                   width=0.65, label=fill(str(c), 22))
            for j, v in enumerate(y):
                if v >= 8:
                    ax.text(j, day[j] + v / 2, f"{v:.0f}%", ha="center",
                            va="center", color="white", fontsize=9, weight="bold")
            day += y
        ax.set_xticks(x, [fill(str(v), 16) for v in mat.index])
        ax.set_ylim(0, 105)
        ax.set_xlabel(ghi_chu)
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1), ncol=3,
                  frameon=False, fontsize=8)
        self._luu(fig, ten)

    def _bo_sung(self, b):
        # Chỉ vẽ các bảng đã được PhanTichJFK tạo ra, không tính phân tích mới.
        for ten, tep, cot, tieu_de, truc in [
            ("15_theo_nam", "02_thoi_gian/nam", "Year", "năm", "Năm"),
            ("16_theo_thu", "02_thoi_gian/thu", "thu", "thứ trong tuần",
             "Thứ: 1 = thứ Hai, 7 = Chủ nhật"),
            ("17_theo_mua", "02_thoi_gian/mua", "mua_nam", "mùa", "Mùa"),
            ("18_dieu_kien_bay", "03_thoi_tiet/dieu_kien_bay", "dieu_kien_bay",
             "điều kiện bay", "VFR → LIFR: hạn chế tầm nhìn / trần mây tăng dần"),
            ("19_gio_giat", "03_thoi_tiet/gio_giat", "muc_gust", "gió giật", "Knot"),
            ("20_nhiet_do", "03_thoi_tiet/nhiet_do", "muc_tmpf", "nhiệt độ", "°F"),
            ("21_tran_may", "03_thoi_tiet/tran_may", "muc_tran_may_ft",
             "trần mây", "Độ cao trần mây (ft)"),
        ]:
            self._cot(ten, b.get(tep), cot, "ty_le_cham_pct",
                      "Tỷ lệ trễ theo " + tieu_de, truc, "Tỷ lệ trễ (%)", self.nhan_tre)
        self._duong("22_gio_thoi_tiet", b.get("03_thoi_tiet/gio_bat_loi"),
                    "local_hour", "Hai nhóm thời tiết theo giờ khởi hành",
                    "Giờ địa phương", "bat_loi")
        for ten, tep, cot, chi_so, tieu_de, don_vi in [
            ("23_diem_den", "06_diem_den/tong_hop", "Dest", "ty_le_cham_pct",
             "Tỷ lệ trễ tại các tuyến có nhiều lịch bay nhất", "Tỷ lệ trễ (%)"),
            ("24_hang_huy", "05_hang_bay/tong_hop", "Reporting_Airline", "ty_le_huy_pct",
             "Tỷ lệ hủy theo hãng báo cáo", "Tỷ lệ hủy (%)"),
            ("25_lan_banh", "09_van_hanh/lan_banh_hien_tuong", "hien_tuong",
             "trung_binh_phut", "Thời gian lăn bánh theo hiện tượng thời tiết", "Phút / chuyến"),
            ("26_ngay_nhieu_tre", "10_ngay/nhieu_tre", "FlightDate", "ty_le_cham_pct",
             "Các ngày có tỷ lệ trễ cao nhất (đủ mẫu)", "Tỷ lệ trễ (%)"),
            ("27_phan_phoi_tre", "01_tong_quan/phan_phoi_muc_tre", "muc_phut",
             "ty_trong_chuyen_pct", "Phân bố chuyến theo số phút trễ", "Tỷ trọng chuyến (%)"),
            ("28_tap_trung_phut", "10_ngay/tap_trung", "top_ngay_pct",
             "ty_trong_phut_pct", "Tổng phút trễ tập trung ở bao nhiêu ngày?",
             "Tỷ trọng phút trễ (%)"),
        ]:
            t = b.get(tep)
            if t is not None:
                if cot == "Dest":
                    t = t.nlargest(self.pt.a["top_diem_den"], "so_chuyen_lich")
                elif cot == "FlightDate":
                    t = t.head(10).copy()
                    t[cot] = pd.to_datetime(t[cot]).dt.strftime("%d/%m/%Y")
                elif cot == "top_ngay_pct":
                    t = t.copy()
                    t[cot] = t[cot].map(lambda v: f"Top {v:g}% ngày")
                self._ngang(ten, t, cot, chi_so, tieu_de, don_vi)
        t = b.get("07_huy/ly_do_theo_Year")
        self._co_cau("29_ly_do_huy", t, "Year", "ly_do", "ty_trong_pct",
                     "Cơ cấu lý do hủy chuyến theo năm", "Mẫu số: các chuyến bị hủy trong năm")
        t = b.get("08_nguyen_nhan_bts/theo_nam")
        if t is not None:
            ma = self.pt.a["nguyen_nhan"]
            t = t.melt(id_vars="Year", value_vars=[c + "_pct" for c in ma],
                       var_name="nguyen_nhan", value_name="ty_trong")
            t["nguyen_nhan"] = t.nguyen_nhan.str.removesuffix("_pct").map(ma)
            self._co_cau("30_nguyen_nhan_theo_nam", t, "Year", "nguyen_nhan", "ty_trong",
                         "Cơ cấu phút trễ khi đến theo năm",
                         "Mẫu số: tổng phút trễ được BTS phân bổ đủ năm nguyên nhân")

    @staticmethod
    def _so_dep(v, so_le=0):
        return f"{v:,.{so_le}f}".replace(",", "_").replace(".", ",").replace("_", ".")

    def _thoi_tiet_thang(self, t):
        if t is None or t.empty:
            return
        # Nhóm không có hiện tượng đã được thể hiện ở ba ô bên cạnh.
        ds = [v for v in self.pt.ch["iem"]["hien_tuong"]
              if t.hien_tuong.eq(v).any()]
        if not ds:
            return
        dem = t.pivot(index="hien_tuong", columns="Month", values="so_chuyen_lich")
        tong = t.groupby("Month").tong_chuyen_thang.first().reindex(range(1, 13))
        mat = dem.reindex(index=ds, columns=range(1, 13)).fillna(0)
        mat = mat.div(tong, axis=1) * 100
        fig, ax = self._khung("Hiện tượng chính gặp ở tháng nào?", "Tháng trong năm", "")
        fig.subplots_adjust(left=0.18, right=0.93, top=0.76, bottom=0.26)
        ax.grid(False)
        du_lieu = mat.to_numpy(dtype=float)
        vmax = max(1, float(np.nanmax(du_lieu)))
        anh = ax.imshow(du_lieu, cmap=THANG_MAU_THOI_TIET, aspect="auto", vmin=0, vmax=vmax)
        ax.set_xticks(range(12), range(1, 13))
        ax.set_yticks(range(len(ds)), [fill(v, 12) for v in ds])
        for i in range(len(ds)):
            for j in range(12):
                v = du_lieu[i, j]
                if np.isfinite(v):
                    ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=8,
                            color="white" if v > vmax * 0.6 else "black")
        fig.colorbar(anh, ax=ax, label="% lịch bay trong tháng", fraction=0.04, pad=0.025)
        ax.set_xlabel("Tháng (gộp các năm); ô = % chuyến gặp hiện tượng chính\n"
                      "Mẫu số: toàn bộ lịch bay; không phải số ngày có hiện tượng", fontsize=8)
        self._luu(fig, "31_hien_tuong_theo_thang")

    def _gio_tung_gio(self, t):
        if t is None or t.ty_le_cham_pct.isna().all():
            return
        t = t.set_index("local_hour").reindex(range(24))
        fig, ax = self._khung("Tỷ lệ trễ theo từng giờ khởi hành", "", "Tỷ lệ trễ (%)")
        x = np.arange(24)
        y = t.ty_le_cham_pct.to_numpy(dtype=float)
        co = np.isfinite(y)
        bars = ax.bar(x[co], y[co], width=0.76, color=self.mau[2], label=self.nhan_tre)
        for bar, nho in zip(bars, t.loc[co, "mau_tre_nho"]):
            if nho:
                bar.set_hatch("///")
                bar.set_edgecolor("white")
        for gio in x[~co]:
            ax.axvspan(gio - 0.45, gio + 0.45, color=MAU_LUOI, zorder=0)
        ax.set_xticks(x, [f"{g:02d}h" for g in x], rotation=60)
        ax.tick_params(axis="x", labelsize=7)
        ax.set_xlim(-0.65, 23.65)
        ax.set_ylim(0, max(1, float(np.nanmax(y)) * 1.18))
        ax.set_xlabel("Giờ địa phương: 05h = [05:00, 06:00)\n"
                      "Mỗi cột = 1 giờ; nền xám = không có chuyến đủ dữ liệu trễ", fontsize=8)
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1), frameon=False, fontsize=9)
        self._luu(fig, "32_tre_tung_gio")

    def _tong_quan_bat_loi(self, b):
        d = self.pt.df
        k = self.pt.tra_loi()
        n = len(d)
        fig = Figure(figsize=(16, 10.6), facecolor=MAU_NEN)
        fig.text(0.04, 0.965, "Tổng quan lịch bay và thời tiết bất lợi",
                 fontsize=23, weight="bold", color=MAU_CHU, va="top")
        fig.text(0.04, 0.922, "Quy mô dữ liệu → độ phủ thời tiết → trễ, hủy và mức độ trễ",
                 fontsize=11, color=MAU_CHU_PHU)
        du = int(d.du_so_do.sum())
        bat_loi = int(d.bat_loi.eq("Bất lợi").sum())
        thong_so = [
            ("CHUYẾN THEO LỊCH", self._so_dep(n), "Toàn bộ mẫu", self.mau[0]),
            ("CHUYẾN TRỄ", self._so_dep(k["so_chuyen_cham"]),
             f"{self._so_dep(k['ty_le_cham_pct'], 2)}% trên chuyến đủ độ trễ", self.mau[1]),
            ("CHUYẾN HỦY", self._so_dep(k["so_chuyen_huy"]),
             f"{self._so_dep(k['ty_le_huy_pct'], 2)}% trên toàn bộ lịch bay", self.mau[2]),
            ("PHÚT TRỄ TRUNG BÌNH", self._so_dep(k["phut_cham_tb"], 2),
             "Trên chuyến không hủy có độ trễ", self.mau[3]),
            ("ĐỦ BA SỐ ĐO", self._so_dep(du), f"{100 * du / n:.2f}% lịch bay", MAU_CHU),
            ("GẶP BẤT LỢI", self._so_dep(bat_loi),
             f"{100 * bat_loi / du:.2f}% chuyến đủ ba số đo" if du else "Chưa đủ số đo",
             self.mau[1]),
        ]
        for i, (nhan, v, note, mau) in enumerate(thong_so):
            x = 0.035 + i * 0.157
            fig.add_artist(FancyBboxPatch(
                (x, 0.765), 0.147, 0.115, transform=fig.transFigure,
                boxstyle="round,pad=0.006,rounding_size=0.01",
                facecolor="white", edgecolor=MAU_VIEN, linewidth=0.8,
            ))
            fig.text(x + 0.008, 0.858, nhan, fontsize=8, weight="bold", color=MAU_CHU_PHU)
            fig.text(x + 0.008, 0.814, v, fontsize=22, weight="bold", color=mau)
            fig.text(x + 0.008, 0.782, note, fontsize=7, color=MAU_CHU_PHU)
        grid = fig.add_gridspec(2, 3, left=0.12, right=0.97, top=0.685,
                                bottom=0.13, hspace=0.65, wspace=0.52)
        axes = [fig.add_subplot(grid[i // 3, i % 3]) for i in range(6)]
        for ax in axes:
            ax.spines[["top", "right", "left"]].set_visible(False)
            ax.spines["bottom"].set_color(MAU_VIEN)
            ax.tick_params(length=0, labelsize=8, pad=5)
            ax.grid(axis="y", color=MAU_LUOI, linewidth=0.7)
            ax.set_axisbelow(True)
        def ngang(ax, nhan, so, title, mau):
            y = np.arange(len(nhan))
            bars = ax.barh(y, so, color=mau, height=0.58)
            ax.set_yticks(y, nhan)
            ax.invert_yaxis()
            ax.set_xlim(0, max(1, max(so)) * 1.48)
            ax.bar_label(bars, labels=[f"{self._so_dep(v)} ({100*v/n:.1f}%)" for v in so],
                         padding=4, fontsize=8)
            ax.set_title(title, loc="left", fontsize=11, weight="bold", pad=13)
            ax.set_xlabel("Số chuyến • % trên toàn bộ lịch bay", fontsize=8)
            ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v/1000:g}k"))
            ax.grid(False)
            ax.grid(axis="x", color=MAU_LUOI, linewidth=0.7)
        trang_thai = [int(d.tre.eq(0).sum()), int(d.tre.eq(1).sum()),
                      int(d.Cancelled.eq(1).sum()),
                      int((d.Cancelled.ne(1) & d.tre.isna()).sum())]
        ngang(axes[0], [f"Dưới {self.pt.a['tre_phut']} phút", self.nhan_tre,
                        "Hủy", "Thiếu độ trễ"], trang_thai,
              "01  Lịch bay theo trạng thái", [self.mau[0], self.mau[1],
                                               self.mau[2], MAU_TRUNG_TINH])
        tham = int(d.bat_loi.eq("Tham chiếu").sum())
        ngang(axes[1], ["Tham chiếu", "Bất lợi", "Thiếu bộ ba số đo"],
              [tham, bat_loi, n-du], "02  Độ phủ thời tiết và quy mô nhóm",
              [self.mau[0], self.mau[1], MAU_TRUNG_TINH])
        t = b.get("03_thoi_tiet/bat_loi")
        if t is not None:
            t = t.set_index("bat_loi").reindex(["Tham chiếu", "Bất lợi"])
            for ax, cot, title, mau_so in [
                (axes[2], "ty_le_cham_pct", "03  Tỷ lệ trễ giữa hai nhóm", "co_du_lieu_tre"),
                (axes[3], "ty_le_huy_pct", "04  Tỷ lệ hủy giữa hai nhóm", "so_chuyen_lich"),
            ]:
                bars = ax.bar([0, 1], t[cot], color=self.mau[:2], width=0.54)
                ax.bar_label(bars, labels=[f"{v:.2f}%" if pd.notna(v) else ""
                                          for v in t[cot]], padding=4, fontsize=10)
                ax.set_xticks([0, 1], [f"{v}\nn={self._so_dep(t.loc[v, mau_so])}"
                                      if pd.notna(t.loc[v, mau_so]) else f"{v}\nKhông có mẫu"
                                      for v in t.index])
                ax.set_ylim(0, max(1, t[cot].max()) * 1.25)
                ax.yaxis.set_major_formatter(PercentFormatter(100))
                ax.set_title(title, loc="left", fontsize=11, weight="bold", pad=13)
                ax.set_ylabel("Tỷ lệ (%)", fontsize=8)
                small = t.co_du_lieu_tre.lt(self.pt.a["mau_nho"])
                for bar, flag in zip(bars, small):
                    if flag:
                        bar.set_hatch("///")
                        bar.set_edgecolor("white")
            ax = axes[4]
            for i, (col, label, color) in enumerate([
                ("phut_cham_tb", "Trung bình", self.mau[2]),
                ("p90_phut", "P90", self.mau[3]),
            ]):
                bars = ax.bar(np.arange(2)+(i-0.5)*0.34, t[col], width=0.32,
                              color=color, label=label)
                ax.bar_label(bars, fmt="%.1f", padding=3, fontsize=8)
            ax.set_xticks([0, 1], ["Tham chiếu", "Bất lợi"])
            ax.set_ylabel("Phút / chuyến đủ độ trễ", fontsize=8)
            ax.set_ylim(0, max(1, t[["phut_cham_tb", "p90_phut"]].max().max())*1.28)
            ax.set_title("05  Mức trễ trung bình và P90", loc="left",
                         fontsize=11, weight="bold", pad=13)
            ax.legend(frameon=False, fontsize=8, loc="upper left")
        else:
            for ax in axes[2:5]:
                ax.text(0.5, 0.5, "Chưa đủ số đo thời tiết", ha="center", transform=ax.transAxes)
        t = b.get("03_thoi_tiet/so_yeu_to")
        ax = axes[5]
        if t is not None:
            t = t.dropna(subset=["so_yeu_to", "ty_le_cham_pct"])
            if not t.empty:
                ax.plot(t.so_yeu_to.astype(float), t.ty_le_cham_pct,
                        color=MAU_TRUNG_TINH, linewidth=1.8, linestyle="--", zorder=2)
                ax.scatter(t.so_yeu_to.astype(float), t.ty_le_cham_pct,
                           s=140, c=self._mau_cot(t.so_yeu_to),
                           edgecolor="white", linewidth=1.2, zorder=3)
                for _, row in t.iterrows():
                    ax.annotate(f"{row.ty_le_cham_pct:.1f}%\nn={self._so_dep(row.co_du_lieu_tre)}",
                                (float(row.so_yeu_to), row.ty_le_cham_pct),
                                xytext=(0, 16), textcoords="offset points", ha="center", fontsize=8)
                ax.set_xticks(t.so_yeu_to.astype(int))
                ax.set_xlim(float(t.so_yeu_to.min())-0.5, float(t.so_yeu_to.max())+0.5)
                ax.set_ylim(0, max(1, t.ty_le_cham_pct.max())*1.4)
                ax.yaxis.set_major_formatter(PercentFormatter(100))
        ax.set_title("06  Số yếu tố bất lợi và tỷ lệ trễ", loc="left",
                     fontsize=11, weight="bold", pad=13)
        ax.set_xlabel("Số yếu tố bất lợi • n = chuyến đủ độ trễ trong nhóm", fontsize=8)
        nguong = self.pt.a["bat_loi"]
        fig.text(0.04, 0.065,
                 f"{self.pt.ch.san_bay} | {d.Year.min()}–{d.Year.max()} | BTS × IEM. "
                 f"Bất lợi: mưa ≥ {nguong['mua_in']} inch, gió ≥ {nguong['gio_kt']} kt "
                 f"hoặc tầm nhìn < {nguong['tam_nhin_dam']} dặm.", fontsize=9, color=MAU_CHU_PHU)
        fig.text(0.04, 0.035,
                 "n = mẫu số của tỷ lệ. P90: 90% chuyến có độ trễ không vượt mức này. "
                 "Gạch chéo: mẫu trễ nhỏ. So sánh mô tả, không suy ra nhân quả.",
                 fontsize=9, color=MAU_CHU_PHU)
        self._luu(fig, "insight_01_bat_loi")

    def _doi_chieu_cung_lich(self, t):
        if t is None:
            return
        t = t.dropna(subset=["chenh_tho_diem_pct", "chenh_cung_lich_diem_pct"])
        if t.empty:
            return
        fig, ax = self._khung("Chênh lệch thô và sau đối chiếu cùng lịch", "", "")
        fig.subplots_adjust(left=0.37, right=0.95, bottom=0.22)
        y = np.arange(len(t))
        for i, (_, row) in enumerate(t.iterrows()):
            ax.plot([row.chenh_tho_diem_pct, row.chenh_cung_lich_diem_pct], [i, i],
                    color=MAU_VIEN, linewidth=3, zorder=1)
            ax.annotate(f"{row.chenh_cung_lich_diem_pct:+.2f}",
                        (row.chenh_cung_lich_diem_pct, i),
                        xytext=(6, 5), textcoords="offset points", fontsize=8)
        ax.scatter(t.chenh_tho_diem_pct, y, color=self.mau[2], s=48,
                   label="Thô", zorder=3)
        ax.scatter(t.chenh_cung_lich_diem_pct, y, color=self.mau[1], s=48,
                   label="Cùng năm-tháng và giờ", zorder=3)
        nhan = [fill(row.so_sanh, 25) +
                f"\nn={self._so_dep(row.n_xet_co_doi_chieu)}/{self._so_dep(row.n_nhom_xet)}"
                for _, row in t.iterrows()]
        ax.set_yticks(y, nhan)
        ax.tick_params(axis="y", labelsize=7)
        ax.invert_yaxis()
        lo = min(0, t[["chenh_tho_diem_pct", "chenh_cung_lich_diem_pct"]].min().min())
        hi = max(1, t[["chenh_tho_diem_pct", "chenh_cung_lich_diem_pct"]].max().max())
        ax.set_xlim(lo-0.7, hi*1.2)
        ax.axvline(0, color=MAU_TRUNG_TINH, linewidth=1)
        ax.grid(False)
        ax.grid(axis="x", color=MAU_LUOI)
        ax.set_xlabel("Chênh lệch tỷ lệ trễ (điểm phần trăm)\n"
                      "n = chuyến xét có đối chiếu / toàn bộ chuyến xét", fontsize=8)
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1), frameon=False, fontsize=8)
        self._luu(fig, "33_doi_chieu_cung_lich")

    def _hang_cung_lich(self, t):
        if t is None:
            return
        t = t.dropna(subset=["chenh_diem_pct"]).sort_values("chenh_diem_pct")
        if t.empty:
            return
        fig, ax = self._khung("Hãng so với các hãng khác cùng lịch", "", "")
        fig.subplots_adjust(left=0.18, right=0.93, bottom=0.24)
        y = np.arange(len(t))
        bars = ax.barh(y, t.chenh_diem_pct,
                       color=[self.mau[4] if v < 0 else self.mau[1] for v in t.chenh_diem_pct])
        ax.set_yticks(y, [f"{r.Reporting_Airline}\nn={self._so_dep(r.so_chuyen)}"
                         for _, r in t.iterrows()])
        ax.tick_params(axis="y", labelsize=7)
        ax.invert_yaxis()
        ax.bar_label(bars, fmt="%+.1f", padding=4, fontsize=8)
        ax.axvline(0, color=MAU_CHU_PHU, linewidth=1)
        ax.set_xlim(min(0, t.chenh_diem_pct.min())*1.3,
                    max(1, t.chenh_diem_pct.max())*1.3)
        ax.grid(False)
        ax.grid(axis="x", color=MAU_LUOI)
        ax.set_xlabel("Chênh lệch (điểm phần trăm)\n"
                      "Xanh: thấp hơn nền; hồng: cao hơn nền các hãng khác", fontsize=8)
        self._luu(fig, "34_hang_cung_lich")

    def _thoi_tiet_tung_hang(self, t):
        if t is None:
            return
        t = t.dropna(subset=["tre_tham_chieu_pct", "tre_bat_loi_pct"])
        t = t.sort_values("chenh_diem_pct")
        if t.empty:
            return
        fig, ax = self._khung("Chênh lệch thời tiết có giống nhau ở mọi hãng?", "", "")
        fig.subplots_adjust(left=0.29, right=0.94, bottom=0.23)
        y = np.arange(len(t))
        for i, (_, row) in enumerate(t.iterrows()):
            ax.plot([row.tre_tham_chieu_pct, row.tre_bat_loi_pct], [i, i],
                    color=MAU_VIEN, linewidth=3)
        for cot, nhan, mau in [("tre_tham_chieu_pct", "Tham chiếu", self.mau[0]),
                               ("tre_bat_loi_pct", "Bất lợi", self.mau[1])]:
            ax.scatter(t[cot], y, s=46, color=mau, label=nhan, zorder=3)
        for i, (_, row) in enumerate(t.iterrows()):
            if row.mau_nho:
                ax.scatter([row.tre_tham_chieu_pct, row.tre_bat_loi_pct], [i, i],
                           s=100, facecolors="none", edgecolors=MAU_CHU, zorder=4)
        ax.set_yticks(y, [f"{r.Reporting_Airline}: {self._so_dep(r.n_bat_loi)}/"
                         f"{self._so_dep(r.n_tham_chieu)}" for _, r in t.iterrows()])
        ax.tick_params(axis="y", labelsize=8)
        ax.invert_yaxis()
        ax.set_xlim(0, max(1, t[["tre_tham_chieu_pct", "tre_bat_loi_pct"]].max().max())*1.13)
        ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
        ax.grid(False)
        ax.grid(axis="x", color=MAU_LUOI)
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1), frameon=False, fontsize=8, ncol=2)
        ax.set_xlabel("Tỷ lệ trễ (%) • nhãn hãng: n bất lợi / n tham chiếu\n"
                      "Vòng đen: ít mẫu; so sánh trong hãng chưa đối chiếu lịch", fontsize=8)
        self._luu(fig, "35_thoi_tiet_tung_hang")

    def _chenh_theo_gio(self, t):
        if t is None:
            return
        t = t.dropna(subset=["chenh_diem_pct"]).sort_values("local_hour")
        if t.empty:
            return
        fig, ax = self._khung("Khoảng cách hai nhóm thời tiết theo giờ", "", "Điểm phần trăm")
        bars = ax.bar(t.local_hour, t.chenh_diem_pct,
                      color=[self.mau[4] if v < 0 else self.mau[1] for v in t.chenh_diem_pct])
        for bar, nho in zip(bars, t.mau_nho):
            if nho:
                bar.set_hatch("///")
                bar.set_edgecolor("white")
        du = t.loc[~t.mau_nho]
        if not du.empty:
            row = du.loc[du.chenh_diem_pct.idxmax()]
            ax.annotate(f"{row.chenh_diem_pct:+.2f} đpt\nn bất lợi={self._so_dep(row.n_bat_loi)}",
                        (row.local_hour, row.chenh_diem_pct),
                        xytext=(-50, 18), textcoords="offset points", fontsize=8,
                        arrowprops={"arrowstyle": "-", "color": MAU_CHU_PHU})
        ax.axhline(0, color=MAU_CHU_PHU, linewidth=1)
        ax.set_xticks(t.local_hour, [f"{int(v):02d}h" for v in t.local_hour], rotation=50)
        ax.tick_params(axis="x", labelsize=7)
        ax.set_ylim(min(0, t.chenh_diem_pct.min())-1.5,
                    max(1, t.chenh_diem_pct.max())*1.45)
        ax.set_xlabel("Giờ địa phương • bất lợi − tham chiếu\n"
                      "So sánh trong giờ, chưa đối chiếu cùng năm-tháng", fontsize=8)
        self._luu(fig, "36_chenh_theo_gio")

    def _quanh_moc_gio(self, t, huy=False):
        cot = "ty_le_huy_pct" if huy else "ty_le_cham_pct"
        if t is None or t[cot].isna().all():
            return
        t = t.sort_values("lech_gio")
        title = ("Hủy chuyến và số mốc quan sát được" if huy
                 else "Thời tiết và trễ biến đổi khác nhịp")
        fig, ax = self._khung(title, "", "Tỷ lệ (%)")
        if huy:
            ax.plot(t.lech_gio, t.ty_le_huy_pct, color=self.mau[2], marker="o",
                    linewidth=2.5, label="Hủy / lịch bay")
            for _, row in t.iterrows():
                ax.annotate(f"n={int(row.so_moc)}", (row.lech_gio, row.ty_le_huy_pct),
                            xytext=(0, 9), textcoords="offset points", ha="center", fontsize=7)
            ax.set_ylim(0, max(1, t.ty_le_huy_pct.max())*1.45)
        else:
            for col, nhan, color in [("bat_loi_pct", "Bất lợi / chuyến đủ ba số đo", self.mau[1]),
                                     ("ty_le_cham_pct", "Trễ / chuyến đủ độ trễ", self.mau[0])]:
                ax.plot(t.lech_gio, t[col], color=color, marker="o", linewidth=2.5, label=nhan)
            ax.set_ylim(0, 105)
        ax.axvline(0, color=MAU_CHU_PHU, linestyle="--", linewidth=1.2)
        ax.set_xticks(t.lech_gio, [f"{int(v):+d}" for v in t.lech_gio])
        ax.set_xlabel("Giờ so với mốc bất lợi (0)\n"
                      "n = số mốc còn quan sát được; mẫu thay đổi theo độ lệch", fontsize=8)
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1), frameon=False, fontsize=8)
        self._luu(fig, "37_quanh_moc_huy" if huy else "37_quanh_moc_gio")

    def _truoc_trong_sau(self, t, thoi_tiet=False):
        if t is None or t.empty:
            return
        t = t.copy()
        t["ngay_moc"] = pd.to_datetime(t.ngay_moc)
        title = "Mức bất lợi quanh những ngày được chọn" if thoi_tiet else (
            "Tỷ lệ trễ trước, trong và sau từng ngày mốc")
        fig, ax = self._khung(title, "Ngày so với mốc", "Tỷ lệ trễ (%)")
        fig.subplots_adjust(bottom=0.23)
        if thoi_tiet:
            mat = t.pivot(index="ngay_moc", columns="lech_ngay", values="bat_loi_pct")
            ax.grid(False)
            anh = ax.imshow(mat.to_numpy(dtype=float), cmap=THANG_MAU_THOI_TIET, aspect="auto",
                            vmin=0, vmax=100)
            ax.set_xticks(range(len(mat.columns)), [f"{int(v):+d}" for v in mat.columns])
            ax.set_yticks(range(len(mat)), [v.strftime("%d/%m/%Y") for v in mat.index])
            ax.set_ylabel("Ngày mốc được chọn", fontsize=9)
            for i in range(len(mat)):
                for j in range(len(mat.columns)):
                    v = mat.iloc[i, j]
                    if pd.notna(v):
                        ax.text(j, i, f"{v:.0f}%", ha="center", va="center", fontsize=9,
                                color="white" if v > 60 else "black")
            fig.colorbar(anh, ax=ax, label="% chuyến đủ ba số đo gặp bất lợi",
                         fraction=0.04, pad=0.025)
        else:
            for i, (ngay, g) in enumerate(t.groupby("ngay_moc", sort=True)):
                y = g.ty_le_cham_pct.mask(g.mau_tre_nho)
                ax.plot(g.lech_ngay, y, marker="o", linewidth=2.4,
                        color=self.mau[i % len(self.mau)], label=ngay.strftime("%d/%m/%Y"))
                moc = g.loc[g.lech_ngay.eq(0) & ~g.mau_tre_nho]
                if not moc.empty:
                    r = moc.iloc[0]
                    ax.annotate(f"{r.ty_le_cham_pct:.1f}% (n={int(r.co_du_lieu_tre)})",
                                (0, r.ty_le_cham_pct), xytext=(5, -17 if i % 2 else 8),
                                textcoords="offset points", fontsize=7,
                                color=self.mau[i % len(self.mau)])
            ax.axvline(0, color=MAU_CHU_PHU, linestyle="--", linewidth=1)
            ax.set_xticks(sorted(t.lech_ngay.unique()))
            ax.set_ylim(0, max(1, t.ty_le_cham_pct.max())*1.35)
            ax.legend(loc="lower left", bbox_to_anchor=(0, 1), ncol=3,
                      frameon=False, fontsize=8)
        ax.set_xlabel("Ngày so với ngày mốc (0)\n"
                      "Chọn ngày có tỷ lệ bất lợi cao; cửa sổ không chồng nhau", fontsize=8)
        self._luu(fig, "38_su_kien_thoi_tiet" if thoi_tiet else "38_su_kien_tre")

    def _ve_ghep(self, b):
        # Mỗi ô gọi lại hàm vẽ từ bảng gốc, không ghép ảnh PNG đã xuất.
        # Cấu trúc: phương thức, tham số của phương thức đó.
        def cot(tep, khoa, chi_so, tieu_de, truc, don_vi="Tỷ lệ trễ (%)"):
            return (self._cot, ("", b.get(tep), khoa, chi_so,
                                tieu_de, truc, don_vi, don_vi))

        def duong(tep, khoa, tieu_de, truc, nhom=None):
            return (self._duong, ("", b.get(tep), khoa, tieu_de, truc, nhom))

        def ngang(t, khoa, chi_so, tieu_de, don_vi):
            return (self._ngang, ("", t, khoa, chi_so, tieu_de, don_vi))

        w = "03_thoi_tiet/"
        g = "02_thoi_gian/"
        self._tong_quan_bat_loi(b)
        nhom = [
            ("insight_02_hien_tuong", "Một hiện tượng, nhiều khía cạnh vận hành",
             "Đọc trễ, hủy, mức trễ cạnh phân bố hiện tượng chính theo tháng.", [
                cot(w + "hien_tuong", "hien_tuong", "ty_le_cham_pct",
                    "Tỷ lệ trễ khởi hành", "Hiện tượng"),
                cot(w + "hien_tuong", "hien_tuong", "ty_le_huy_pct",
                    "Tỷ lệ hủy trên lịch bay", "Hiện tượng", "Tỷ lệ hủy (%)"),
                cot(w + "hien_tuong", "hien_tuong", "phut_cham_tb",
                    "Số phút trễ trung bình", "Hiện tượng", "Phút / chuyến"),
                (self._thoi_tiet_thang, (b.get(w + "hien_tuong_theo_thang"),)),
            ]),
        ]
        cac_nguong = [
            ("luong_mua", "muc_p01i", "Lượng giáng thủy", "Inch trong giờ qua"),
            ("tam_nhin", "muc_vsby", "Tầm nhìn", "Dặm"),
            ("toc_do_gio", "muc_sknt", "Tốc độ gió", "Knot"),
            ("gio_giat", "muc_gust", "Gió giật", "Knot"),
            ("nhiet_do", "muc_tmpf", "Nhiệt độ", "°F"),
            ("tran_may", "muc_tran_may_ft", "Trần mây", "Feet"),
        ]
        nhom.append(("insight_03_nguong_thoi_tiet", "Các ngưỡng thời tiết và tỷ lệ trễ",
                     "Cùng chỉ tiêu tỷ lệ trễ; mỗi ô giữ đơn vị của yếu tố thời tiết.",
                     [cot(w + tep, khoa, "ty_le_cham_pct", ten, truc)
                      for tep, khoa, ten, truc in cac_nguong]))
        nhom.append(("insight_04_thoi_gian", "Trễ khởi hành qua các lớp thời gian",
                     "Đối chiếu theo tháng, từng giờ khởi hành, mùa và thứ trong tuần.", [
            duong(g + "nam_thang", "nam_thang", "Diễn biến trong kỳ nghiên cứu", "Năm–tháng"),
            (self._gio_tung_gio, (b.get(g + "gio"),)),
            cot(g + "mua", "mua_nam", "ty_le_cham_pct", "So sánh các mùa", "Mùa"),
            cot(g + "thu", "thu", "ty_le_cham_pct", "Nhịp theo thứ trong tuần",
                "1 = thứ Hai; 7 = Chủ nhật"),
        ]))
        nhom.append(("insight_05_gio_khoi_hanh", "Giờ khởi hành trong bối cảnh thời tiết",
                     "Ma trận chỉ vị trí tháng–giờ; đường biểu diễn giúp đối chiếu hai nhóm.", [
            (self._ma_tran, (b[g + "gio_thang"],)),
            duong(g + "gio", "local_hour", "Tỷ lệ trễ chung theo giờ", "Giờ địa phương"),
            duong(w + "gio_bat_loi", "local_hour", "Hai nhóm thời tiết theo giờ",
                  "Giờ địa phương", "bat_loi"),
            cot(w + "dieu_kien_bay", "dieu_kien_bay", "ty_le_cham_pct",
                "Đối chiếu theo điều kiện bay", "VFR → LIFR: hạn chế tăng dần"),
        ]))
        t = b.get("06_diem_den/tong_hop")
        if t is not None:
            t = t.nlargest(self.pt.a["top_diem_den"], "so_chuyen_lich")
        nhom.append(("insight_06_hang_va_tuyen", "Hãng bay và các tuyến nhiều lịch bay",
                     "Tỷ lệ trễ và hủy có mẫu số riêng; đối chiếu thêm lịch bay khi diễn giải.", [
            ngang(b.get("05_hang_bay/tong_hop"), "Reporting_Airline", "ty_le_cham_pct",
                  "Tỷ lệ trễ theo hãng", "Tỷ lệ trễ (%)"),
            ngang(b.get("05_hang_bay/tong_hop"), "Reporting_Airline", "ty_le_huy_pct",
                  "Tỷ lệ hủy theo hãng", "Tỷ lệ hủy (%)"),
            ngang(t, "Dest", "ty_le_cham_pct", "Tuyến nhiều lịch bay nhất", "Tỷ lệ trễ (%)"),
        ]))
        t = b.get("08_nguyen_nhan_bts/theo_nam")
        if t is not None:
            ma = self.pt.a["nguyen_nhan"]
            t = t.melt(id_vars="Year", value_vars=[c + "_pct" for c in ma],
                       var_name="nguyen_nhan", value_name="ty_trong")
            t["nguyen_nhan"] = t.nguyen_nhan.str.removesuffix("_pct").map(ma)
        nhom.append(("insight_07_nguyen_nhan", "Hai cách đọc nguyên nhân trong BTS",
                     "Lý do hủy và phút trễ khi đến là hai loại kết quả khác nhau.", [
            ngang(b.get("08_nguyen_nhan_bts/co_cau"), "nguyen_nhan", "ty_trong_phut_pct",
                  "Cơ cấu tổng phút trễ khi đến", "Tỷ trọng phút (%)"),
            (self._co_cau, ("", b.get("07_huy/ly_do_theo_Year"), "Year", "ly_do",
                           "ty_trong_pct", "Lý do hủy qua các năm", "Trong số chuyến hủy")),
            (self._co_cau, ("", t, "Year", "nguyen_nhan", "ty_trong",
                           "Phút trễ khi đến qua các năm", "Trong tổng phút được phân bổ")),
        ]))
        t = b.get("10_ngay/nhieu_tre")
        if t is not None:
            t = t.head(10).copy()
            t["FlightDate"] = pd.to_datetime(t.FlightDate).dt.strftime("%d/%m/%Y")
        tap_trung = b.get("10_ngay/tap_trung")
        if tap_trung is not None:
            tap_trung = tap_trung.copy()
            tap_trung["top_ngay_pct"] = tap_trung.top_ngay_pct.map(lambda v: f"Top {v:g}% ngày")
        nhom.append(("insight_08_muc_do_va_ngay", "Độ dài trễ và những ngày tập trung trễ",
                     "Phân bố số chuyến khác với tỷ trọng tổng phút trễ; đọc cả hai.", [
            ngang(b.get("01_tong_quan/phan_phoi_muc_tre"), "muc_phut", "ty_trong_chuyen_pct",
                  "Phân bố số chuyến theo số phút trễ", "Tỷ trọng chuyến (%)"),
            ngang(tap_trung, "top_ngay_pct", "ty_trong_phut_pct",
                  "Tổng phút trễ tập trung ở nhóm ngày nào?", "Tỷ trọng phút (%)"),
            ngang(t, "FlightDate", "ty_le_cham_pct",
                  "Các ngày có tỷ lệ trễ cao (đủ mẫu)", "Tỷ lệ trễ (%)"),
            duong("10_ngay/quanh_gio_bat_loi", "lech_gio",
                  "Quanh mốc giờ thời tiết bất lợi", "Số giờ so với mốc bất lợi"),
        ]))
        cung_lich = b.get("04_so_sanh/cung_thang_gio")
        ghi_chu_lich = ("Đối chiếu cùng năm-tháng và giờ; "
                        "chưa loại hết khác biệt hãng, tuyến và vận hành.")
        if cung_lich is not None:
            dong = cung_lich.loc[cung_lich.so_sanh.eq("Bất lợi so với tham chiếu")]
            if not dong.empty:
                r = dong.iloc[0]
                ghi_chu_lich = (f"Bất lợi − tham chiếu: {r.chenh_tho_diem_pct:+.2f} đpt (thô) → "
                                f"{r.chenh_cung_lich_diem_pct:+.2f} đpt (cùng năm-tháng và giờ).")
        nhom.append(("insight_09_doi_chieu_cung_lich", "Khác biệt còn lại khi đối chiếu cùng lịch",
                     ghi_chu_lich, [
            (self._doi_chieu_cung_lich, (cung_lich,)),
            (self._hang_cung_lich, (b.get("05_hang_bay/so_voi_hang_khac"),)),
            (self._thoi_tiet_tung_hang, (b.get("04_so_sanh/chenh_lech_hang"),)),
            (self._chenh_theo_gio, (b.get("04_so_sanh/chenh_lech_gio"),)),
        ]))
        quanh_gio = b.get("10_ngay/quanh_gio_bat_loi")
        ghi_chu_moc = "Đọc đồng thời diễn biến quanh mốc giờ và từng trường hợp ngày cụ thể."
        if quanh_gio is not None:
            moc = quanh_gio.loc[quanh_gio.lech_gio.eq(0)]
            sau = quanh_gio.loc[quanh_gio.lech_gio.gt(0)].dropna(subset=["ty_le_cham_pct"])
            if not moc.empty and not sau.empty:
                a = moc.iloc[0]
                z = sau.loc[sau.ty_le_cham_pct.idxmax()]
                ghi_chu_moc = (f"Trễ tại mốc: {a.ty_le_cham_pct:.2f}% → "
                               f"{z.ty_le_cham_pct:.2f}% ở +{int(z.lech_gio)} giờ; "
                               f"bất lợi: {a.bat_loi_pct:.1f}% → {z.bat_loi_pct:.1f}%.")
        nhom.append(("insight_10_quanh_dot_bat_loi", "Quanh mốc bất lợi: trễ có giảm ngay?",
                     ghi_chu_moc, [
            (self._quanh_moc_gio, (quanh_gio,)),
            (self._quanh_moc_gio, (quanh_gio, True)),
            (self._truoc_trong_sau, (b.get("10_ngay/truoc_trong_sau"),)),
            (self._truoc_trong_sau, (b.get("10_ngay/truoc_trong_sau"), True)),
        ]))
        for ten, tieu_de, ghi_chu, cac_o in nhom:
            hang = int(np.ceil(len(cac_o) / 2))
            fig = Figure(figsize=(16, 5.1 * hang + 1.7), facecolor=MAU_NEN)
            dau, than, cuoi = fig.subfigures(
                3, 1, height_ratios=[0.13, 0.78, 0.09], hspace=0
            )
            grid = than.add_gridspec(hang, 2, hspace=0.045, wspace=0.035)
            dau.text(0.035, 0.80, tieu_de, fontsize=23, weight="bold",
                     color=MAU_CHU, va="top")
            dau.text(0.035, 0.35, ghi_chu, fontsize=11, color=MAU_CHU_PHU, va="top")
            co_du_lieu = False
            try:
                for i, (ham, args) in enumerate(cac_o):
                    o = grid[i // 2, :] if len(cac_o) % 2 and i == len(cac_o) - 1 else (
                        grid[i // 2, i % 2])
                    self._khung_ghep = than.add_subfigure(o, facecolor="white")
                    self._o_co_du_lieu = False
                    ham(*args)
                    if not self._o_co_du_lieu:
                        self._khung_ghep.text(0.5, 0.5, "Không có dữ liệu phù hợp cho ô này",
                                              ha="center", color=MAU_CHU_PHU, fontsize=11)
                    co_du_lieu |= self._o_co_du_lieu
            finally:
                self._khung_ghep = None
            d = self.pt.df
            cuoi.text(0.035, 0.70,
                     f"{self.pt.ch.san_bay} | {d.Year.min()}–{d.Year.max()} | BTS × IEM   •   "
                     f"Trễ ≥ {self.pt.a['tre_phut']} phút / chuyến không hủy có độ trễ; "
                     "hủy / toàn bộ lịch bay.", fontsize=10, color=MAU_CHU_PHU)
            note = (f"Gạch chéo: mẫu trễ < {self.pt.a['mau_nho']} chuyến. "
                    "Ô trắng ma trận: thiếu/ít mẫu. So sánh mô tả, không suy ra nhân quả.")
            if ten == "insight_09_doi_chieu_cung_lich":
                note = ("Chỉ ô 1–2 đối chiếu cùng lịch; ô 3–4 so sánh trong hãng/giờ. "
                        "Đpt = điểm phần trăm. Đối chiếu mô tả, không phải tác động nhân quả.")
            elif ten == "insight_10_quanh_dot_bat_loi":
                note = ("Số mốc thay đổi theo độ lệch giờ; các ngày được chọn có mức bất lợi cao. "
                        "Không có nhóm chứng và chưa tách ảnh hưởng của lịch bay.")
            cuoi.text(0.035, 0.30, note, fontsize=10, color=MAU_CHU_PHU)
            if co_du_lieu:
                self._luu(fig, ten)
            else:
                fig.clear()

    def ve(self, thu_muc_ra: str | Path) -> list[Path]:
        """Xuất PNG có dữ liệu, cùng mẫu số với các CSV.

        Tham so:
            thu_muc_ra: thư mục duy nhất nhận hình.
        Tra ve:
            Danh sách đường dẫn đã tạo.
        Ngoai le:
            DuLieuError: không thể tổng hợp dữ liệu.
            OSError: đích không ghi được.
        """
        b = self.pt.tao_bang()
        self.thu_muc = Path(thu_muc_ra)
        self.thu_muc.mkdir(parents=True, exist_ok=True)
        self.tep = []
        kieu = self.cfg.get("kieu_xuat", "ghep")
        if kieu == "ghep":
            self._ve_ghep(b)
            return self.tep
        self._so_sanh(b.get("03_thoi_tiet/bat_loi"))
        for ten, cot, nhan, truc_y, chu_giai in [
            ("01_tre", "ty_le_cham_pct", "Tỷ lệ trễ khởi hành", "Tỷ lệ trễ (%)", self.nhan_tre),
            (
                "02_huy",
                "ty_le_huy_pct",
                "Tỷ lệ hủy chuyến",
                "Tỷ lệ hủy (%)",
                "Hủy trên tổng lịch bay",
            ),
            (
                "03_phut",
                "phut_cham_tb",
                "Số phút trễ trung bình",
                "Phút / chuyến",
                "Tính cả chuyến sớm hoặc đúng giờ",
            ),
        ]:
            self._cot(
                ten,
                b.get("03_thoi_tiet/hien_tuong"),
                "hien_tuong",
                cot,
                nhan + " theo hiện tượng thời tiết",
                "Hiện tượng chính",
                truc_y,
                chu_giai,
            )
        for ten, tep, cot, nhan, truc in [
            (
                "04_mua",
                "luong_mua",
                "muc_p01i",
                "lượng giáng thủy",
                "Giáng thủy trong giờ qua (inch)",
            ),
            ("05_tam_nhin", "tam_nhin", "muc_vsby", "tầm nhìn", "Tầm nhìn (dặm)"),
            ("06_gio", "toc_do_gio", "muc_sknt", "tốc độ gió", "Tốc độ gió (knot)"),
            (
                "07_bat_loi",
                "so_yeu_to",
                "so_yeu_to",
                "số yếu tố bất lợi",
                "Số ngưỡng bất lợi đồng thời",
            ),
        ]:
            self._cot(
                ten,
                b.get("03_thoi_tiet/" + tep),
                cot,
                "ty_le_cham_pct",
                "Tỷ lệ trễ theo " + nhan,
                truc,
                "Tỷ lệ trễ (%)",
                self.nhan_tre,
            )
        self._duong(
            "08_dien_bien",
            b["02_thoi_gian/nam_thang"],
            "nam_thang",
            "Tỷ lệ trễ khởi hành qua các tháng",
            "Năm và tháng",
        )
        self._ma_tran(b["02_thoi_gian/gio_thang"])
        self._duong(
            "10_thang_thoi_tiet",
            b.get("03_thoi_tiet/thang_bat_loi"),
            "Month",
            "Tỷ lệ trễ theo tháng và điều kiện thời tiết",
            "Tháng trong năm",
            "bat_loi",
        )
        self._duong(
            "11_gio_khoi_hanh",
            b["02_thoi_gian/gio"],
            "local_hour",
            "Tỷ lệ trễ theo giờ khởi hành dự kiến",
            "Giờ địa phương",
        )
        self._cot(
            "12_hang",
            b["05_hang_bay/tong_hop"].sort_values("ty_le_cham_pct"),
            "Reporting_Airline",
            "ty_le_cham_pct",
            "Tỷ lệ trễ của từng hãng bay",
            "Mã hãng báo cáo",
            "Tỷ lệ trễ (%)",
            self.nhan_tre,
        )
        self._cot(
            "13_nguyen_nhan",
            b.get("08_nguyen_nhan_bts/co_cau"),
            "nguyen_nhan",
            "ty_trong_phut_pct",
            "Cơ cấu số phút trễ khi đến theo BTS",
            "Nguyên nhân",
            "Tỷ trọng (%)",
            "Tỷ trọng trong tổng số phút được phân bổ",
        )
        self._duong(
            "14_quanh_gio_bat_loi",
            b.get("10_ngay/quanh_gio_bat_loi"),
            "lech_gio",
            "Tỷ lệ trễ quanh giờ có thời tiết bất lợi",
            "Số giờ so với mốc bất lợi",
        )
        self._bo_sung(b)
        if kieu == "tat-ca":
            self._ve_ghep(b)
        return self.tep


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Vẽ các hình phân tích từ bảng chuyến bay đã ghép.

    Tham so:
        df: bảng chuyến bay đã ghép IEM.
        thu_muc_ra: nơi lưu PNG.
    Tra ve:
        Đường dẫn các hình vừa tạo.
    Ngoai le:
        DuLieuError: không có dữ liệu phân tích.
        ThieuCotError: thiếu cột bắt buộc.
    """
    return BoBieuDo(PhanTichJFK(df, CauHinh())).ve(thu_muc_ra)
