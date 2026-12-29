"""
根据老师原始代码输出要求，生成精简、规范的实验结果图（300 DPI）：
  1. 图1_特征因子分布图.png       — 原代码输出：Feature map（归一化高程 DEM 灰度图）
  2. 图2_模型ROC曲线图.png        — 原代码输出：Naive ANN 与 PBL-ANN 的 ROC 曲线（PB 绿线 vs PBC 红线）
  3. 图3_模型测试集精度对比图.png — 辅助数据图：两模型测试集关键精度指标柱状对比图
  4. 图4_全区预测概率分布图.png   — 原代码输出：Naive ANN 与 PBL-ANN 全区预测概率图（class probability）
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import scipy.io

plt.rcParams["font.sans-serif"] = ["Hiragino Sans GB", "Heiti SC", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["mathtext.fontset"] = "dejavusans"
plt.rcParams["figure.dpi"] = 300
plt.rcParams["savefig.dpi"] = 300
plt.rcParams["axes.linewidth"] = 0.8

BASE_DIR = Path(__file__).resolve().parent.parent
ORIG_DIR = BASE_DIR / "01_原始资料" / "flood"
OUT_DIR = BASE_DIR / "03_实验结果数据"
FIG_DIR = BASE_DIR / "04_实验结果图"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    # 清理旧的多余图片，仅保留本次精简报告对应的 4 张结果图
    for old_png in FIG_DIR.glob("*.png"):
        old_png.unlink()

    with open(OUT_DIR / "实验完整结果汇总.json", "r", encoding="utf-8") as f:
        res = json.load(f)

    head = scipy.io.loadmat(ORIG_DIR / "head.mat")
    nind = head["nind"].astype(bool)

    dem_grid = np.load(OUT_DIR / "feature_dem.npy")
    pred_naive = np.load(OUT_DIR / "pred_naive.npy")
    pred_pbl = np.load(OUT_DIR / "pred_pbl.npy")

    ds = 2
    nind_ds = nind[::ds, ::ds]

    # -------------------------------------------------------------------------
    # 图 1：原代码输出 Feature map（allpixel 第 2 列：归一化高程 DEM）
    # -------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(5.4, 5.6), constrained_layout=True)
    dem_show = dem_grid[::ds, ::ds].copy()
    dem_show[nind_ds] = 0.0
    im1 = ax.imshow(dem_show, cmap="gray", vmin=0.0, vmax=1.0, origin="upper")
    ax.set_title("Feature map（归一化高程 DEM）", fontsize=11, fontweight="bold", pad=8)
    ax.set_xticks([])
    ax.set_yticks([])
    cb1 = fig.colorbar(im1, ax=ax, fraction=0.042, pad=0.03, shrink=0.82)
    cb1.set_label("归一化值 [0, 1]", fontsize=9)
    cb1.ax.tick_params(labelsize=8.5)
    fig.savefig(FIG_DIR / "图1_特征因子分布图.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # 图 2：原代码输出 ROC 曲线图（左 Naive ANN，右 PBL-ANN）
    # -------------------------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.5), constrained_layout=True)
    panels = [
        (axes[0], res["naive_ann"]["test_eval"], "(a) Naive ANN 模型 ROC 曲线"),
        (axes[1], res["pbl_ann"]["test_eval"], "(b) PBL-ANN 模型 ROC 曲线"),
    ]
    for ax, ev, title in panels:
        ax.plot([0, 1], [0, 1], linestyle="--", color="#AAAAAA", lw=0.9)
        ax.plot(
            ev["roc_pb"]["fpr"],
            ev["roc_pb"]["tpr"],
            color="#1B9E3E",
            lw=2.0,
            label=f"PB: AUCROC = {ev['auc_roc_pb']:.4f}",
        )
        ax.plot(
            ev["roc_pbc"]["fpr"],
            ev["roc_pbc"]["tpr"],
            color="#D62728",
            lw=2.1,
            label=f"PBC: AUCROC = {ev['auc_roc_pbc']:.4f}",
        )
        ax.set_xlim(0.0, 1.0)
        ax.set_ylim(0.0, 1.02)
        ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
        ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
        ax.set_xlabel("False positive rate (FPR)", fontsize=9.5)
        ax.set_ylabel("True positive rate (TPR)", fontsize=9.5)
        ax.set_title(title, fontsize=10.5, fontweight="bold", pad=8)
        ax.set_aspect("equal", adjustable="box")
        ax.grid(True, linestyle=":", alpha=0.4)
        ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#CCCCCC", fontsize=8.8)
    fig.savefig(FIG_DIR / "图2_模型ROC曲线图.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # 图 3：辅助数据对比图（两模型测试集关键精度指标对比）
    # -------------------------------------------------------------------------
    ev_n = res["naive_ann"]["test_eval"]
    ev_p = res["pbl_ann"]["test_eval"]
    cats = [
        "F-score\n(默认阈值 0.5)",
        "召回率 Recall\n(默认阈值 0.5)",
        "F-score\n(最优阈值)",
        "PB-AUC",
        "PBC-AUC",
    ]
    v_n = [
        ev_n["default_threshold"]["F"],
        ev_n["default_threshold"]["recall"],
        ev_n["best_threshold"]["F"],
        ev_n["auc_roc_pb"],
        ev_n["auc_roc_pbc"],
    ]
    v_p = [
        ev_p["default_threshold"]["F"],
        ev_p["default_threshold"]["recall"],
        ev_p["best_threshold"]["F"],
        ev_p["auc_roc_pb"],
        ev_p["auc_roc_pbc"],
    ]
    fig, ax = plt.subplots(figsize=(8.6, 4.3), constrained_layout=True)
    x = np.arange(len(cats))
    w = 0.34
    off = 0.19
    b1 = ax.bar(x - off, v_n, width=w, color="#4A90D9", label="Naive ANN（未校准）")
    b2 = ax.bar(x + off, v_p, width=w, color="#D9534F", label="PBL-ANN（校准后）")
    for b in b1:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 0.015, f"{h:.4f}", ha="center", va="bottom", fontsize=8.2, color="#1D4E89")
    for b in b2:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 0.015, f"{h:.4f}", ha="center", va="bottom", fontsize=8.2, color="#9B2C2C", fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(cats, fontsize=9)
    ax.set_ylim(0.0, 1.12)
    ax.set_ylabel("指标数值", fontsize=9.5)
    ax.set_title("Naive ANN 与 PBL-ANN 测试集主要精度指标对比", fontsize=10.8, fontweight="bold", pad=8)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#CCCCCC", fontsize=8.8)
    fig.savefig(FIG_DIR / "图3_模型测试集精度对比图.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # 图 4：原代码输出 class probability 全区预测概率图（左 Naive，右 PBL）
    # -------------------------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 5.4), constrained_layout=True)
    gn_show = pred_naive[::ds, ::ds].copy()
    gn_show[nind_ds] = 0.0
    gp_show = pred_pbl[::ds, ::ds].copy()
    gp_show[nind_ds] = 0.0

    axes[0].imshow(gn_show, cmap="gray", vmin=0.0, vmax=1.0, origin="upper")
    axes[0].set_title("(a) Naive ANN: class probability", fontsize=10.5, fontweight="bold", pad=8)
    axes[0].set_xticks([])
    axes[0].set_yticks([])

    im4 = axes[1].imshow(gp_show, cmap="gray", vmin=0.0, vmax=1.0, origin="upper")
    axes[1].set_title("(b) PBL-ANN: class probability", fontsize=10.5, fontweight="bold", pad=8)
    axes[1].set_xticks([])
    axes[1].set_yticks([])

    cb4 = fig.colorbar(im4, ax=axes, orientation="vertical", fraction=0.025, pad=0.02, shrink=0.84)
    cb4.set_label("预测内涝概率（越亮概率越高）", fontsize=9)
    cb4.ax.tick_params(labelsize=8.5)
    fig.savefig(FIG_DIR / "图4_全区预测概率分布图.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    print("已生成 4 张精简实验结果图：", sorted(p.name for p in FIG_DIR.glob("*.png")))


if __name__ == "__main__":
    main()
