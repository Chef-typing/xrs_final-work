"""
Generate all experiment result figures (300 DPI) for the GeoAI Flood Susceptibility
Modeling report (Naive ANN vs. PBL-ANN, Guangzhou 30m grid).

Produces 8 figures in 04_Figures/:
  1. fig01_feature_map_and_points.png      — Original MATLAB Feature map (DEM) + 2020-2022 flood points
  2. fig02_points_stats_and_factors.png    — District flood point statistics + High vs Low risk factor profile
  3. fig03_roc_curves_comparison.png       — Original-style ROC curves (PB green vs PBC red) for Naive & PBL
  4. fig04_metrics_and_stability.png       — Threshold metrics comparison + 10-seed robustness check
  5. fig05_probability_maps_grayscale.png  — Faithful reproduction of MATLAB imshow('class probability')
  6. fig06_susceptibility_maps_color.png   — Color-graded 5-class susceptibility maps + Central Guangzhou zoom
  7. fig07_calibration_diff_and_areas.png  — Spatial difference (PBL - Naive), probability histograms & grade areas
  8. fig08_training_and_ref_crosscheck.png — SCG training/validation loss curves + cross-check vs MATLAB ref rasters
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.colors as mcolors
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import scipy.io
import shapefile

# ---------------------------------------------------------------------------
# Global typography & visual style (crisp, clean academic style)
# ---------------------------------------------------------------------------
plt.rcParams["font.sans-serif"] = ["Hiragino Sans GB", "Heiti SC", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["mathtext.fontset"] = "dejavusans"
plt.rcParams["figure.dpi"] = 300
plt.rcParams["savefig.dpi"] = 300
plt.rcParams["axes.linewidth"] = 0.8
plt.rcParams["xtick.major.width"] = 0.7
plt.rcParams["ytick.major.width"] = 0.7

BASE_DIR = Path(__file__).resolve().parent.parent
ORIG_DIR = BASE_DIR / "01_原始资料" / "flood"
OUT_DIR = BASE_DIR / "03_实验结果数据"
FIG_DIR = BASE_DIR / "04_实验结果图"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def add_north_arrow(ax, x: float = 0.91, y: float = 0.93, size: float = 0.065, color: str = "#111111") -> None:
    ax.annotate(
        "N",
        xy=(x, y),
        xytext=(x, y - size),
        xycoords="axes fraction",
        textcoords="axes fraction",
        ha="center",
        va="center",
        fontsize=9,
        fontweight="bold",
        color=color,
        arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.55", color=color, lw=1.2),
    )


def add_scale_bar(ax, length_km: float, x_frac: float = 0.06, y_frac: float = 0.055, color: str = "#111111") -> None:
    xlim = ax.get_xlim()
    ylim = ax.get_ylim()
    x0 = xlim[0] + x_frac * (xlim[1] - xlim[0])
    y0 = ylim[0] + y_frac * (ylim[1] - ylim[0])
    bar_h = 0.010 * (ylim[1] - ylim[0])
    ax.plot([x0, x0 + length_km], [y0, y0], color=color, lw=2.0, solid_capstyle="butt")
    ax.plot([x0, x0], [y0 - bar_h * 0.5, y0 + bar_h * 0.8], color=color, lw=1.1)
    ax.plot([x0 + length_km, x0 + length_km], [y0 - bar_h * 0.5, y0 + bar_h * 0.8], color=color, lw=1.1)
    ax.text(
        x0 + length_km / 2.0,
        y0 + bar_h * 1.4,
        f"{length_km:.0f} km",
        ha="center",
        va="bottom",
        fontsize=8,
        color=color,
        fontweight="medium",
    )


def load_flood_points(xll: float, yll: float, xmax: float, ymax: float) -> tuple[dict, pd.DataFrame]:
    points_by_year = {}
    records = []
    for yr in ["2020", "2021", "2022"]:
        sf = shapefile.Reader(str(ORIG_DIR / "points" / f"{yr}_utm49n.shp"), encoding="utf-8")
        fnames = [f[0] for f in sf.fields[1:]]
        d_idx = fnames.index("区") if "区" in fnames else fnames.index("F2")
        xs, ys = [], []
        for sr in sf.iterShapeRecords():
            x, y = sr.shape.points[0]
            dist = str(sr.record[d_idx]).strip()
            if xll <= x <= xmax and yll <= y <= ymax:
                if "黄埔" in dist:
                    dist_clean = "黄埔区"
                elif "天河" in dist:
                    dist_clean = "天河区"
                else:
                    dist_clean = dist
                xs.append(x / 1000.0)
                ys.append(y / 1000.0)
                records.append({"year": yr, "district": dist_clean, "x_km": x / 1000.0, "y_km": y / 1000.0})
        points_by_year[yr] = (np.array(xs), np.array(ys))
    return points_by_year, pd.DataFrame(records)


def read_asc_grid(path: Path, nrows: int, ncols: int) -> np.ndarray:
    with open(path, "r", encoding="utf-8") as f:
        for _ in range(6):
            f.readline()
        arr = np.fromstring(f.read(), sep=" ", dtype=np.float32)
    return arr.reshape(nrows, ncols)


def main() -> None:
    print("Loading experiment outputs and spatial grids...")
    with open(OUT_DIR / "实验完整结果汇总.json", "r", encoding="utf-8") as f:
        res = json.load(f)

    head = scipy.io.loadmat(ORIG_DIR / "head.mat")
    nrows = int(head["nrows"].squeeze())
    ncols = int(head["ncols"].squeeze())
    cellsize = float(head["cellsize"].squeeze())
    xll = float(head["xllcorner"].squeeze())
    yll = float(head["yllcorner"].squeeze())
    xmax = xll + ncols * cellsize
    ymax = yll + nrows * cellsize
    nind = head["nind"].astype(bool)
    extent_km = [xll / 1000.0, xmax / 1000.0, yll / 1000.0, ymax / 1000.0]

    dem_grid = np.load(OUT_DIR / "feature_dem.npy")
    pred_naive = np.load(OUT_DIR / "pred_naive.npy")
    pred_pbl = np.load(OUT_DIR / "pred_pbl.npy")
    points_by_year, df_pts = load_flood_points(xll, yll, xmax, ymax)

    # Downsample factor 2 for crisp full-city maps (2568 x 1865)
    ds = 2
    nind_ds = nind[::ds, ::ds]
    dem_ds = np.ma.masked_where(nind_ds, dem_grid[::ds, ::ds])
    naive_ds = np.ma.masked_where(nind_ds, pred_naive[::ds, ::ds])
    pbl_ds = np.ma.masked_where(nind_ds, pred_pbl[::ds, ::ds])

    # =========================================================================
    # Figure 1: Original MATLAB Feature map (DEM) + 2020-2022 Flood Points
    # =========================================================================
    print("Generating fig01_feature_map_and_points.png ...")
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 5.8), constrained_layout=True)

    # Panel (a): faithful reproduction of MATLAB `imshow(reshape(allpixel(:,2), nrows, ncols), [0 1])`
    dem_matlab = dem_grid[::ds, ::ds].copy()
    dem_matlab[nind_ds] = 0.0  # MATLAB imshow([0 1]) renders -9999 as black
    im0 = axes[0].imshow(dem_matlab, cmap="gray", vmin=0.0, vmax=1.0, extent=extent_km, origin="upper")
    axes[0].set_title("(a) 原代码输出：特征因子分布图（归一化高程 DEM）", fontsize=10.5, pad=8, fontweight="bold")
    axes[0].set_xlabel("UTM 东坐标 X (km)", fontsize=9)
    axes[0].set_ylabel("UTM 北坐标 Y (km)", fontsize=9)
    axes[0].tick_params(labelsize=8)
    cb0 = fig.colorbar(im0, ax=axes[0], fraction=0.038, pad=0.025, shrink=0.82)
    cb0.set_label("归一化高程值 [0, 1]", fontsize=8.5)
    cb0.ax.tick_params(labelsize=8)
    add_north_arrow(axes[0], color="white")
    add_scale_bar(axes[0], 20, color="white")

    # Panel (b): Study area light terrain base + 2020-2022 flood points
    cmap_terr = plt.cm.Greys.copy()
    cmap_terr.set_bad(color="#F7F8FA")
    axes[1].imshow(dem_ds, cmap="YlGn", vmin=0.0, vmax=0.75, alpha=0.45, extent=extent_km, origin="upper")
    axes[1].set_facecolor("#F7F8FA")
    yr_styles = {
        "2022": ("#D62728", 12, 0.72, "2022年（473个）"),
        "2021": ("#FF7F0E", 16, 0.85, "2021年（93个）"),
        "2020": ("#1F77B4", 18, 0.88, "2020年（128个）"),
    }
    for yr in ["2022", "2021", "2020"]:
        col, sz, alp, lbl = yr_styles[yr]
        xs, ys = points_by_year[yr]
        axes[1].scatter(xs, ys, s=sz, c=col, alpha=alp, edgecolors="white", linewidths=0.35, label=lbl, zorder=4)
    # Highlight central urban core zoom box used in Fig 6
    rect = mpatches.Rectangle((720.0, 2544.0), 36.0, 36.0, fill=False, edgecolor="#111111", linestyle="--", lw=1.1, zorder=5)
    axes[1].add_patch(rect)
    axes[1].text(757.5, 2544.0, "中心城区\n放大范围", fontsize=7.5, color="#111111", va="bottom", ha="left")
    axes[1].set_title("(b) 广州市 2020—2022 年历史内涝积水点空间分布", fontsize=10.5, pad=8, fontweight="bold")
    axes[1].set_xlabel("UTM 东坐标 X (km)", fontsize=9)
    axes[1].set_ylabel("UTM 北坐标 Y (km)", fontsize=9)
    axes[1].tick_params(labelsize=8)
    axes[1].legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#CCCCCC", fontsize=8, markerscale=1.3)
    add_north_arrow(axes[1], color="#111111")
    add_scale_bar(axes[1], 20, color="#111111")

    fig.savefig(FIG_DIR / "图1_研究区高程特征图与历史内涝点分布.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # =========================================================================
    # Figure 2: District Flood Point Statistics + Environmental Factor Profile
    # =========================================================================
    print("Generating fig02_points_stats_and_factors.png ...")
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8), constrained_layout=True)

    # Left: Stacked horizontal bar chart of valid points by district & year
    piv = pd.crosstab(df_pts["district"], df_pts["year"])
    piv["total"] = piv.sum(axis=1)
    piv = piv.sort_values("total", ascending=True)
    y_pos = np.arange(len(piv))
    b20 = piv["2020"].to_numpy()
    b21 = piv["2021"].to_numpy()
    b22 = piv["2022"].to_numpy()
    axes[0].barh(y_pos, b20, color="#2B6CB0", label="2020年", height=0.68)
    axes[0].barh(y_pos, b21, left=b20, color="#ED8936", label="2021年", height=0.68)
    axes[0].barh(y_pos, b22, left=b20 + b21, color="#C53030", label="2022年", height=0.68)
    for idx, tot in enumerate(piv["total"]):
        axes[0].text(tot + 1.8, idx, f"{tot}", va="center", ha="left", fontsize=8.5, color="#111111", fontweight="bold")
    axes[0].set_yticks(y_pos)
    axes[0].set_yticklabels(piv.index, fontsize=8.8)
    axes[0].set_xlim(0, 118)
    axes[0].set_xlabel("有效定位内涝积水点数量（个）", fontsize=9)
    axes[0].set_title("(a) 广州市各行政区历史内涝点分布（共 694 个）", fontsize=10, fontweight="bold", pad=8)
    axes[0].grid(axis="x", linestyle="--", alpha=0.35)
    axes[0].spines["top"].set_visible(False)
    axes[0].spines["right"].set_visible(False)
    axes[0].legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#DDDDDD", fontsize=8.5)

    # Right: Key environmental factors comparing High-Risk (PBL >= 0.6) vs Low-Risk (PBL < 0.2) pixels
    pf = pd.DataFrame(res["pixel_factor_profile"]).set_index("feature")
    key_feats = [
        ("landuse2", "土地利用编码\n(landuse2)"),
        ("ndvi", "植被指数\n(ndvi)"),
        ("rainfall", "降雨量\n(rainfall)"),
        ("dis2road", "距道路距离\n(dis2road)"),
        ("dem", "高程\n(dem)"),
        ("slope", "坡度\n(slope)"),
        ("twi", "地形湿度\n(twi)"),
    ]
    labels_f = [lbl for _, lbl in key_feats]
    hi_vals = [pf.loc[k, "high_risk_mean"] for k, _ in key_feats]
    lo_vals = [pf.loc[k, "low_risk_mean"] for k, _ in key_feats]
    x_f = np.arange(len(key_feats))
    w = 0.35
    off = 0.20
    rects1 = axes[1].bar(x_f - off, hi_vals, width=w, color="#C53030", alpha=0.88, label="高/极高易发区 (P≥0.6)")
    rects2 = axes[1].bar(x_f + off, lo_vals, width=w, color="#2B6CB0", alpha=0.82, label="极低易发区 (P<0.2)")
    for r in rects1:
        h = r.get_height()
        axes[1].text(r.get_x() + r.get_width() / 2, h + 0.018, f"{h:.2f}", ha="center", va="bottom", fontsize=7.3, color="#9B2C2C")
    for r in rects2:
        h = r.get_height()
        axes[1].text(r.get_x() + r.get_width() / 2, h + 0.018, f"{h:.2f}", ha="center", va="bottom", fontsize=7.3, color="#2A4365")
    axes[1].set_xticks(x_f)
    axes[1].set_xticklabels(labels_f, fontsize=8)
    axes[1].set_ylim(0, 1.15)
    axes[1].set_ylabel("因子归一化均值 [0, 1]", fontsize=9)
    axes[1].set_title("(b) 高易发区与极低易发区核心环境因子均值对比", fontsize=10, fontweight="bold", pad=8)
    axes[1].grid(axis="y", linestyle="--", alpha=0.35)
    axes[1].spines["top"].set_visible(False)
    axes[1].spines["right"].set_visible(False)
    axes[1].legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#DDDDDD", fontsize=8.5)

    fig.savefig(FIG_DIR / "图2_各行政区内涝点统计与核心环境因子对比.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # =========================================================================
    # Figure 3: ROC Curves Comparison (Original MATLAB style: PB green vs PBC red)
    # =========================================================================
    print("Generating fig03_roc_curves_comparison.png ...")
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.7), constrained_layout=True)

    panels = [
        (axes[0], res["naive_ann"]["test_eval"], "(a) 传统神经网络（Naive ANN）ROC 曲线"),
        (axes[1], res["pbl_ann"]["test_eval"], "(b) 正样本-背景样本校准模型（PBL-ANN）ROC 曲线"),
    ]
    for ax, ev, title in panels:
        ax.plot([0, 1], [0, 1], linestyle="--", color="#999999", lw=1.0, label="随机参考线 (AUC = 0.5000)")
        ax.plot(
            ev["roc_pb"]["fpr"],
            ev["roc_pb"]["tpr"],
            color="#1B9E3E",
            lw=2.0,
            label=f"PB:  AUCROC = {ev['auc_roc_pb']:.4f}",
        )
        ax.plot(
            ev["roc_pbc"]["fpr"],
            ev["roc_pbc"]["tpr"],
            color="#D62728",
            lw=2.2,
            label=f"PBC: AUCROC = {ev['auc_roc_pbc']:.4f}",
        )
        ax.set_xlim(0.0, 1.0)
        ax.set_ylim(0.0, 1.02)
        ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
        ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
        ax.set_xlabel("假阳性率 False Positive Rate (FPR)", fontsize=9.5)
        ax.set_ylabel("真阳性率 True Positive Rate (TPR)", fontsize=9.5)
        ax.set_title(title, fontsize=10.5, fontweight="bold", pad=8)
        ax.grid(True, linestyle=":", alpha=0.45)
        ax.set_aspect("equal", adjustable="box")
        ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#CCCCCC", fontsize=8.8)

    fig.savefig(FIG_DIR / "图4_NaiveANN与PBLANN模型ROC曲线对比.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # =========================================================================
    # Figure 4: Threshold Metrics Comparison + 10-Seed Robustness Check
    # =========================================================================
    print("Generating fig04_metrics_and_stability.png ...")
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.7), constrained_layout=True)

    ev_n = res["naive_ann"]["test_eval"]
    ev_p = res["pbl_ann"]["test_eval"]

    cats = [
        "F-score\n(阈值 0.5)",
        "Recall\n(阈值 0.5)",
        "Precision\n(阈值 0.5)",
        "F-score\n(最优阈值)",
        "PB-AUC",
        "PBC-AUC",
    ]
    v_naive = [
        ev_n["default_threshold"]["F"],
        ev_n["default_threshold"]["recall"],
        ev_n["default_threshold"]["precision"],
        ev_n["best_threshold"]["F"],
        ev_n["auc_roc_pb"],
        ev_n["auc_roc_pbc"],
    ]
    v_pbl = [
        ev_p["default_threshold"]["F"],
        ev_p["default_threshold"]["recall"],
        ev_p["default_threshold"]["precision"],
        ev_p["best_threshold"]["F"],
        ev_p["auc_roc_pb"],
        ev_p["auc_roc_pbc"],
    ]
    x_m = np.arange(len(cats))
    wm = 0.35
    off_m = 0.205
    b1 = axes[0].bar(x_m - off_m, v_naive, width=wm, color="#4A90D9", label="Naive ANN")
    b2 = axes[0].bar(x_m + off_m, v_pbl, width=wm, color="#D9534F", label="PBL-ANN（校准后）")
    for bar in b1:
        h = bar.get_height()
        axes[0].text(bar.get_x() + bar.get_width() / 2, h + 0.015, f"{h:.3f}", ha="center", va="bottom", fontsize=7.2, color="#1D4E89")
    for bar in b2:
        h = bar.get_height()
        axes[0].text(bar.get_x() + bar.get_width() / 2, h + 0.015, f"{h:.3f}", ha="center", va="bottom", fontsize=7.2, color="#9B2C2C", fontweight="bold")
    axes[0].axhline(1.0, color="#888888", linestyle=":", lw=0.9)
    axes[0].set_xticks(x_m)
    axes[0].set_xticklabels(cats, fontsize=8.3)
    axes[0].set_ylim(0, 1.18)
    axes[0].set_ylabel("指标数值", fontsize=9.5)
    axes[0].set_title("(a) 测试集精度指标对比（Seed = 0）", fontsize=10.2, fontweight="bold", pad=8)
    axes[0].grid(axis="y", linestyle="--", alpha=0.35)
    axes[0].spines["top"].set_visible(False)
    axes[0].spines["right"].set_visible(False)
    axes[0].legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#CCCCCC", fontsize=8.3)

    # Right: 10-seed stability comparison for default threshold F-score & PBC-AUC
    df_sd = pd.DataFrame(res["multiseed_records"])
    seeds = df_sd["seed"].to_numpy()
    axes[1].plot(seeds, df_sd["naive_f_def"], "o-", color="#4A90D9", lw=1.7, ms=5.5, label=f"Naive ANN 默认阈值 F（均值 {df_sd['naive_f_def'].mean():.3f}）")
    axes[1].plot(seeds, df_sd["pbl_f_def"], "s-", color="#D9534F", lw=1.9, ms=5.5, label=f"PBL-ANN 默认阈值 F（均值 {df_sd['pbl_f_def'].mean():.3f}）")
    axes[1].plot(seeds, df_sd["pbl_auc_pbc"], "^--", color="#2F855A", lw=1.5, ms=5.2, label=f"PBL-ANN PBC-AUC（均值 {df_sd['pbl_auc_pbc'].mean():.3f}）")
    axes[1].fill_between(seeds, df_sd["naive_f_def"], df_sd["pbl_f_def"], color="#FEB2B2", alpha=0.25)
    axes[1].set_xticks(seeds)
    axes[1].set_xlabel("随机种子编号（Seed 0—9）", fontsize=9.5)
    axes[1].set_ylabel("指标数值", fontsize=9.5)
    axes[1].set_ylim(0.05, 1.05)
    axes[1].set_title("(b) 10 组独立随机种子稳定性验证", fontsize=10.2, fontweight="bold", pad=8)
    axes[1].grid(True, linestyle="--", alpha=0.35)
    axes[1].spines["top"].set_visible(False)
    axes[1].spines["right"].set_visible(False)
    axes[1].legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#CCCCCC", fontsize=8.0)

    fig.savefig(FIG_DIR / "图5_测试集精度指标对比与多种子稳定性检验.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # =========================================================================
    # Figure 5: Faithful MATLAB Grayscale Probability Maps (imshow(pre_all))
    # =========================================================================
    print("Generating fig05_probability_maps_grayscale.png ...")
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 5.8), constrained_layout=True)

    g_naive = pred_naive[::ds, ::ds].copy()
    g_naive[nind_ds] = 0.0
    g_pbl = pred_pbl[::ds, ::ds].copy()
    g_pbl[nind_ds] = 0.0

    im_n = axes[0].imshow(g_naive, cmap="gray", vmin=0.0, vmax=1.0, extent=extent_km, origin="upper")
    axes[0].set_title("(a) Naive ANN 预测概率图（原代码灰度风格）", fontsize=10.5, fontweight="bold", pad=8)
    axes[0].set_xlabel("UTM 东坐标 X (km)", fontsize=9)
    axes[0].set_ylabel("UTM 北坐标 Y (km)", fontsize=9)
    axes[0].tick_params(labelsize=8)
    add_north_arrow(axes[0], color="white")
    add_scale_bar(axes[0], 20, color="white")

    im_p = axes[1].imshow(g_pbl, cmap="gray", vmin=0.0, vmax=1.0, extent=extent_km, origin="upper")
    axes[1].set_title("(b) PBL-ANN 校准后预测概率图（原代码灰度风格）", fontsize=10.5, fontweight="bold", pad=8)
    axes[1].set_xlabel("UTM 东坐标 X (km)", fontsize=9)
    axes[1].set_ylabel("UTM 北坐标 Y (km)", fontsize=9)
    axes[1].tick_params(labelsize=8)
    add_north_arrow(axes[1], color="white")
    add_scale_bar(axes[1], 20, color="white")

    cbar = fig.colorbar(im_p, ax=axes, orientation="vertical", fraction=0.024, pad=0.02, shrink=0.84)
    cbar.set_label("预测内涝发生概率（越亮表示概率越高）", fontsize=9)
    cbar.ax.tick_params(labelsize=8.5)

    fig.savefig(FIG_DIR / "图6_原代码灰度风格全区预测内涝概率图.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # =========================================================================
    # Figure 6: Color-graded 5-Class Susceptibility Maps + Central Guangzhou Zoom
    # =========================================================================
    print("Generating fig06_susceptibility_maps_color.png ...")
    fig, axes = plt.subplots(2, 2, figsize=(10.8, 10.6), gridspec_kw={"height_ratios": [1.35, 1.0]}, constrained_layout=True)

    # Clean 5-class RdYlBu_r discrete colormap for susceptibility grades
    grade_colors = ["#2C7BB6", "#ABD9E9", "#FFFFBF", "#FDAE61", "#D7191C"]
    bounds = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
    cmap5 = mcolors.ListedColormap(grade_colors)
    cmap5.set_bad(color="#F4F5F7")
    norm5 = mcolors.BoundaryNorm(bounds, cmap5.N)

    # Top row: Full Guangzhou City
    im_c1 = axes[0, 0].imshow(naive_ds, cmap=cmap5, norm=norm5, extent=extent_km, origin="upper")
    axes[0, 0].add_patch(mpatches.Rectangle((720.0, 2544.0), 36.0, 36.0, fill=False, edgecolor="#111111", lw=1.2, ls="--"))
    axes[0, 0].set_title("(a) Naive ANN 广州市全区易发性分级图", fontsize=10.5, fontweight="bold", pad=7)
    axes[0, 0].set_xlabel("UTM 东坐标 X (km)", fontsize=8.8)
    axes[0, 0].set_ylabel("UTM 北坐标 Y (km)", fontsize=8.8)
    axes[0, 0].tick_params(labelsize=8)
    add_north_arrow(axes[0, 0])
    add_scale_bar(axes[0, 0], 20)

    im_c2 = axes[0, 1].imshow(pbl_ds, cmap=cmap5, norm=norm5, extent=extent_km, origin="upper")
    axes[0, 1].add_patch(mpatches.Rectangle((720.0, 2544.0), 36.0, 36.0, fill=False, edgecolor="#111111", lw=1.2, ls="--"))
    axes[0, 1].set_title("(b) PBL-ANN 广州市全区易发性分级图（校准后）", fontsize=10.5, fontweight="bold", pad=7)
    axes[0, 1].set_xlabel("UTM 东坐标 X (km)", fontsize=8.8)
    axes[0, 1].set_ylabel("UTM 北坐标 Y (km)", fontsize=8.8)
    axes[0, 1].tick_params(labelsize=8)
    add_north_arrow(axes[0, 1])
    add_scale_bar(axes[0, 1], 20)

    # Bottom row: Native 30m zoom of Central Guangzhou (720-756 km, 2544-2580 km)
    zx0, zx1 = 720_000.0, 756_000.0
    zy0, zy1 = 2_544_000.0, 2_580_000.0
    c0 = int(round((zx0 - xll) / cellsize))
    c1 = int(round((zx1 - xll) / cellsize))
    r0 = int(round((ymax - zy1) / cellsize))
    r1 = int(round((ymax - zy0) / cellsize))
    zoom_extent = [zx0 / 1000.0, zx1 / 1000.0, zy0 / 1000.0, zy1 / 1000.0]

    zn = np.ma.masked_where(nind[r0:r1, c0:c1], pred_naive[r0:r1, c0:c1])
    zp = np.ma.masked_where(nind[r0:r1, c0:c1], pred_pbl[r0:r1, c0:c1])

    # Filter historical flood points inside zoom box
    zmask = (df_pts["x_km"] >= 720.0) & (df_pts["x_km"] <= 756.0) & (df_pts["y_km"] >= 2544.0) & (df_pts["y_km"] <= 2580.0)
    zpts = df_pts[zmask]

    axes[1, 0].imshow(zn, cmap=cmap5, norm=norm5, extent=zoom_extent, origin="upper")
    axes[1, 0].scatter(zpts["x_km"], zpts["y_km"], s=8, c="#111111", alpha=0.65, edgecolors="white", linewidths=0.3, label=f"历史内涝点（{len(zpts)}个）")
    axes[1, 0].set_title("(c) Naive ANN 中心城区局部放大（30 m 原分辨率）", fontsize=10.2, fontweight="bold", pad=7)
    axes[1, 0].set_xlabel("UTM 东坐标 X (km)", fontsize=8.8)
    axes[1, 0].set_ylabel("UTM 北坐标 Y (km)", fontsize=8.8)
    axes[1, 0].tick_params(labelsize=8)
    axes[1, 0].legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#CCCCCC", fontsize=8)
    add_scale_bar(axes[1, 0], 5)

    axes[1, 1].imshow(zp, cmap=cmap5, norm=norm5, extent=zoom_extent, origin="upper")
    axes[1, 1].scatter(zpts["x_km"], zpts["y_km"], s=8, c="#111111", alpha=0.65, edgecolors="white", linewidths=0.3, label=f"历史内涝点（{len(zpts)}个）")
    axes[1, 1].set_title("(d) PBL-ANN 中心城区局部放大（30 m 原分辨率）", fontsize=10.2, fontweight="bold", pad=7)
    axes[1, 1].set_xlabel("UTM 东坐标 X (km)", fontsize=8.8)
    axes[1, 1].set_ylabel("UTM 北坐标 Y (km)", fontsize=8.8)
    axes[1, 1].tick_params(labelsize=8)
    axes[1, 1].legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#CCCCCC", fontsize=8)
    add_scale_bar(axes[1, 1], 5)

    # Shared horizontal colorbar at bottom
    cbar5 = fig.colorbar(
        im_c2,
        ax=axes,
        orientation="horizontal",
        fraction=0.028,
        pad=0.025,
        ticks=[0.1, 0.3, 0.5, 0.7, 0.9],
    )
    cbar5.ax.set_xticklabels(
        ["极低易发\n[0.0, 0.2)", "低易发\n[0.2, 0.4)", "中易发\n[0.4, 0.6)", "高易发\n[0.6, 0.8)", "极高易发\n[0.8, 1.0]"],
        fontsize=8.8,
    )
    cbar5.set_label("城市内涝易发性等级与预测概率区间", fontsize=9.5, labelpad=4)

    fig.savefig(FIG_DIR / "图7_广州市全区及中心城区内涝易发性彩色分级图.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # =========================================================================
    # Figure 7: Calibration Difference Map (PBL - Naive) + Histogram + Grade Areas
    # =========================================================================
    print("Generating fig07_calibration_diff_and_areas.png ...")
    fig = plt.figure(figsize=(11.5, 6.2), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, width_ratios=[1.12, 1.0], height_ratios=[1.0, 1.0])

    ax_map = fig.add_subplot(gs[:, 0])
    diff_ds = np.ma.masked_where(nind_ds, pred_pbl[::ds, ::ds] - pred_naive[::ds, ::ds])
    cmap_div = plt.cm.RdBu_r.copy()
    cmap_div.set_bad(color="#E6E9EE")
    im_d = ax_map.imshow(diff_ds, cmap=cmap_div, vmin=-0.35, vmax=0.35, extent=extent_km, origin="upper")
    ax_map.set_title("(a) 概率差值空间分布图（PBL-ANN - Naive ANN）", fontsize=10.5, fontweight="bold", pad=8)
    ax_map.set_xlabel("UTM 东坐标 X (km)", fontsize=9)
    ax_map.set_ylabel("UTM 北坐标 Y (km)", fontsize=9)
    ax_map.tick_params(labelsize=8)
    cb_d = fig.colorbar(im_d, ax=ax_map, fraction=0.042, pad=0.025, shrink=0.82)
    cb_d.set_label("概率变化量 ΔP（红：校准后升高；蓝：降低）", fontsize=8.5)
    cb_d.ax.tick_params(labelsize=8)
    add_north_arrow(ax_map)
    add_scale_bar(ax_map, 20)

    # Top-right: Probability distribution histogram (log Y-axis with clean decimal % labels)
    ax_h = fig.add_subplot(gs[0, 1])
    vn_all = pred_naive[~nind]
    vp_all = pred_pbl[~nind]
    bins = np.linspace(0.0, 1.0, 41)
    ax_h.hist(vn_all, bins=bins, density=False, weights=np.ones_like(vn_all) * 100.0 / len(vn_all), alpha=0.55, color="#4A90D9", edgecolor="#2B6CB0", lw=0.4, label="Naive ANN")
    ax_h.hist(vp_all, bins=bins, density=False, weights=np.ones_like(vp_all) * 100.0 / len(vp_all), alpha=0.50, color="#D9534F", edgecolor="#9B2C2C", lw=0.4, label="PBL-ANN")
    ax_h.axvline(0.5, color="#333333", linestyle="--", lw=1.0, label="默认阈值 0.5")
    ax_h.set_yscale("log")
    ax_h.set_yticks([1e-3, 1e-2, 1e-1, 1.0, 10.0, 100.0])
    ax_h.set_yticklabels(["0.001%", "0.01%", "0.1%", "1%", "10%", "100%"], fontsize=8)
    ax_h.yaxis.set_minor_formatter(mticker.NullFormatter())
    ax_h.set_xlim(0, 1)
    ax_h.set_xlabel("像元预测内涝概率", fontsize=9)
    ax_h.set_ylabel("有效像元占比（对数坐标）", fontsize=8.8)
    ax_h.set_title("(b) 全区有效像元概率分布直方图对比", fontsize=10, fontweight="bold", pad=7)
    ax_h.grid(True, linestyle="--", alpha=0.35)
    ax_h.spines["top"].set_visible(False)
    ax_h.spines["right"].set_visible(False)
    ax_h.legend(loc="upper center", frameon=True, facecolor="white", edgecolor="#CCCCCC", fontsize=8.2)

    # Bottom-right: Susceptibility grade area comparison (km^2 & %)
    ax_g = fig.add_subplot(gs[1, 1])
    gn = res["naive_ann"]["grades"]
    gp = res["pbl_ann"]["grades"]
    g_lbls = ["极低\n[0,0.2)", "低\n[0.2,0.4)", "中\n[0.4,0.6)", "高\n[0.6,0.8)", "极高\n[0.8,1.0]"]
    n_pct = [g["ratio_pct"] for g in gn]
    p_pct = [g["ratio_pct"] for g in gp]
    xg = np.arange(5)
    wg = 0.34
    off_g = 0.21
    r1 = ax_g.bar(xg - off_g, n_pct, width=wg, color="#4A90D9", label="Naive ANN")
    r2 = ax_g.bar(xg + off_g, p_pct, width=wg, color="#D9534F", label="PBL-ANN")
    for b in r1:
        h = b.get_height()
        ax_g.text(b.get_x() + b.get_width() / 2, h + 1.4, f"{h:.2f}%", ha="center", va="bottom", fontsize=6.9, color="#1D4E89")
    for b in r2:
        h = b.get_height()
        ax_g.text(b.get_x() + b.get_width() / 2, h + 1.4, f"{h:.2f}%", ha="center", va="bottom", fontsize=6.9, color="#9B2C2C", fontweight="bold")
    ax_g.set_xticks(xg)
    ax_g.set_xticklabels(g_lbls, fontsize=8.3)
    ax_g.set_ylim(0, 98)
    ax_g.set_ylabel("占研究区总面积比例（%）", fontsize=8.8)
    ax_g.set_title("(c) 5 级内涝易发区面积占比对比", fontsize=10, fontweight="bold", pad=7)
    ax_g.grid(axis="y", linestyle="--", alpha=0.35)
    ax_g.spines["top"].set_visible(False)
    ax_g.spines["right"].set_visible(False)
    ax_g.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#CCCCCC", fontsize=8.2)

    fig.savefig(FIG_DIR / "图8_PBL校准前后空间差值与分级面积对比.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # =========================================================================
    # Figure 8: Training Convergence & Cross-check vs Teacher MATLAB Reference
    # =========================================================================
    print("Generating fig08_training_and_ref_crosscheck.png ...")
    ref_naive = read_asc_grid(ORIG_DIR / "ANN_naive.asc", nrows, ncols)
    ref_pbl = read_asc_grid(ORIG_DIR / "ANN_pbl.asc", nrows, ncols)
    valid = ~nind
    # Subsample 80,000 valid pixels evenly for crisp hexbin scatter density plot
    vn_sub = pred_naive[valid][::100]
    rn_sub = ref_naive[valid][::100]
    vp_sub = pred_pbl[valid][::100]
    rp_sub = ref_pbl[valid][::100]

    fig, axes = plt.subplots(1, 3, figsize=(12.2, 3.9), constrained_layout=True)

    # Panel (a): Training / Validation Cross-Entropy Curve
    tr_loss = res["training_curves"]["train_losses"]
    va_loss = res["training_curves"]["val_losses"]
    best_ep = res["training_history"]["best_epoch"]
    epochs = np.arange(len(tr_loss))
    axes[0].plot(epochs, tr_loss, color="#2B6CB0", lw=1.9, label="训练集损失 (75%)")
    axes[0].plot(epochs, va_loss, color="#D9534F", lw=1.9, label="验证集损失 (25%)")
    axes[0].axvline(best_ep, color="#2F855A", linestyle="--", lw=1.2, label=f"最佳早停轮次 (Epoch {best_ep})")
    axes[0].scatter([best_ep], [va_loss[best_ep]], color="#2F855A", s=35, zorder=5)
    axes[0].set_xlabel("训练迭代轮次 (Epoch)", fontsize=9)
    axes[0].set_ylabel("二元交叉熵损失 (Cross-Entropy)", fontsize=9)
    axes[0].set_title("(a) PatternNet(15) 训练与早停收敛曲线", fontsize=9.8, fontweight="bold", pad=7)
    axes[0].grid(True, linestyle="--", alpha=0.35)
    axes[0].spines["top"].set_visible(False)
    axes[0].spines["right"].set_visible(False)
    axes[0].legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#CCCCCC", fontsize=7.8)

    cc = res["teacher_reference_crosscheck"]
    # Panel (b): Naive ANN vs Teacher MATLAB ref
    hb1 = axes[1].hexbin(rn_sub, vn_sub, gridsize=45, cmap="Blues", bins="log", mincnt=1, extent=[0, 1, 0, 1])
    axes[1].plot([0, 1], [0, 1], "r--", lw=1.1, label="1:1 一致线")
    axes[1].set_xlim(0, 1)
    axes[1].set_ylim(0, 1)
    axes[1].set_aspect("equal", adjustable="box")
    axes[1].set_xlabel("老师参考栅格 ANN_naive.asc", fontsize=9)
    axes[1].set_ylabel("本次实验预测 Naive ANN", fontsize=9)
    axes[1].set_title("(b) Naive ANN 与参考栅格像元核验", fontsize=9.8, fontweight="bold", pad=7)
    axes[1].text(
        0.05,
        0.84,
        f"Pearson r = {cc['naive_pearson_r']:.4f}\nSpearman ρ = {cc['naive_spearman_rho']:.4f}\nMAE = {cc['naive_mae']:.4f}",
        fontsize=8,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#BBBBBB", alpha=0.92),
    )
    axes[1].grid(True, linestyle=":", alpha=0.4)

    # Panel (c): PBL-ANN vs Teacher MATLAB ref
    hb2 = axes[2].hexbin(rp_sub, vp_sub, gridsize=45, cmap="OrRd", bins="log", mincnt=1, extent=[0, 1, 0, 1])
    axes[2].plot([0, 1], [0, 1], "k--", lw=1.1, label="1:1 一致线")
    axes[2].set_xlim(0, 1)
    axes[2].set_ylim(0, 1)
    axes[2].set_aspect("equal", adjustable="box")
    axes[2].set_xlabel("老师参考栅格 ANN_pbl.asc", fontsize=9)
    axes[2].set_ylabel("本次实验预测 PBL-ANN", fontsize=9)
    axes[2].set_title("(c) PBL-ANN 与参考栅格像元核验", fontsize=9.8, fontweight="bold", pad=7)
    axes[2].text(
        0.05,
        0.84,
        f"Pearson r = {cc['pbl_pearson_r']:.4f}\nSpearman ρ = {cc['pbl_spearman_rho']:.4f}\nMAE = {cc['pbl_mae']:.4f}",
        fontsize=8,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#BBBBBB", alpha=0.92),
    )
    axes[2].grid(True, linestyle=":", alpha=0.4)

    fig.savefig(FIG_DIR / "图3_模型训练收敛曲线与MATLAB参考栅格核验.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    print("All 8 figures generated successfully in:", FIG_DIR)


if __name__ == "__main__":
    main()
