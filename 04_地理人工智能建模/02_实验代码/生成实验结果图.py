"""
根据官方 MATLAB R2025b 实际运行结果（03_实验结果数据/MATLAB_R2025b_实验结果汇总.json），
生成 1 张简洁的测试集主要精度指标对比柱状图（图3_测试集主要精度指标对比图.png）。
其余 5 张实验图均直接保留 MATLAB R2025b 运行老师原代码导出的原生 PNG 文件。
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = ["Hiragino Sans GB", "Heiti SC", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 300
plt.rcParams["savefig.dpi"] = 300
plt.rcParams["axes.linewidth"] = 0.8

BASE_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = BASE_DIR / "03_实验结果数据"
FIG_DIR = BASE_DIR / "04_实验结果图"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    with open(OUT_DIR / "MATLAB_R2025b_实验结果汇总.json", "r", encoding="utf-8") as f:
        res = json.load(f)

    n = res["naive_ann"]
    p = res["pbl_ann"]

    cats = [
        "F-score\n(默认阈值 0.5)",
        "召回率 Recall\n(默认阈值 0.5)",
        "F-score\n(最优阈值)",
        "PB-AUC",
        "PBC-AUC",
    ]
    v_n = [n["F_default"], n["r_default"], n["F_best"], n["auc_roc_pb"], n["auc_roc_pbc"]]
    v_p = [p["F_default"], p["r_default"], p["F_best"], p["auc_roc_pb"], p["auc_roc_pbc"]]

    fig, ax = plt.subplots(figsize=(8.6, 4.3), constrained_layout=True)
    x = np.arange(len(cats))
    w = 0.34
    off = 0.19
    b1 = ax.bar(x - off, v_n, width=w, color="#4A90D9", label="Naive ANN（未校准）")
    b2 = ax.bar(x + off, v_p, width=w, color="#D9534F", label="PBL-ANN（校准后）")
    for b in b1:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 0.015, f"{h:.4f}", ha="center", va="bottom", fontsize=8.3, color="#1D4E89")
    for b in b2:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 0.015, f"{h:.4f}", ha="center", va="bottom", fontsize=8.3, color="#9B2C2C", fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(cats, fontsize=9)
    ax.set_ylim(0.0, 1.12)
    ax.set_ylabel("指标数值", fontsize=9.5)
    ax.set_title("Naive ANN 与 PBL-ANN 测试集主要精度指标对比（MATLAB R2025b）", fontsize=10.5, fontweight="bold", pad=8)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#CCCCCC", fontsize=8.8)

    out_path = FIG_DIR / "图3_测试集主要精度指标对比图.png"
    fig.savefig(out_path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("已生成：", out_path)


if __name__ == "__main__":
    main()
