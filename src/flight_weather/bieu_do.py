"""Truc quan hoa ket qua phan tich chuyen bay JFK va thoi tiet IEM."""
from pathlib import Path
import logging
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .lop_co_so import DuLieuHongError, ThieuCotError
from .phan_tich import BoPhanTichChuyenBayThoiTiet

logger = logging.getLogger(__name__)


class BoVeBieuDoChuyenBay:
    """Lop tao va luu cac bieu do phan tich tac dong cua thoi tiet va van hanh hang khong."""

    THU_TU_THOI_TIET = ["Clear", "Fog_Mist", "Rain", "Snow_Ice", "Thunderstorm"]
    NHAN_THOI_TIET = {
        "Clear": "Troi quang\n(Clear)",
        "Fog_Mist": "Suong mu\n(Fog/Mist)",
        "Rain": "Mua\n(Rain)",
        "Snow_Ice": "Tuyet/Bang\n(Snow/Ice)",
        "Thunderstorm": "Dong bao\n(Thunderstorm)",
    }

    def __init__(self, dpi: int = 150, nguong_tre_phut: int = 15) -> None:
        """Khoi tao bo ve bieu do.

        Tham so:
            dpi: do phan giai anh xuat ra (toi thieu 150 theo quy dinh).
            nguong_tre_phut: nguong so phut tinh la tre chuyen (mac dinh 15).
        """
        self.dpi = max(150, int(dpi))
        self.nguong_tre_phut = int(nguong_tre_phut)
        plt.rcParams["axes.unicode_minus"] = False

    def ve_tat_ca(
        self,
        df_hop_nhat: pd.DataFrame,
        thu_muc_xuat: str | Path,
        ten_tep: dict[str, str] | None = None,
    ) -> list[Path]:
        """Ve toan bo 4 bieu do phan tich va tra ve danh sach duong dan tep anh da luu.

        Tham so:
            df_hop_nhat: bang du lieu da hop nhat giua chuyen bay va thoi tiet.
            thu_muc_xuat: duong dan thu muc luu cac tep .png.
            ten_tep: tu dien anh xa ma hinh ('h1'..'h4') sang ten tep .png.

        Tra ve:
            Danh sach cac doi tuong Path toi cac tep bieu do da tao.

        Ngoai le:
            DuLieuHongError: khi bang du lieu dau vao bi rong.
            ThieuCotError: khi bang thieu cac cot nghiep vu bat buoc.
        """
        if df_hop_nhat.empty:
            raise DuLieuHongError("Bang du lieu dau vao de ve bieu do bi rong.")

        cot_bat_buoc = {
            "wxcodes",
            "Weather_Severity",
            "Cancelled",
            "DepDelay",
            "DepDelayMinutes",
            "Sched_Dep_Hour",
            "TaxiOut",
        }
        thieu = cot_bat_buoc - set(df_hop_nhat.columns)
        if thieu:
            raise ThieuCotError(f"Bang du lieu thieu cac cot de ve bieu do: {sorted(thieu)}")

        out_dir = Path(thu_muc_xuat)
        out_dir.mkdir(parents=True, exist_ok=True)

        ds_ten = {
            "h1": "h1_ty_le_tre_huy_theo_thoi_tiet.png",
            "h2": "h2_tuong_quan_spearman_va_tam_nhin.png",
            "h3": "h3_phan_tich_hang_khong_khi_clear.png",
            "h4": "h4_heatmap_thoi_tiet_va_taxiout.png",
        }
        if ten_tep:
            ds_ten.update(ten_tep)

        df_hop_le = df_hop_nhat.dropna(subset=["wxcodes"]).copy()
        if df_hop_le.empty:
            raise DuLieuHongError("Khong co ban ghi nao co thong tin thoi tiet de ve bieu do.")

        duong_dan_anh: list[Path] = []
        duong_dan_anh.append(self._ve_h1_doi_chung_va_loai_thoi_tiet(df_hop_le, out_dir / ds_ten["h1"]))
        duong_dan_anh.append(self._ve_h2_spearman_va_nguong_vat_ly(df_hop_le, out_dir / ds_ten["h2"]))
        duong_dan_anh.append(self._ve_h3_hang_khong_khi_clear(df_hop_le, out_dir / ds_ten["h3"]))
        duong_dan_anh.append(self._ve_h4_heatmap_va_taxiout(df_hop_le, out_dir / ds_ten["h4"]))

        logger.info("Da xuat thanh cong %d bieu do vao '%s'.", len(duong_dan_anh), out_dir)
        return duong_dan_anh

    def _ve_h1_doi_chung_va_loai_thoi_tiet(self, df: pd.DataFrame, tep_luu: Path) -> Path:
        """Hinh 1: Doi chung Clear vs Not Clear va phan ra 5 loai hinh thoi tiet."""
        bo_pt = BoPhanTichChuyenBayThoiTiet(nguong_tre_phut=self.nguong_tre_phut)
        df_dc = bo_pt.doi_chung_clear_vs_not_clear(df)
        df_th = bo_pt.bang_tong_hop_thoi_tiet(df)

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.8), dpi=self.dpi)

        # --- Khung trai: Clear vs Not Clear ---
        x1 = np.arange(len(df_dc))
        w1 = 0.35
        bars_tre1 = ax1.bar(
            x1 - w1 / 2,
            df_dc["Ty_Le_Tre_Phan_Tram"],
            width=w1,
            color="#2b5c8f",
            label="Ty le tre >= 15 phut (%)",
        )
        bars_huy1 = ax1.bar(
            x1 + w1 / 2,
            df_dc["Ty_Le_Huy_Phan_Tram"],
            width=w1,
            color="#d95f02",
            label="Ty le huy chuyen (%)",
        )

        ax1.set_xticks(x1)
        ax1.set_xticklabels(["Troi quang\n(Clear)", "Thoi tiet bat loi\n(Not Clear)"], fontsize=10)
        ax1.set_ylabel("Ty le chuyen bay (%)", fontsize=10)
        ax1.set_title("A. Doi chung 2 kich ban: Clear vs Not Clear", fontsize=11, fontweight="bold")
        ax1.set_ylim(0, max(df_dc["Ty_Le_Tre_Phan_Tram"].max() * 1.25, 10))
        ax1.grid(axis="y", linestyle="--", alpha=0.4)
        ax1.legend(frameon=True, fontsize=9)

        for bar in [*bars_tre1, *bars_huy1]:
            h = bar.get_height()
            ax1.annotate(
                f"{h:.2f}%",
                xy=(bar.get_x() + bar.get_width() / 2, h),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=9,
                fontweight="bold",
            )

        # --- Khung phai: 5 loai thoi tiet ---
        x2 = np.arange(len(df_th))
        w2 = 0.38
        bars_tre2 = ax2.bar(
            x2 - w2 / 2,
            df_th["Ty_Le_Tre_Phan_Tram"],
            width=w2,
            color="#1b7837",
            label="Ty le tre >= 15 phut (%)",
        )
        bars_huy2 = ax2.bar(
            x2 + w2 / 2,
            df_th["Ty_Le_Huy_Phan_Tram"],
            width=w2,
            color="#c51b7d",
            label="Ty le huy chuyen (%)",
        )

        nhan_x2 = [self.NHAN_THOI_TIET.get(k, k) for k in df_th["Loai_Thoi_Tiet"]]
        ax2.set_xticks(x2)
        ax2.set_xticklabels(nhan_x2, fontsize=9)
        ax2.set_ylabel("Ty le chuyen bay (%)", fontsize=10)
        ax2.set_title("B. Chi tiet theo tung loai hinh thoi tiet", fontsize=11, fontweight="bold")
        ax2.set_ylim(0, max(df_th["Ty_Le_Tre_Phan_Tram"].max() * 1.22, 10))
        ax2.grid(axis="y", linestyle="--", alpha=0.4)
        ax2.legend(frameon=True, fontsize=9)

        for bar in [*bars_tre2, *bars_huy2]:
            h = bar.get_height()
            ax2.annotate(
                f"{h:.1f}%",
                xy=(bar.get_x() + bar.get_width() / 2, h),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=8,
            )

        fig.suptitle(
            "Tac dong cua thoi tiet toi ty le tre va huy chuyen cat canh tai JFK (2022-2025)",
            fontsize=13,
            fontweight="bold",
        )
        fig.tight_layout()
        fig.savefig(tep_luu, dpi=self.dpi)
        plt.close(fig)
        return tep_luu

    def _ve_h2_spearman_va_nguong_vat_ly(self, df: pd.DataFrame, tep_luu: Path) -> Path:
        """Hinh 2: Xep hang tuong quan Spearman va duong cong nguong tam nhin (vsby)."""
        bo_pt = BoPhanTichChuyenBayThoiTiet(nguong_tre_phut=self.nguong_tre_phut)
        df_sp = bo_pt.tuong_quan_spearman(df).sort_values("He_So_Spearman", ascending=True)

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.8), dpi=self.dpi)

        # --- Khung trai: Horizontal Bar Chart Spearman ---
        mau_cot = ["#d73027" if r > 0 else "#4575b4" for r in df_sp["He_So_Spearman"]]
        bars = ax1.barh(df_sp["Bien_Thoi_Tiet"], df_sp["He_So_Spearman"], color=mau_cot, height=0.6)
        ax1.axvline(0, color="black", linewidth=0.9)
        ax1.set_xlabel("He so tuong quan hang Spearman (rho)", fontsize=10)
        ax1.set_title("A. Muc do tuong quan Spearman voi phut tre (DepDelayMinutes)", fontsize=11, fontweight="bold")
        ax1.grid(axis="x", linestyle="--", alpha=0.4)

        bien_do = max(df_sp["Tri_Tuyet_Doi_Rho"].max() * 1.35, 0.05)
        ax1.set_xlim(-bien_do, bien_do)

        for bar, (_, row) in zip(bars, df_sp.iterrows()):
            val = row["He_So_Spearman"]
            sao = "*" if row["Co_Y_Nghia_Thong_Ke"] else ""
            lech = 0.003 if val >= 0 else -0.003
            can_le = "left" if val >= 0 else "right"
            ax1.text(
                val + lech,
                bar.get_y() + bar.get_height() / 2,
                f"{val:+.4f}{sao}",
                va="center",
                ha=can_le,
                fontsize=8.5,
                fontweight="bold",
            )

        # --- Khung phai: Tac dong phi tuyen cua Tam nhin xa (vsby) ---
        cat_canh = df[df["Cancelled"] == 0].copy()
        if "vsby" in cat_canh.columns:
            bins = [-0.1, 1.0, 3.0, 6.0, 9.9, 15.0]
            labels = ["<= 1 dam\n(Rat kem)", "1 - 3 dam\n(Kem)", "3 - 6 dam\n(Trung binh)", "6 - 9.9 dam\n(Kha)", "10 dam\n(Quang)"]
            cat_canh["Nhom_Tam_Nhin"] = pd.cut(cat_canh["vsby"], bins=bins, labels=labels)
            tk_vsby = (
                cat_canh.groupby("Nhom_Tam_Nhin", observed=False)
                .agg(
                    Ty_Le_Tre=("DepDelay", lambda s: (s >= self.nguong_tre_phut).mean() * 100),
                    Tre_TB=("DepDelayMinutes", "mean"),
                )
                .reset_index()
            )

            x_v = np.arange(len(tk_vsby))
            ax2.plot(
                x_v,
                tk_vsby["Ty_Le_Tre"],
                marker="o",
                linewidth=2.5,
                color="#2b5c8f",
                label="Ty le tre >= 15 phut (%)",
            )
            ax2.set_xticks(x_v)
            ax2.set_xticklabels(tk_vsby["Nhom_Tam_Nhin"], fontsize=9)
            ax2.set_ylabel("Ty le chuyen tre (%)", color="#2b5c8f", fontsize=10)
            ax2.tick_params(axis="y", labelcolor="#2b5c8f")
            ax2.grid(True, linestyle="--", alpha=0.4)

            ax2_twin = ax2.twinx()
            ax2_twin.plot(
                x_v,
                tk_vsby["Tre_TB"],
                marker="s",
                linestyle="--",
                linewidth=2.2,
                color="#d95f02",
                label="Phut tre trung binh (phut)",
            )
            ax2_twin.set_ylabel("Phut tre trung binh (phut)", color="#d95f02", fontsize=10)
            ax2_twin.tick_params(axis="y", labelcolor="#d95f02")

            ax2.set_title("B. Hieu ung phi tuyen khi tam nhin xa (vsby) giam", fontsize=11, fontweight="bold")
            lines1, labels1 = ax2.get_legend_handles_labels()
            lines2, labels2 = ax2_twin.get_legend_handles_labels()
            ax2.legend(lines1 + lines2, labels1 + labels2, loc="upper right", fontsize=8.5)

        fig.suptitle(
            "Co che khi tuong: Xep hang Spearman va nguong suy giam tam nhin tai JFK",
            fontsize=13,
            fontweight="bold",
        )
        fig.tight_layout()
        fig.savefig(tep_luu, dpi=self.dpi)
        plt.close(fig)
        return tep_luu

    def _ve_h3_hang_khong_khi_clear(self, df: pd.DataFrame, tep_luu: Path) -> Path:
        """Hinh 3: Phan tich yeu to noi tai hang khong khi troi Clear (khung gio & nguyen nhan tre)."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.8), dpi=self.dpi)

        # --- Khung trai: Hieu ung don tre theo gio trong ngay khi troi Clear ---
        df_clear_cc = df[(df["wxcodes"] == "Clear") & (df["Cancelled"] == 0)].copy()
        tk_gio = (
            df_clear_cc.groupby("Sched_Dep_Hour")
            .agg(
                Ty_Le_Tre=("DepDelay", lambda s: (s >= self.nguong_tre_phut).mean() * 100),
                So_Chuyen=("DepDelay", "count"),
            )
            .reset_index()
        )
        # Loc cac khung gio co it nhat 50 chuyen de duong bieu dien on dinh
        tk_gio = tk_gio[tk_gio["So_Chuyen"] >= 50]

        ax1.plot(
            tk_gio["Sched_Dep_Hour"],
            tk_gio["Ty_Le_Tre"],
            marker="o",
            linewidth=2.3,
            color="#006d2c",
            label="Ty le tre khi troi quang (%)",
        )
        ax1.fill_between(tk_gio["Sched_Dep_Hour"], tk_gio["Ty_Le_Tre"], color="#74c476", alpha=0.25)
        ax1.set_xticks(range(0, 24, 2))
        ax1.set_xlabel("Gio cat canh theo lich trinh (Sched_Dep_Hour)", fontsize=10)
        ax1.set_ylabel("Ty le chuyen bi tre >= 15 phut (%)", fontsize=10)
        ax1.set_title("A. Troi quang (Clear) van tre ve chieu toi do hieu ung domino", fontsize=11, fontweight="bold")
        ax1.grid(True, linestyle="--", alpha=0.4)
        ax1.legend(loc="upper left", fontsize=9)

        # --- Khung phai: Co cau 5 nhom nguyen nhan tre BTS (Clear vs Not Clear) ---
        cot_nguyen_nhan = ["LateAircraftDelay", "CarrierDelay", "NASDelay", "WeatherDelay", "SecurityDelay"]
        nhan_nn = ["May bay den muon", "Loi hang bay", "Khong luu (NAS)", "Thoi tiet (BTS)", "An ninh"]
        mau_nn = ["#386cb0", "#fdc086", "#beaed4", "#f0027f", "#666666"]

        co_du_cot_nn = all(c in df.columns for c in cot_nguyen_nhan)
        if co_du_cot_nn:
            df_tre = df[(df["Cancelled"] == 0) & (df["DepDelay"] >= self.nguong_tre_phut)].copy()
            df_tre["Nhom_TT"] = np.where(df_tre["wxcodes"] == "Clear", "Clear (Troi quang)", "Not Clear (Thoi tiet bat loi)")

            ty_trong = {}
            for nhom in ["Clear (Troi quang)", "Not Clear (Thoi tiet bat loi)"]:
                sub = df_tre[df_tre["Nhom_TT"] == nhom]
                tong_phut = sub[cot_nguyen_nhan].sum().sum()
                if tong_phut > 0:
                    ty_trong[nhom] = (sub[cot_nguyen_nhan].sum() / tong_phut * 100).values
                else:
                    ty_trong[nhom] = np.zeros(len(cot_nguyen_nhan))

            x_nn = np.arange(2)
            day_duoi = np.zeros(2)
            for idx, (ten_hien_thi, mau) in enumerate(zip(nhan_nn, mau_nn)):
                gia_tri = np.array([ty_trong["Clear (Troi quang)"][idx], ty_trong["Not Clear (Thoi tiet bat loi)"][idx]])
                bars = ax2.bar(x_nn, gia_tri, bottom=day_duoi, width=0.48, color=mau, label=ten_hien_thi)
                for b, v in zip(bars, gia_tri):
                    if v >= 5.0:
                        ax2.text(
                            b.get_x() + b.get_width() / 2,
                            b.get_y() + v / 2,
                            f"{v:.1f}%",
                            ha="center",
                            va="center",
                            fontsize=8.5,
                            fontweight="bold",
                            color="white" if idx in (0, 3, 4) else "black",
                        )
                day_duoi += gia_tri

            ax2.set_xticks(x_nn)
            ax2.set_xticklabels(["Clear\n(Troi quang)", "Not Clear\n(Thoi tiet bat loi)"], fontsize=10)
            ax2.set_ylabel("Ty trong tong so phut tre (%)", fontsize=10)
            ax2.set_ylim(0, 105)
            ax2.set_title("B. Co cau nguyen nhan gay tre: Van hanh vs Thoi tiet", fontsize=11, fontweight="bold")
            ax2.legend(loc="upper right", bbox_to_anchor=(1.0, 1.0), fontsize=8.5)

        fig.suptitle(
            "Giai ma tre chuyen khi troi quang (Clear) va su dich chuyen nguyen nhan tre",
            fontsize=13,
            fontweight="bold",
        )
        fig.tight_layout()
        fig.savefig(tep_luu, dpi=self.dpi)
        plt.close(fig)
        return tep_luu

    def _ve_h4_heatmap_va_taxiout(self, df: pd.DataFrame, tep_luu: Path) -> Path:
        """Hinh 4: Heatmap tuong tac Thoi tiet x Gio trong ngay va Thoi gian lan banh TaxiOut."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 5.8), dpi=self.dpi)

        cat_canh = df[df["Cancelled"] == 0].copy()

        # --- Khung trai: Heatmap Ty le tre (%) theo Loai thoi tiet x Gio ---
        bang_xoay = cat_canh.pivot_table(
            index="wxcodes",
            columns="Sched_Dep_Hour",
            values="DepDelay",
            aggfunc=lambda s: (s >= self.nguong_tre_phut).mean() * 100,
        )
        hang_hien_co = [wx for wx in self.THU_TU_THOI_TIET if wx in bang_xoay.index]
        bang_xoay = bang_xoay.reindex(hang_hien_co)

        im = ax1.imshow(bang_xoay.values, aspect="auto", cmap="YlOrRd", vmin=0, vmax=80)
        ax1.set_yticks(np.arange(len(hang_hien_co)))
        ax1.set_yticklabels(hang_hien_co, fontsize=9.5)
        ax1.set_xticks(np.arange(len(bang_xoay.columns)))
        ax1.set_xticklabels(bang_xoay.columns, fontsize=8)
        ax1.set_xlabel("Gio cat canh du kien (Sched_Dep_Hour)", fontsize=10)
        ax1.set_title("A. Ma tran ty le tre (%): Thoi tiet x Khung gio", fontsize=11, fontweight="bold")
        cbar = fig.colorbar(im, ax=ax1, fraction=0.046, pad=0.04)
        cbar.set_label("Ty le tre (%)", fontsize=9)

        # --- Khung phai: Boxplot Thoi gian lan banh TaxiOut theo thoi tiet ---
        du_lieu_box = []
        nhan_box = []
        for wx in hang_hien_co:
            vals = cat_canh.loc[cat_canh["wxcodes"] == wx, "TaxiOut"].dropna().values
            if len(vals) > 0:
                du_lieu_box.append(vals)
                nhan_box.append(self.NHAN_THOI_TIET.get(wx, wx))

        bp = ax2.boxplot(
            du_lieu_box,
            tick_labels=nhan_box,
            patch_artist=True,
            showfliers=False,
            medianprops={"color": "#d73027", "linewidth": 2},
        )
        mau_box = ["#c7e9b4", "#7fcdbb", "#41b6c4", "#1d91c0", "#225ea8"]
        for patch, mau in zip(bp["boxes"], mau_box[: len(du_lieu_box)]):
            patch.set_facecolor(mau)
            patch.set_alpha(0.8)

        ax2.set_ylabel("Thoi gian lan banh ra duong bang - TaxiOut (phut)", fontsize=10)
        ax2.set_title("B. Nut that mat dat: Thoi gian lan banh (TaxiOut) keo dai", fontsize=11, fontweight="bold")
        ax2.grid(axis="y", linestyle="--", alpha=0.4)

        fig.suptitle(
            "Hieu ung khuech dai theo khung gio va un u tren duong lan TaxiOut tai JFK",
            fontsize=13,
            fontweight="bold",
        )
        fig.tight_layout()
        fig.savefig(tep_luu, dpi=self.dpi)
        plt.close(fig)
        return tep_luu


# --- Ham giao dien cong khai bat buoc theo muc 5.2 ---

def ve_bieu_do(df: pd.DataFrame, thu_muc_xuat: str | Path) -> list[Path]:
    """Ve va luu toan bo bieu do phan tich ra thu muc chi dinh.

    Tham so:
        df: bang du lieu chuyen bay da hop nhat voi thoi tiet.
        thu_muc_xuat: duong dan thu muc luu cac tep hinh .png.

    Tra ve:
        Danh sach duong dan cac tep hinh .png da duoc xuat.

    Ngoai le:
        DuLieuHongError: khi du lieu dau vao rong hoac khong hop le.
        ThieuCotError: khi thieu cac cot bat buoc de ve bieu do.
    """
    bo_ve = BoVeBieuDoChuyenBay(dpi=150)
    return bo_ve.ve_tat_ca(df_hop_nhat=df, thu_muc_xuat=thu_muc_xuat)