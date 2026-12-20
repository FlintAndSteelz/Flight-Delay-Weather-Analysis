"""Vẽ biểu đồ JFK từ các bảng phân tích của ba chương."""

from itertools import combinations
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def save(fig, path):
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


ink, teal, orange = "#173451", "#08787d", "#bd481d"


def fmt(x):
    return f"{x:,.2f}".replace(",", " ").replace(".", ",")


def num(x):
    return f"{int(x):,}".replace(",", ".")


def muc_do(s, path):
    fig, ax = plt.subplots(figsize=(12, 4.6), layout="constrained")
    pos = np.arange(len(s))
    for key, dx, color, label in [
        ("pct_chuyen", -0.19, teal, "Tỷ trọng chuyến (%)"),
        ("pct_phut", 0.19, orange, "Tỷ trọng phút trễ (%)"),
    ]:
        ax.bar_label(
            ax.bar(pos + dx, s[key], 0.38, color=color, label=label), fmt="%.1f", padding=4
        )
    ax.set_xticks(pos, s.index)
    ax.set_title("JFK  /  Phân bố theo số phút trễ khi đi · 2023–2025", loc="left", weight="bold")
    ax.legend(frameon=False)
    ax.spines[:].set_visible(False)
    ax.margins(y=0.15)
    save(fig, path)


def thoi_gian(key, title, t, path):
    z = t[t.n >= 100] if key in ("gio", "khung", "ngay") else t

    def name(k):
        if key == "gio":
            return f"{int(k):02}h"
        if key == "thang":
            return f"tháng {k}"
        return str(k)

    show = z.nlargest(10, "pct") if key == "ngay" else z
    fig, axes = plt.subplots(3, 1, figsize=(14, 8), sharex=True, layout="constrained")
    fig.suptitle(f"JFK   /   {title}   ·   2023–2025", weight="bold", fontsize=17, color=ink)
    for a, c, lab in zip(
        axes,
        ["tre", "pct", "tb_phut"],
        ["Số chuyến trễ từ 15 phút", "Tỷ lệ trễ (%)", "Phút trễ trung bình trên mỗi chuyến"],
    ):
        vals = show[c]
        x = np.arange(len(show))
        bars = a.bar(x, vals, color=[orange if v == vals.max() else teal for v in vals])
        a.set_title(lab, loc="left", weight="bold", color=ink)
        a.spines[:].set_visible(False)
        a.margins(y=0.22, x=0.015)
        a.bar_label(
            bars,
            labels=[
                (num(v) if c == "tre" else fmt(v)) if len(show) <= 24 or v == vals.max() else ""
                for v in vals
            ],
            padding=3,
            fontsize=9,
        )
    axes[-1].set_xticks(x, [name(k) for k in show.index], rotation=60 if len(x) > 24 else 0)
    save(fig, path)


def ma_tran(title, t, path):
    mat = t.pct.where(t.n >= 100).unstack()
    fig, a = plt.subplots(figsize=(13, 5), layout="constrained")
    a.imshow(mat.to_numpy(), cmap="YlGnBu", aspect="auto", vmin=0, vmax=mat.max().max())
    a.set_xticks(range(len(mat.columns)), mat.columns)
    a.set_yticks(range(len(mat)), mat.index.astype(str))
    a.set_title("JFK   /   " + title + "   ·   Tỷ lệ khởi hành trễ (%)", weight="bold", pad=16)
    for (u, v), value in np.ndenumerate(mat.to_numpy()):
        a.text(
            v,
            u,
            "—" if pd.isna(value) else f"{value:.1f}",
            ha="center",
            va="center",
            color="white" if value > mat.max().max() * 0.57 else ink,
        )
    save(fig, path)


def chart(title, subtitle, size=(11, 6)):
    fig, a = plt.subplots(figsize=size)
    fig.subplots_adjust(top=0.78, bottom=0.15, left=0.21, right=0.96)
    fig.text(0.04, 0.91, title, fontsize=17, weight="bold", color="#16364d")
    fig.text(0.04, 0.84, subtitle, fontsize=11, color="#16364d")
    a.spines[:].set_visible(False)
    a.tick_params(length=0, pad=8)
    return fig, a


def nguyen_nhan(out, summary, matrices, pairs, yearly):
    C = list(summary.index)
    L = ["Hãng bay", "Máy bay muộn", "NAS", "Thời tiết", "An ninh"]
    labels = dict(zip(C, L))
    ink = "#16364d"

    def heat(file, title, m, counts=False):
        fig, a = chart(
            title,
            "JFK  2023–2025   •   "
            + (
                "Số chuyến ghi nhận cả hai nguyên nhân. Đường chéo là tổng từng loại."
                if counts
                else "Xanh lam = cùng chiều   /   Cam = ngược chiều   /   Dấu gạch = không tính"
            ),
        )
        z = m.to_numpy(dtype=float, copy=True)
        if not counts:
            np.fill_diagonal(z, np.nan)
        im = a.imshow(
            z,
            aspect="auto",
            cmap="Blues" if counts else "RdBu",
            vmin=0 if counts else -1,
            vmax=z.max() if counts else 1,
        )
        a.set_xticks(range(5), L)
        a.set_yticks(range(5), L)
        for (i, j), v in np.ndenumerate(z):
            txt = "—" if np.isnan(v) else (f"{v:,.0f}" if counts else f"{v:+.3f}")
            a.text(
                j,
                i,
                txt,
                ha="center",
                va="center",
                weight="bold",
                color="white" if abs(v) > im.norm.vmax * 0.52 else ink,
            )
        save(fig, out / (file + ".png"))

    title = "01 · Năm nguyên nhân trễ khi đến"
    fig, a = chart(title, "Tỷ trọng tổng số phút trễ BTS phân bổ (%)")
    a.bar_label(a.barh(L, summary.pct_phut, color="#087d80"), fmt="%.2f%%", padding=4)
    a.invert_yaxis()
    a.set_xlim(0, 47)
    save(fig, out / "01_ty_trong.png")
    titles = [
        "02 · Hai nguyên nhân xuất hiện cùng nhau bao nhiêu lần?",
        "03 · Tương quan Phi giữa các cờ có trễ",
        "04 · Spearman giữa số phút trên từng chuyến",
        "05 · Spearman khi cả hai nguyên nhân đều có phút trễ",
        "06 · Spearman giữa các ngày",
    ]
    for (file, matrix), title in zip(matrices.items(), titles, strict=True):
        heat(file, title, matrix, file.startswith("02_"))
    title = "07 · Số lần đồng xuất hiện so với mức kỳ vọng"
    fig, a = chart(
        title,
        "Tỷ số = số quan sát / số kỳ vọng khi độc lập trong nhóm đến trễ. Mốc 1 biểu thị bằng kỳ vọng.",
        (13, 7),
    )
    fig.subplots_adjust(left=0.29)
    names = [labels[i] + " × " + labels[j] for i, j in combinations(C, 2)]
    a.bar_label(a.barh(names, pairs.ty_so, color="#147d83"), fmt="%.2f", padding=4)
    a.axvline(1, color=ink, ls="--")
    a.margins(x=0.13)
    save(fig, out / "07_cap.png")
    title = "08 · Tương quan theo ngày có lặp lại từng năm?"
    fig, a = chart(
        title,
        "Spearman giữa số phút bình quân trên mỗi chuyến trong ngày, tách riêng từng năm.",
        (13, 7),
    )
    fig.subplots_adjust(left=0.29)
    for year, g in yearly.groupby("nam"):
        a.scatter(g.rho_ngay, names, label=str(year), s=60)
    a.axvline(0, ls="--", color=ink)
    a.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.06))
    save(fig, out / "08_nam.png")


def so_sanh(t, title, path):
    L = ["Hãng bay", "Máy bay muộn", "NAS", "Thời tiết", "An ninh"]
    first, second = t.columns[:2]
    fig, a = chart(
        title, "Phút trễ khi đến được phân bổ trên mỗi chuyến hợp lệ, theo lịch khởi hành tại JFK."
    )
    for key, offset, color in [(first, -0.19, "#087d80"), (second, 0.19, "#a44724")]:
        a.bar_label(
            a.barh(np.arange(5) + offset, t[key], height=0.36, label=key, color=color),
            fmt="%.2f",
            padding=4,
        )
    a.set_yticks(range(5), L)
    a.invert_yaxis()
    a.margins(x=0.15)
    a.legend(loc="lower right")
    save(fig, path)


def plot_summary(summary: pd.DataFrame, output_path: Path) -> None:
    if summary.empty:
        return
    plot_data = summary.sort_values("estimated_excess_delayed_flights", ascending=True)
    fig, axes = plt.subplots(1, 2, figsize=(13, max(5, 0.85 * len(plot_data) + 1.8)))
    colors = [
        "#bd3f32" if value == plot_data["estimated_excess_delayed_flights"].max() else "#4c78a8"
        for value in plot_data["estimated_excess_delayed_flights"]
    ]

    axes[0].barh(
        plot_data["weather_type"], plot_data["estimated_excess_delayed_flights"], color=colors
    )
    axes[0].axvline(0, color="#555555", linewidth=0.8)
    axes[0].set_title("Ước tính số chuyến trễ vượt mức tham chiếu")
    axes[0].set_xlabel("Số chuyến (ước tính, đã so sánh trong nhóm tương đồng)")
    axes[0].set_ylabel("")

    axes[1].barh(
        plot_data["weather_type"], plot_data["p90_delay_among_delayed_15min"], color="#e09f3e"
    )
    axes[1].set_title("Độ trễ P90 trong các chuyến đã trễ ≥15 phút")
    axes[1].set_xlabel("Phút")
    axes[1].set_ylabel("")
    for axis in axes:
        axis.grid(axis="x", alpha=0.2)
        axis.set_axisbelow(True)

    fig.suptitle(
        "Chương 3 — Tần suất ảnh hưởng và mức độ nghiêm trọng theo loại thời tiết",
        fontsize=13,
        y=1.01,
    )
    fig.tight_layout()
    fig.savefig(output_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def hourly(table, path, labels, include_destination):
    summary = table.loc[table["Phạm vi"].eq("Theo mật độ")]
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    for ax, metric in zip(axes, ["Chênh lệch (điểm %)", "Chênh lệch (phút)"]):
        values = (
            pd.to_numeric(summary[metric], errors="coerce")
            .to_numpy(float, na_value=np.nan)
            .reshape(3, 3)
        )
        limit = max(1, np.nanmax(np.abs(values), initial=0))
        ax.imshow(values, cmap="RdBu_r", vmin=-limit, vmax=limit, aspect="auto")
        ax.set_xticks(range(3), labels, fontsize=9)
        ax.set_yticks(range(3), summary["Mật độ"].unique())
        ax.set_title(
            "Tỷ lệ trễ ≥ 15 phút (điểm %)"
            if metric.endswith("%)")
            else "Thời gian trễ trung bình (phút)",
            pad=12,
        )
        for (i, j), value in np.ndenumerate(values):
            row = summary.iloc[3 * i + j]
            n = row["Chuyến có đối chứng"]
            note = "*" if n < 30 or row["Số ngày có mẫu ghép"] < 5 else ""
            ax.text(
                j,
                i,
                f"{value:+.1f}{note}\nn = {n}" if n else "Thiếu mẫu",
                ha="center",
                va="center",
                color="white" if abs(value) > limit * 0.55 else "#142333",
            )
    fig.subplots_adjust(left=0.1, right=0.98, wspace=0.34, top=0.77, bottom=0.2)
    fig.suptitle("JFK  ·  2023–2025     |     Chênh lệch so với nhóm đối chứng", fontsize=16)
    fig.text(
        0.1,
        0.09,
        "Mật độ theo số chuyến khởi hành dự kiến trung bình của từng giờ.  n = số chuyến gặp hiện tượng ghép được đối chứng.",
    )
    fig.text(
        0.1,
        0.04,
        "* Dưới 30 chuyến hoặc dưới 5 ngày. Đối chứng cùng hãng, tháng, năm và giờ dự kiến."
        + (" Cùng điểm đến." if include_destination else ""),
    )
    fig.savefig(path.with_suffix(".png"), dpi=180)
    plt.close(fig)


def thresholds(table, path):
    fig, axes = plt.subplots(4, 2, figsize=(13, 12))
    for i, (name, group) in enumerate(table.groupby("Yếu tố", sort=False)):
        labels = group["Mức"].tolist()
        rows = group.values.tolist()
        for k, ax in enumerate(axes[i]):
            part = rows[-len(labels) :]
            values = [float(r[4 + k]) if r[2] else np.nan for r in part]
            ax.plot(labels, values, "o-", color=["#136a88", "#ba5025"][k], lw=2)
            for x, y in enumerate(values):
                if np.isfinite(y):
                    ax.annotate(
                        f"{y:.1f}", (x, y), xytext=(0, 7), textcoords="offset points", ha="center"
                    )
            ax.set_title(name, loc="left")
            ax.set_ylabel(["Trễ ≥15 phút (%)", "Trễ trung bình (phút)"][k])
            ax.set_ylim(bottom=0, top=max([v for v in values if np.isfinite(v)] + [1]) * 1.28)
            ax.grid(axis="y", alpha=0.2)
            ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("JFK 2023–2025   |   Mức trễ quan sát theo từng nấc thời tiết", fontsize=17)
    fig.text(
        0.05,
        0.02,
        "Đường biểu diễn số liệu trước khi ghép. CSV so sánh hai mức liền kề trong cùng hãng, tháng, năm và giờ dự kiến.",
    )
    fig.tight_layout(rect=[0, 0.04, 1, 0.97], h_pad=2)
    fig.savefig(path.with_suffix(".png"), dpi=155)
    plt.close(fig)


def storm_recovery(table, path):
    fig, axes = plt.subplots(2, 1, figsize=(13, 8), sharex=True)
    for ax, col in zip(axes, [3, 6]):
        ax.axvspan(1.6, 2.4, color="#ffebcd")
        for offset, color, label in [(0, "#b44624", "Quan sát"), (1, "#146886", "Đối chứng")]:
            y = table.iloc[:, col + offset].astype(float)
            ax.plot(range(len(table)), y, "o-", label=label, color=color, lw=2)
            for i, v in enumerate(y):
                if pd.notna(v):
                    ax.annotate(
                        f"{v:.1f}",
                        (i, v),
                        xytext=(0, 8 if not offset else -15),
                        textcoords="offset points",
                        ha="center",
                        color=color,
                    )
        ax.set_ylabel(table.columns[col])
        ax.margins(y=0.22)
        ax.grid(axis="y", alpha=0.2)
        ax.legend(loc="upper right")
    axes[-1].set_xticks(range(len(table)), table.iloc[:, 0])
    fig.suptitle("JFK 2023–2025   |   Trễ khởi hành trước, trong và sau dông", fontsize=17)
    fig.text(
        0.06,
        0.035,
        "Mốc 0 sau dông là bản tin đầu tiên hết dông và giáng thủy. Mỗi khoảng có thể gồm các đợt khác nhau. Loại chuyến hủy.",
    )
    fig.tight_layout(rect=[0, 0.065, 1, 0.96])
    fig.savefig(path.with_suffix(".png"), dpi=170)
    plt.close(fig)


def monthly_factors(chart, out):
    ax = chart.plot.bar(
        stacked=True,
        figsize=(13, 6),
        rot=0,
        width=0.73,
        color=["#315776", "#29857d", "#e6ad4c", "#c95140", "#8b879a"],
    )
    for i, total in enumerate(chart.sum(axis=1)):
        ax.text(i, total + 0.35, f"{total:.1f}", ha="center")
    ax.set_ylim(0, chart.sum(axis=1).max() * 1.27)
    ax.legend(ncol=5, loc="upper center")
    ax.set_ylabel("Phút trễ được BTS phân bổ / chuyến hợp lệ")
    ax.set_title("JFK 2023–2025   |   Nguyên nhân trễ khi đến theo tháng", fontsize=16)
    ax.figure.tight_layout()
    ax.figure.savefig(out / "07_tac_nhan_theo_thang.png", dpi=170)
    plt.close(ax.figure)


def seasonal_years(s, annual, out):
    fig, axes = plt.subplots(2, 1, figsize=(12, 9))
    s.plot.barh(
        stacked=True, ax=axes[0], color=["#375777", "#39928c", "#d9a74c", "#ca5144", "#999999"]
    )
    axes[0].set_title("Tỷ trọng phút trễ khi đến theo nguyên nhân BTS (%)")
    axes[0].legend(ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.1))
    annual["Chênh lệch (phút)"].unstack().plot.bar(
        ax=axes[1], rot=0, color=["#375777", "#39928c", "#ca5144"]
    )
    axes[1].set_title("Số phút trễ khởi hành trung bình chênh lệch so với đối chứng")
    axes[1].axhline(0, color="gray", lw=0.7)
    for bars in axes[1].containers:
        axes[1].bar_label(bars, fmt="%.1f", fontsize=9)
    axes[1].margins(y=0.17)
    fig.suptitle("JFK 2023–2025   |   Thời tiết và trễ chuyến theo mùa và năm", fontsize=16)
    fig.text(
        0.06,
        0.02,
        "Đối chứng cùng hãng, năm, tháng và giờ dự kiến. Mỗi năm có thể gặp các đợt thời tiết khác nhau.",
    )
    fig.tight_layout(rect=[0, 0.05, 1, 0.96])
    fig.savefig(out / "05_mua_va_nam.png", dpi=165)
    plt.close(fig)


def july(monthly, storm_days, out):
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    for ax, data, title in [
        (
            axes[0],
            monthly.pivot(index="Năm", columns="Tháng", values="rate"),
            "Tỷ lệ trễ theo tháng (%)",
        ),
        (
            axes[1],
            storm_days.pivot(index="Nhóm", columns="Kỳ", values="rate").rename(
                index={False: "Không ghi nhận dông", True: "Có dông"}
            ),
            "Tỷ lệ trễ theo ngày có và không có dông (%)",
        ),
    ]:
        data.plot.bar(ax=ax, rot=0, color=["#397887", "#c45231", "#7d96bb"])
        ax.set_title(title)
        ax.set_xlabel("")
        ax.margins(y=0.28)
        ax.legend(ncol=3, loc="upper left")
        for bars in ax.containers:
            ax.bar_label(bars, fmt="%.1f", padding=2)
    fig.suptitle("JFK 2023–2025   |   Vì sao tháng 7 trễ nhiều?", fontsize=16)
    fig.text(
        0.05,
        0.04,
        "Ngày có dông gồm mọi chuyến trong ngày địa phương có bản tin dông tại hoặc gần JFK. T6+8 gộp chuyến tháng 6 và 8.",
    )
    fig.tight_layout(rect=[0, 0.1, 1, 0.93])
    fig.savefig(out / "06_thang_7.png", dpi=165)
    plt.close(fig)
