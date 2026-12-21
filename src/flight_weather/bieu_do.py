"""Biểu đồ từ đúng các bảng thống kê dùng để xuất CSV."""

from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter

from .cau_hinh import CauHinh
from .phan_tich import PhanTichJFK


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
        self.mau = ["#126D78", "#C0522B", "#465486", "#99631D", "#71547D"]
        self.nhan_tre = f"Trễ từ {self.pt.a['tre_phut']} phút"

    def _khung(self, tieu_de, x, y):
        fig = Figure(figsize=self.cfg["kich_thuoc"], facecolor="white")
        ax = fig.subplots()
        fig.subplots_adjust(left=0.10, right=0.96, top=0.79, bottom=0.23)
        fig.text(0.10, 0.91, tieu_de, fontsize=16, weight="bold", color="#122E43")
        d = self.pt.df
        pham_vi = f"{self.pt.ch.san_bay}   /   {d.Year.min()}–{d.Year.max()}    •    BTS × IEM"
        fig.text(0.10, 0.035, pham_vi, fontsize=9, color="#435A69")
        ax.set_xlabel(x, labelpad=8)
        ax.set_ylabel(y, labelpad=9)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color("#B2C5CA")
        ax.tick_params(length=0, pad=6, colors="#294451", labelsize=9)
        ax.grid(axis="y", color="#DFE8EB")
        ax.set_axisbelow(True)
        if "%" in y:
            ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=1))
        return fig, ax

    def _luu(self, fig, ten):
        tep = self.thu_muc / (ten + ".png")
        fig.savefig(tep, dpi=self.cfg["dpi"], bbox_inches="tight", pad_inches=0.2)
        self.tep.append(tep)
        fig.clear()

    def _cot(self, ten, bang, cot, chi_so, tieu_de, truc, don_vi, nhan):
        if bang is None:
            return
        t = bang.dropna(subset=[chi_so])
        if t.empty:
            return
        fig, ax = self._khung(tieu_de, truc, don_vi)
        x = np.arange(len(t))
        y = t[chi_so].to_numpy(dtype=float)
        cot_ve = ax.bar(x, y, width=0.62, color=self.mau[0], label=nhan)
        if len(t) <= 12:
            ax.bar_label(cot_ve, fmt="%.1f", padding=3, fontsize=9, color="#173A4E")
        nhan_x = [
            str(s)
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
                color=self.mau[i],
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
                color=self.mau[i],
                label=ten,
            )
            ax.bar_label(cot, fmt="%.3f%%", padding=4, fontsize=10)
        ax.set_xticks([0, 1], [self.nhan_tre + " trên chuyến đủ dữ liệu", "Hủy trên lịch bay"])
        ax.set_ylim(0, max(1, t.ty_le_cham_pct.max(), t.ty_le_huy_pct.max()) * 1.2)
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1), frameon=False, ncol=2)
        n = self.pt.a["bat_loi"]
        ax.set_xlabel(
            f"Bất lợi khi mưa ≥ {n['mua_in']} inch, gió ≥ {n['gio_kt']} kt "
            f"hoặc tầm nhìn < {n['tam_nhin_dam']} dặm"
        )
        self._luu(fig, "00_so_sanh_thoi_tiet")

    def _ma_tran(self, t):
        t = t.loc[~t.mau_tre_nho]
        if t.empty:
            return
        mat = t.pivot(index="Month", columns="local_hour", values="ty_le_cham_pct")
        fig, ax = self._khung("Tỷ lệ trễ theo tháng và giờ dự kiến", "Giờ địa phương", "Tháng")
        ax.grid(False)
        anh = ax.imshow(mat.to_numpy(dtype=float), cmap="YlGnBu", aspect="auto", vmin=0)
        ax.set_xticks(range(len(mat.columns)), mat.columns.astype(int))
        ax.set_yticks(range(len(mat)), mat.index)
        ax.set_title(
            f"Ô trắng có dưới {self.pt.a['mau_nho']} chuyến đủ dữ liệu",
            loc="left",
            fontsize=10,
            pad=10,
        )
        fig.colorbar(anh, ax=ax, label="Tỷ lệ trễ (%)")
        self._luu(fig, "09_thang_gio")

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
