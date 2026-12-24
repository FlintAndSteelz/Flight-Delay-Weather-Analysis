"""Biểu đồ từ đúng các bảng thống kê dùng để xuất CSV."""

from pathlib import Path
from textwrap import fill

import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter

from .cau_hinh import CauHinh
from .phan_tich import PhanTichJFK


HINH_NGUONG = [
    ("04_mua", "p01i", "Lượng giáng thủy trong giờ qua"),
    ("05_tam_nhin", "vsby", "Tầm nhìn"),
    ("06_gio", "sknt", "Tốc độ gió"),
    ("19_gio_giat", "gust", "Gió giật"),
    ("20_nhiet_do", "tmpf", "Nhiệt độ"),
    ("21_tran_may", "tran_may_ft", "Trần mây"),
]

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

    def _cot_nguong(self, ten, bang, yeu_to, nhan):
        if bang is None:
            return
        t = bang.loc[bang.yeu_to.eq(yeu_to)]
        if not t.empty:
            self._cot(ten, t, "muc", "ty_le_cham_pct", "Tỷ lệ trễ theo " + nhan.lower(),
                      f"{nhan} ({t.don_vi.iloc[0]})", "Tỷ lệ trễ (%)", self.nhan_tre)

    def _bo_sung(self, b):
        # Chỉ vẽ các bảng đã được PhanTichJFK tạo ra, không tính phân tích mới.
        for ten, tep, cot, tieu_de, truc in [
            ("15_theo_nam", "02_thoi_gian/nam", "Year", "năm", "Năm"),
            ("16_theo_thu", "02_thoi_gian/thu", "thu", "thứ trong tuần",
             "Thứ: 1 = thứ Hai, 7 = Chủ nhật"),
            ("17_theo_mua", "02_thoi_gian/mua", "mua_nam", "mùa", "Mùa"),
            ("18_dieu_kien_bay", "03_thoi_tiet/dieu_kien_bay", "dieu_kien_bay",
             "điều kiện bay", "VFR → LIFR: hạn chế tầm nhìn / trần mây tăng dần"),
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
            ("25_lan_banh", "03_thoi_tiet/hien_tuong", "hien_tuong",
             "phut_lan_banh_tb", "Thời gian lăn bánh theo hiện tượng thời tiết", "Phút / chuyến"),
            ("26_ngay_nhieu_tre", "10_ngay/tung_ngay", "FlightDate", "ty_le_cham_pct",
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
                elif chi_so == "phut_lan_banh_tb":
                    t = t.drop(columns="mau_tre_nho")
                elif cot == "FlightDate":
                    t = t.dropna(subset=["hang_ty_le_tre"]).nsmallest(10, "hang_ty_le_tre").copy()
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

    def _trang_bao_cao(self, tieu_de, mo_ta, ghi_chu, cao=8.5):
        fig = Figure(figsize=(16, cao), facecolor="#FBFAF7")
        fig.text(0.045, 0.95, tieu_de, fontsize=24, weight="bold", color=MAU_CHU)
        fig.text(0.045, 0.90, mo_ta, fontsize=12, color=MAU_CHU_PHU)
        nam = self.pt.df.Year
        fig.text(0.045, 0.032, f"{self.pt.ch.san_bay}  |  {nam.min()}–{nam.max()}  |  BTS × IEM"
                 f"     •     {ghi_chu}", fontsize=10, color=MAU_CHU_PHU)
        return fig

    @staticmethod
    def _truc_bao_cao(ax, tieu_de):
        ax.set_title(tieu_de, loc="left", fontsize=14, weight="bold", pad=13, color=MAU_CHU)
        ax.set_facecolor("none")
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6, labelcolor=MAU_CHU_PHU)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color=MAU_LUOI)
        ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))

    def _gia_tri(self, v, so_le=1, don_vi=""):
        return self._so_dep(v, so_le) + don_vi if pd.notna(v) else "—"

    @staticmethod
    def _bang_bao_cao(ax, cot, dong, do_rong):
        ax.set_axis_off()
        bang = ax.table(cellText=dong, colLabels=cot, colWidths=do_rong,
                        cellLoc="right", bbox=[0, 0, 1, 1])
        bang.auto_set_font_size(False)
        bang.set_fontsize(10)
        for (i, j), o in bang.get_celld().items():
            o.set_linewidth(0)
            o.set_facecolor("#E6EEEB" if i == 0 else ("#F0F3F0" if i % 2 == 0 else "#FBFAF7"))
            o.set_text_props(ha="left" if j == 0 else "right", color=MAU_CHU,
                             weight="bold" if i == 0 else "normal")
        return bang

    def _vong_ty_trong(self, ax, so, nhan, mau, tong, tam):
        ax.set_axis_off()
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        vong = ax.inset_axes([0, 0.01, 0.46, 0.98])
        vong.pie(so, colors=mau, startangle=90, counterclock=False,
                 wedgeprops={"width": 0.23, "edgecolor": "#FBFAF7", "linewidth": 0.8})
        vong.text(0, 0, tam, ha="center", va="center", weight="bold", color=MAU_CHU)
        for i, (v, ten, m) in enumerate(zip(so, nhan, mau)):
            y = 0.5 + ((len(so) - 1) / 2 - i) * 0.19
            ax.scatter(0.49, y, s=60, color=m)
            ax.text(0.53, y, ten, va="center", fontsize=10)
            ax.text(0.99, y, f"{self._so_dep(v)}  ·  {self._gia_tri(100 * v / tong, 2, '%')}",
                    ha="right", va="center",
                    fontsize=10, weight="bold")

    def _tong_quan_bat_loi(self, b):
        k = self.pt.tra_loi()
        n, du = k["so_chuyen_lich"], k["so_chuyen_du_so_do"]
        co_tre, tre, huy = k["so_chuyen_co_do_tre"], k["so_chuyen_cham"], k["so_chuyen_huy"]
        bat_loi = int(self.pt.df.bat_loi.eq("Bất lợi").sum())
        nguong = self.pt.a["bat_loi"]
        fig = self._trang_bao_cao(
            "Tổng quan lịch bay và thời tiết bất lợi",
            f"{self._so_dep(tre)} / {self._so_dep(co_tre)} chuyến không hủy có dữ liệu trễ "
            f"đã khởi hành trễ từ {self.pt.a['tre_phut']} phút ({self._gia_tri(k['ty_le_cham_pct'], 2, '%')})."
            f"   Trung bình {self._gia_tri(k['phut_cham_tb'], 2)} phút trên cùng mẫu.",
            f"Bất lợi khi mưa ≥ {self._gia_tri(nguong['mua_in'])} inch, gió ≥ {nguong['gio_kt']} kt "
            f"hoặc tầm nhìn < {nguong['tam_nhin_dam']} dặm.", cao=9)
        grid = fig.add_gridspec(2, 2, left=0.05, right=0.965, bottom=0.15, top=0.80,
                                height_ratios=[1, 1.05], wspace=0.20, hspace=0.42)
        trang, phu, nhom, yeu_to = [fig.add_subplot(o) for o in grid]
        for ax, title in zip([trang, phu, nhom, yeu_to],
                             ["Trạng thái trên toàn bộ lịch bay", "Thời tiết trên toàn bộ lịch bay",
                              "Tỷ lệ trễ và hủy theo nhóm thời tiết", "Tỷ lệ trễ theo số yếu tố bất lợi"]):
            self._truc_bao_cao(ax, title)
        so = [co_tre - tre, tre, huy]
        nhan = [f"Dưới {self.pt.a['tre_phut']} phút", f"Trễ ≥ {self.pt.a['tre_phut']} phút", "Hủy"]
        if n > co_tre + huy:
            so.append(n - co_tre - huy)
            nhan.append("Thiếu độ trễ")
        self._vong_ty_trong(trang, so, nhan, [*self.mau[:3], MAU_TRUNG_TINH], n,
                            f"{self._so_dep(n)}\nlịch bay")
        self._vong_ty_trong(phu, [du - bat_loi, bat_loi, n - du],
                            ["Tham chiếu", "Bất lợi", "Thiếu số đo"],
                            [*self.mau[:2], MAU_TRUNG_TINH], n,
                            f"{self._so_dep(du)}\nđủ số đo\n{self._gia_tri(100 * du / n, 2, '%')}")
        t = b.get("03_thoi_tiet/bat_loi")
        if t is not None and not t.empty:
            t = t.set_index("bat_loi").reindex(["Tham chiếu", "Bất lợi"])
            chi_tieu = ["ty_le_cham_pct", "ty_le_huy_pct"]
            mau_so = ["co_du_lieu_tre", "so_chuyen_lich"]
            x = np.arange(len(chi_tieu))
            for i, (ten, row) in enumerate(t.iterrows()):
                y = row[chi_tieu].to_numpy(dtype=float)
                vi_tri = x + (i - 0.5) * 0.36
                nhom.bar(vi_tri, y, width=0.33, color=self.mau[i], label=ten)
                for vi_tri_cot, v, cot_n in zip(vi_tri, y, mau_so):
                    nhan = (f"{self._gia_tri(v, 2, '%')}\nn = {self._gia_tri(row[cot_n], 0)}"
                            if np.isfinite(v) else "Không có mẫu")
                    nhom.annotate(nhan, (vi_tri_cot, v if np.isfinite(v) else 0),
                                  xytext=(0, 4), textcoords="offset points",
                                  ha="center", va="bottom", fontsize=9)
            nhom.set_xticks(x, [f"Trễ ≥ {self.pt.a['tre_phut']} phút\nTrên chuyến không hủy có độ trễ",
                                "Hủy chuyến\nTrên toàn bộ lịch bay của nhóm"])
            nhom.set_xlim(-0.52, 1.52)
            nhom.set_ylim(0, max(1, t[chi_tieu].max().max()) * 1.45)
            nhom.legend(loc="upper center", ncol=2, frameon=False, fontsize=9)
        else:
            nhom.set_axis_off()
            nhom.text(0.1, 0.5, "Chưa có chuyến đủ ba số đo")
        t = b.get("03_thoi_tiet/so_yeu_to")
        yeu_to.set_xticks(range(4))
        yeu_to.set_xlim(-0.4, 3.4)
        yeu_to.set_xlabel("Số yếu tố bất lợi  •  n = chuyến không hủy có độ trễ trong nhóm", labelpad=10)
        if t is not None and t.ty_le_cham_pct.notna().any():
            t = t.set_index("so_yeu_to").reindex(range(4))
            yeu_to.plot(t.index, t.ty_le_cham_pct, color=self.mau[0], marker="o", linewidth=2)
            yeu_to.set_ylim(0, max(1, t.ty_le_cham_pct.max()) * 1.28)
            for i, row in t.dropna(subset=["ty_le_cham_pct"]).iterrows():
                yeu_to.annotate(self._gia_tri(row.ty_le_cham_pct, 1, "%"), (i, row.ty_le_cham_pct),
                                xytext=(0, 8), textcoords="offset points", ha="center", weight="bold")
            yeu_to.set_xticks(t.index, [f"{i}\nn = {self._gia_tri(v, 0)}"
                                       for i, v in t.co_du_lieu_tre.items()])
        else:
            yeu_to.text(0.5, 0.5, "Chưa có dữ liệu trễ", ha="center", transform=yeu_to.transAxes)
        self._luu(fig, "insight_01_bat_loi")

    def _hien_tuong_van_hanh(self, b):
        t = b.get("03_thoi_tiet/hien_tuong")
        thang = b["03_thoi_tiet/hien_tuong_theo_thang"]
        ds = list(self.pt.ch["iem"]["hien_tuong"])
        d = self.pt.df
        phut_tre = {ten: d.loc[d.hien_tuong.eq(ten), "phut_khi_tre"].dropna().to_numpy(dtype=float)
                    for ten in ("Dông", "Mưa")}
        moc_dai = 120
        mo_ta = "Tần suất gặp thời tiết, tỷ lệ trễ và thời gian chờ khi khởi hành trễ."
        if all(len(v) for v in phut_tre.values()):
            ty_le = {ten: self._gia_tri(100 * np.mean(v >= moc_dai), 1, "%")
                     for ten, v in phut_tre.items()}
            mo_ta = (f"Trong số chuyến đã trễ, {ty_le['Dông']} trễ ít nhất {moc_dai} phút khi gặp dông. "
                     f"Ở nhóm gặp mưa, tỷ lệ này là {ty_le['Mưa']}.")
        fig = self._trang_bao_cao(
            "Một hiện tượng, nhiều khía cạnh vận hành", mo_ta,
            f"Trễ ≥ {self.pt.a['tre_phut']} phút và phút trung bình tính trên chuyến không hủy có độ trễ. "
            "Tỷ lệ hủy tính trên lịch bay của từng nhóm.", cao=10)
        grid = fig.add_gridspec(2, 2, left=0.065, right=0.965, top=0.81, bottom=0.15,
                                width_ratios=[1, 1.4], height_ratios=[1.15, 1], wspace=0.32, hspace=0.60)
        bong = fig.add_subplot(grid[0, 0])
        nhiet = fig.add_subplot(grid[0, 1])
        bang = fig.add_subplot(grid[1, 0])
        self._truc_bao_cao(bong, "Tỷ lệ trễ và hủy")
        bong.set_xlabel("Tỷ lệ trễ khởi hành (%)")
        bong.set_ylabel("Tỷ lệ hủy (%)")
        bang.set_axis_off()
        if t is not None and not t.empty:
            t = t.sort_values("ty_le_cham_pct", ascending=False)
            mau = self._mau_cot(t.hien_tuong)
            dong = []
            for r, color in zip(t.itertuples(), mau):
                ten = r.hien_tuong.replace("Không ghi nhận hiện tượng", "Không ghi nhận")
                dong.append([ten, self._gia_tri(r.ty_le_cham_pct, 1, "%"),
                             self._gia_tri(r.ty_le_huy_pct, 1, "%"), self._gia_tri(r.phut_cham_tb)])
                if pd.notna(r.phut_cham_tb):
                    bong.scatter(r.ty_le_cham_pct, r.ty_le_huy_pct, s=12 * r.phut_cham_tb,
                                 color=color, edgecolor="white", linewidth=1, alpha=0.9)
            moc = t.loc[t.hien_tuong.eq("Không ghi nhận hiện tượng")]
            if not moc.empty:
                bong.axhline(moc.ty_le_huy_pct.iloc[0], color=MAU_TRUNG_TINH, ls=":", zorder=0)
                bong.axvline(moc.ty_le_cham_pct.iloc[0], color=MAU_TRUNG_TINH, ls=":", zorder=0)
            bong.margins(x=0.17, y=0.23)
            bang_mau = self._bang_bao_cao(bang, ["Hiện tượng", "Trễ", "Hủy", "Phút TB"],
                                          dong, [0.42, 0.19, 0.18, 0.21])
            for i, color in enumerate(mau, 1):
                bang_mau[i, 0].get_text().set_color(color)
                bang_mau[i, 0].get_text().set_weight("bold")
        else:
            bong.text(0.5, 0.5, "Chưa có quan trắc ghép được", ha="center", transform=bong.transAxes)
        self._truc_bao_cao(nhiet, "Tỷ lệ lịch bay gặp từng hiện tượng theo tháng")
        nhiet.grid(False)
        tong = thang.groupby("Month").tong_chuyen_thang.first().reindex(range(1, 13))
        dem = thang.pivot(index="hien_tuong", columns="Month", values="so_chuyen_lich")
        mat = dem.reindex(index=ds, columns=tong.index).fillna(0).div(tong, axis=1) * 100
        anh = nhiet.imshow(mat, aspect="auto", cmap="YlOrBr", vmin=0, vmax=max(1, mat.max().max()))
        nhiet.set_xticks(range(12), range(1, 13))
        nhiet.set_yticks(range(len(ds)), ds)
        for (i, j), v in np.ndenumerate(mat.to_numpy()):
            nhiet.text(j, i, self._gia_tri(v), ha="center", va="center", fontsize=9,
                       color="white" if anh.norm(v) > 0.58 else MAU_CHU)
        nhiet.set_xlabel("Tháng trong năm  •  Mẫu số là toàn bộ lịch bay trong tháng", labelpad=10)
        fig.colorbar(anh, ax=nhiet, fraction=0.025, pad=0.025, label="% lịch bay")
        # Các khoảng gấp đôi nhau để biểu diễn cả đuôi dài trên trục log2.
        nguong = self.pt.a["tre_phut"]
        cao_nhat = max([moc_dai, nguong] + [v.max() for v in phut_tre.values() if len(v)])
        so_khoang = int(np.floor(np.log2(cao_nhat / nguong))) + 1
        bien = nguong * 2.0 ** np.arange(so_khoang + 1)
        cac_o = grid[1, 1].subgridspec(1, 2, wspace=0.20)
        truc_chung = None
        for i, (ten, v) in enumerate(phut_tre.items()):
            ax = fig.add_subplot(cac_o[i], sharey=truc_chung)
            self._truc_bao_cao(ax, f"{ten}  ·  {self._so_dep(len(v))} chuyến trễ")
            if len(v):
                ax.hist(v, bins=bien, weights=np.full(len(v), 100.0 / len(v)),
                        color=self.mau_nhom[ten], edgecolor="white", linewidth=0.8)
            else:
                ax.text(0.5, 0.5, "Chưa có chuyến trễ", ha="center", transform=ax.transAxes)
            ax.set_xscale("log", base=2)
            nhan_x = bien[::max(1, int(np.ceil(len(bien) / 8)))]
            ax.set_xticks(nhan_x, [f"{m:g}" for m in nhan_x], fontsize=8)
            ax.set_xlim(bien[0], bien[-1])
            ax.set_xlabel("Phút trễ khởi hành (thang log₂)")
            if moc_dai >= nguong:
                ax.axvline(moc_dai, ls="--", linewidth=1.2, color=MAU_CHU)
            if i == 0:
                ax.set_ylabel("% chuyến đã trễ trong nhóm")
                truc_chung = ax
            else:
                ax.tick_params(labelleft=False)
        chu_thich = ("Diện tích bong bóng tỷ lệ với phút trễ trung bình. "
                     "Đường chấm đánh dấu nhóm không ghi nhận hiện tượng.")
        if moc_dai >= nguong:
            chu_thich += f" Đường đứt trên histogram đánh dấu {moc_dai} phút."
        fig.text(0.065, 0.083, chu_thich, fontsize=10, color=MAU_CHU_PHU)
        self._luu(fig, "insight_02_hien_tuong")

    def _thoi_gian(self, b):
        ty_le = 100 * self.pt.df.tre.mean()
        fig = self._trang_bao_cao(
            "Trễ khởi hành qua các lớp thời gian",
            f"Tỷ lệ trễ toàn kỳ là {self._gia_tri(ty_le, 1, '%')}. Đường đứt thể hiện mốc này.",
            f"Trễ ≥ {self.pt.a['tre_phut']} phút. Mẫu số là chuyến không hủy có số phút trễ "
            "trong từng nhóm thời gian.", cao=9)
        grid = fig.add_gridspec(2, 2, left=0.065, right=0.965, top=0.81, bottom=0.12,
                                wspace=0.19, hspace=0.50)
        thang, gio, mua, thu = [fig.add_subplot(o) for o in grid]
        for ax, title in zip([thang, gio, mua, thu],
                             ["Diễn biến theo tháng", "Theo giờ khởi hành dự kiến",
                              "So sánh các mùa", "Theo thứ trong tuần"]):
            self._truc_bao_cao(ax, title)
            ax.axhline(ty_le, ls="--", linewidth=1.3, color=MAU_TRUNG_TINH, zorder=1)
        g = "02_thoi_gian/"
        thang_tre = b[g + "nam_thang"].set_index("nam_thang").ty_le_cham_pct
        thang_tre.index = pd.PeriodIndex(thang_tre.index, freq="M")
        ky = pd.period_range(thang_tre.index.min(), thang_tre.index.max(), freq="M")
        y = thang_tre.reindex(ky).to_numpy(dtype=float)
        x = np.arange(len(ky))
        thang.plot(x, y, color=self.mau[0], marker="o", markersize=4, linewidth=2.5)
        thang.fill_between(x, 0, y, color=self.mau[0], alpha=0.08)
        buoc = max(1, int(np.ceil(len(ky) / 8)))
        thang.set_xticks(x[::buoc], ky[::buoc].strftime("%m/%y"))
        gio_tre = b[g + "gio"].set_index("local_hour").ty_le_cham_pct.reindex(range(24))
        co = gio_tre.dropna()
        mau = np.where(co > ty_le, self.mau[2], MAU_TRUNG_TINH)
        gio.vlines(co.index, 0, co, colors=mau, linewidth=2)
        gio.scatter(co.index, co, color=mau, s=34)
        for h in gio_tre.index[gio_tre.isna()]:
            gio.axvspan(h - 0.5, h + 0.5, color=MAU_LUOI, zorder=0)
        gio.set_xticks(range(0, 24, 2), [f"{h:02d}h" for h in range(0, 24, 2)])
        gio.set_xlim(-0.5, 23.5)
        gio.set_xlabel("Giờ địa phương  •  Nền xám = thiếu dữ liệu trễ")
        tran = max(1, np.nanmax(y), co.max(), ty_le) * 1.15
        for ax in [thang, gio]:
            ax.set_ylim(0, tran)

        ds_mua = self.pt.a["mua"]
        ten_mua = [*ds_mua[1:], ds_mua[0]]
        theo_mua = b[g + "mua"].set_index("mua_nam").ty_le_cham_pct.reindex(ten_mua)
        mau = [self.mau[3] if v == theo_mua.max() else
               self.mau[0] if v == theo_mua.min() else MAU_TRUNG_TINH for v in theo_mua]
        cot = mua.bar(ten_mua, theo_mua, width=0.58, color=mau)
        mua.bar_label(cot, labels=[self._gia_tri(v, 1, "%") for v in theo_mua], padding=5)
        mua.set_ylim(0, max(1, ty_le, theo_mua.max()) * 1.23)
        theo_thu = b[g + "thu"].set_index("thu").ty_le_cham_pct.reindex(range(1, 8))
        thu.plot(theo_thu.index, theo_thu, marker="o", color=self.mau[0], linewidth=2)
        for i, v in theo_thu.dropna().items():
            thu.annotate(self._gia_tri(v, 1, "%"), (i, v), xytext=(0, 9),
                         textcoords="offset points", ha="center", weight="bold")
        thu.set_xticks(range(1, 8), ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "CN"])
        thu.margins(x=0.07, y=0.32)
        self._luu(fig, "insight_04_thoi_gian")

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
        t = t.dropna(subset=["chenh_cung_lich_diem_pct"]).sort_values("chenh_cung_lich_diem_pct")
        if t.empty:
            return
        fig, ax = self._khung("Hãng so với các hãng khác cùng lịch", "", "")
        fig.subplots_adjust(left=0.18, right=0.93, bottom=0.24)
        y = np.arange(len(t))
        bars = ax.barh(y, t.chenh_cung_lich_diem_pct,
                       color=[self.mau[4] if v < 0 else self.mau[1] for v in t.chenh_cung_lich_diem_pct])
        ax.set_yticks(y, [f"{r.Reporting_Airline}\nn={self._so_dep(r.n_cung_lich)}"
                         for _, r in t.iterrows()])
        ax.tick_params(axis="y", labelsize=7)
        ax.invert_yaxis()
        ax.bar_label(bars, fmt="%+.1f", padding=4, fontsize=8)
        ax.axvline(0, color=MAU_CHU_PHU, linewidth=1)
        ax.set_xlim(min(0, t.chenh_cung_lich_diem_pct.min())*1.3,
                    max(1, t.chenh_cung_lich_diem_pct.max())*1.3)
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
        t = t.dropna(subset=["ngay_moc"]).copy()
        if t.empty:
            return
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
        self._hien_tuong_van_hanh(b)
        nguong = b.get("03_thoi_tiet/nguong_thoi_tiet")
        self._ve_cac_o("insight_03_nguong_thoi_tiet", "Các ngưỡng thời tiết và tỷ lệ trễ",
                     "Tỷ lệ trễ theo từng yếu tố và đơn vị đo.", [
            (self._cot_nguong, ("", nguong, yeu_to, nhan)) for _, yeu_to, nhan in HINH_NGUONG
        ])
        self._thoi_gian(b)
        nhom = []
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
        t = b.get("10_ngay/tung_ngay")
        if t is not None:
            t = t.dropna(subset=["hang_ty_le_tre"]).nsmallest(10, "hang_ty_le_tre").copy()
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
            (self._hang_cung_lich, (b.get("05_hang_bay/tong_hop"),)),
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
            (self._truoc_trong_sau, (b.get("10_ngay/tung_ngay"),)),
            (self._truoc_trong_sau, (b.get("10_ngay/tung_ngay"), True)),
        ]))
        for trang in nhom:
            self._ve_cac_o(*trang)

    def _ve_cac_o(self, ten, tieu_de, ghi_chu, cac_o):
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
        for ten, yeu_to, nhan in HINH_NGUONG:
            self._cot_nguong(ten, b.get("03_thoi_tiet/nguong_thoi_tiet"), yeu_to, nhan)
        self._cot("07_bat_loi", b.get("03_thoi_tiet/so_yeu_to"), "so_yeu_to", "ty_le_cham_pct",
                  "Tỷ lệ trễ theo số yếu tố bất lợi", "Số ngưỡng bất lợi đồng thời",
                  "Tỷ lệ trễ (%)", self.nhan_tre)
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
