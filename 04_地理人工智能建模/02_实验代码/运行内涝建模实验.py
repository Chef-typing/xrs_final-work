"""
Main experimental pipeline faithfully reproducing the teacher's MATLAB scripts:
  1. ann_naive.m -> Naive ANN model (positive + background treated as negative)
  2. ann_pbl.m   -> PBL-ANN model (Presence-Background Learning probability calibration)

Also performs:
  - Full-city 30m raster prediction over all 19,152,144 pixels (5136 x 3729)
  - ESRI ASCII (.asc) export via imwriteasc2
  - Post-hoc consistency check against the teacher's reference ANN_naive.asc / ANN_pbl.asc
  - 10-seed stability verification (seeds 0..9)
  - Environmental factor & spatial susceptibility grade statistics for Urban Planning analysis
"""

from __future__ import annotations

import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.io
from scipy.stats import pearsonr, spearmanr

from 模型与评估函数库 import (
    PatternNet15,
    f3_score_pbc,
    imwriteasc2,
    mf2_best_threshold,
    pbl_calibrate_prob,
    perfcurve_roc_cpb,
    perfcurve_roc_pb,
)


BASE_DIR = Path(__file__).resolve().parent.parent
ORIG_DIR = BASE_DIR / "01_原始资料" / "flood"
OUT_DIR = BASE_DIR / "03_实验结果数据"
OUT_DIR.mkdir(parents=True, exist_ok=True)


class TeeLogger:
    def __init__(self, log_path: Path) -> None:
        self.terminal = sys.stdout
        self.log = open(log_path, "w", encoding="utf-8")

    def write(self, message: str) -> None:
        self.terminal.write(message)
        self.log.write(message)

    def flush(self) -> None:
        self.terminal.flush()
        self.log.flush()

    def close(self) -> None:
        self.log.close()


def read_asc_grid(path: Path, nrows: int, ncols: int) -> np.ndarray:
    with open(path, "r", encoding="utf-8") as f:
        for _ in range(6):
            f.readline()
        arr = np.fromstring(f.read(), sep=" ", dtype=np.float64)
    return arr.reshape(nrows, ncols)


def evaluate_predictions(tst_y: np.ndarray, ypre: np.ndarray, tag: str) -> dict:
    p_best = mf2_best_threshold(tst_y, ypre)
    ind0 = (tst_y == 0)
    pri_y1 = float(np.sum(ypre[ind0] >= p_best) / np.sum(ind0))
    n_pos = float(np.sum(tst_y == 1))
    n_bg = float(np.sum(ind0))
    c2 = float(n_pos / (n_pos + pri_y1 * n_bg))

    ybin1 = (ypre >= 0.5).astype(np.int8)
    ybin2 = (ypre >= p_best).astype(np.int8)
    f1, r1, p1 = f3_score_pbc(tst_y, ybin1, c2)
    f2, r2, p2 = f3_score_pbc(tst_y, ybin2, c2)

    fpr_pb, tpr_pb, _, auc_pb = perfcurve_roc_pb(tst_y, ypre)
    fpr_pbc, tpr_pbc, _, auc_pbc = perfcurve_roc_cpb(tst_y, ypre, c2)

    print(f"[{tag}] p_best = {p_best:.4f}, pri_y1 = {pri_y1:.6f}, c2 = {c2:.6f}")
    print(f"[{tag}] default threshold (0.5) F-r-p: {f1:.6f}, {r1:.6f}, {p1:.6f}")
    print(f"[{tag}] best threshold ({p_best:.3f}) F-r-p: {f2:.6f}, {r2:.6f}, {p2:.6f}")
    print(f"[{tag}] PB AUCROC = {auc_pb:.4f}, PBC AUCROC = {auc_pbc:.4f}")

    return {
        "p_best": p_best,
        "pri_y1": pri_y1,
        "c2": c2,
        "default_threshold": {"threshold": 0.5, "F": f1, "recall": r1, "precision": p1},
        "best_threshold": {"threshold": p_best, "F": f2, "recall": r2, "precision": p2},
        "auc_roc_pb": auc_pb,
        "auc_roc_pbc": auc_pbc,
        "roc_pb": {"fpr": fpr_pb.tolist(), "tpr": tpr_pb.tolist()},
        "roc_pbc": {"fpr": fpr_pbc.tolist(), "tpr": tpr_pbc.tolist()},
    }


def summarize_susceptibility_grades(grid: np.ndarray, valid_mask: np.ndarray, cellsize: float) -> list[dict]:
    """Summarize area (km^2) and percentage across 5 standard equal-interval susceptibility grades."""
    vals = grid[valid_mask]
    pixel_area_km2 = (cellsize * cellsize) / 1e6
    total_valid = len(vals)
    grades = [
        ("极低易发区 [0.0, 0.2)", 0.0, 0.2, False),
        ("低易发区 [0.2, 0.4)", 0.2, 0.4, False),
        ("中易发区 [0.4, 0.6)", 0.4, 0.6, False),
        ("高易发区 [0.6, 0.8)", 0.6, 0.8, False),
        ("极高易发区 [0.8, 1.0]", 0.8, 1.0, True),
    ]
    rows = []
    for name, lo, hi, inclusive_hi in grades:
        if inclusive_hi:
            m = (vals >= lo) & (vals <= hi)
        else:
            m = (vals >= lo) & (vals < hi)
        cnt = int(np.sum(m))
        rows.append(
            {
                "grade": name,
                "min_p": lo,
                "max_p": hi,
                "pixels": cnt,
                "area_km2": round(cnt * pixel_area_km2, 2),
                "ratio_pct": round(100.0 * cnt / total_valid, 2),
            }
        )
    return rows


def main() -> None:
    t_start = time.time()
    tee = TeeLogger(OUT_DIR / "实验运行日志.txt")
    sys.stdout = tee
    try:
        print("=" * 72)
        print("GeoAI Flood Susceptibility Modeling — Faithful Python Reproduction")
        print(f"Run timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Original materials: {ORIG_DIR}")
        print(f"Output directory:   {OUT_DIR}")
        print("=" * 72)

        # ------------------------------------------------------------------
        # 1. Load spatial header (head.mat) and train/test CSVs
        # ------------------------------------------------------------------
        head = scipy.io.loadmat(ORIG_DIR / "head.mat")
        nrows = int(head["nrows"].squeeze())
        ncols = int(head["ncols"].squeeze())
        cellsize = float(head["cellsize"].squeeze())
        xllcorner = float(head["xllcorner"].squeeze())
        yllcorner = float(head["yllcorner"].squeeze())
        nodata = float(head["nodata"].squeeze())
        nind = head["nind"].astype(bool)
        valid_mask = ~nind
        valid_flat_f = valid_mask.ravel(order="F")  # MATLAB column-major mask!

        print(
            f"\n[Data] Grid: {nrows} x {ncols} = {nrows * ncols:,} pixels "
            f"(valid={int(valid_mask.sum()):,}, area={valid_mask.sum()*cellsize**2/1e6:.2f} km^2, "
            f"cellsize={cellsize:.0f}m)"
        )

        df_tra = pd.read_csv(ORIG_DIR / "tra_1.csv")
        df_tst = pd.read_csv(ORIG_DIR / "tst_1.csv")
        feature_names = list(df_tra.columns[1:-4])

        tra_y = df_tra.iloc[:, 0].to_numpy(dtype=np.float64)
        tra_x = df_tra.iloc[:, 1:-4].to_numpy(dtype=np.float64)
        tst_y = df_tst.iloc[:, 0].to_numpy(dtype=np.float64)
        tst_x = df_tst.iloc[:, 1:-4].to_numpy(dtype=np.float64)

        print(
            f"[Data] Training samples: {len(tra_y)} (positive={int((tra_y==1).sum())}, "
            f"background={int((tra_y==0).sum())}), features={len(feature_names)}"
        )
        print(
            f"[Data] Test samples:     {len(tst_y)} (positive={int((tst_y==1).sum())}, "
            f"background={int((tst_y==0).sum())})"
        )
        print(f"[Data] Feature names: {feature_names}")

        # Factor comparison between positive flood samples and background samples
        factor_stats = []
        all_samples_x = np.vstack([tra_x, tst_x])
        all_samples_y = np.concatenate([tra_y, tst_y])
        for idx, fname in enumerate(feature_names):
            pos_v = all_samples_x[all_samples_y == 1, idx]
            bg_v = all_samples_x[all_samples_y == 0, idx]
            factor_stats.append(
                {
                    "feature": fname,
                    "pos_mean": round(float(np.mean(pos_v)), 4),
                    "pos_std": round(float(np.std(pos_v)), 4),
                    "bg_mean": round(float(np.mean(bg_v)), 4),
                    "bg_std": round(float(np.std(bg_v)), 4),
                    "diff_mean": round(float(np.mean(pos_v) - np.mean(bg_v)), 4),
                }
            )

        # ------------------------------------------------------------------
        # 2. Train Naive ANN (ann_naive.m) & PBL-ANN (ann_pbl.m), seed = 0
        # ------------------------------------------------------------------
        print("\n" + "-" * 72)
        print("Step 1: Running ann_naive.m reproduction (PatternNet15, seed=0)")
        print("-" * 72)
        t0 = time.time()
        net_naive = PatternNet15(hidden_size=15, train_ratio=0.75, val_ratio=0.25, seed=0)
        net_naive.fit(tra_x, tra_y)
        print(
            f"[Naive ANN] Trained in {time.time() - t0:.3f}s | "
            f"train={net_naive.history_['n_train']}, val={net_naive.history_['n_val']}, "
            f"epochs={net_naive.history_['epochs_run']}, best_epoch={net_naive.history_['best_epoch']}, "
            f"best_val_loss={net_naive.history_['best_val_loss']:.6f}, "
            f"stop_reason={net_naive.history_['stop_reason']}"
        )
        ypre_tst_naive = net_naive.predict_proba(tst_x)
        res_naive = evaluate_predictions(tst_y, ypre_tst_naive, "Naive ANN")

        print("\n" + "-" * 72)
        print("Step 2: Running ann_pbl.m reproduction (PatternNet15 + PBL calibration, seed=0)")
        print("-" * 72)
        t0 = time.time()
        net_pbl = PatternNet15(hidden_size=15, train_ratio=0.75, val_ratio=0.25, seed=0)
        net_pbl.fit(tra_x, tra_y)
        ypre_tra = net_pbl.predict_proba(tra_x)
        ind_pos = (tra_y == 1)
        pos_probs = ypre_tra[ind_pos]
        q50 = float(np.quantile(pos_probs, 0.5))
        c_pbl = float(np.mean(pos_probs[pos_probs > q50]))
        c_mean_all = float(np.mean(pos_probs))
        c_median_all = float(np.median(pos_probs))
        print(
            f"[PBL-ANN] Calibration constant c = {c_pbl:.6f} "
            f"(upper-half positive mean; all-positive mean={c_mean_all:.6f}, median={c_median_all:.6f})"
        )
        ypre_tst_raw = net_pbl.predict_proba(tst_x)
        ypre_tst_pbl = pbl_calibrate_prob(ypre_tst_raw, c_pbl)
        res_pbl = evaluate_predictions(tst_y, ypre_tst_pbl, "PBL-ANN")
        res_pbl["c_calibration"] = c_pbl
        res_pbl["c_mean_all_pos"] = c_mean_all
        res_pbl["c_median_all_pos"] = c_median_all

        # ------------------------------------------------------------------
        # 3. 10-seed stability check (seeds 0..9)
        # ------------------------------------------------------------------
        print("\n" + "-" * 72)
        print("Step 3: Multi-seed robustness verification (seeds 0..9)")
        print("-" * 72)
        seed_records = []
        for sd in range(10):
            m = PatternNet15(hidden_size=15, train_ratio=0.75, val_ratio=0.25, seed=sd).fit(tra_x, tra_y)
            p_tr = m.predict_proba(tra_x)
            pp = p_tr[tra_y == 1]
            c_sd = float(np.mean(pp[pp > np.quantile(pp, 0.5)]))
            p_ts_n = m.predict_proba(tst_x)
            p_ts_p = pbl_calibrate_prob(p_ts_n, c_sd)

            pb_n = perfcurve_roc_pb(tst_y, p_ts_n)[3]
            pb_p = perfcurve_roc_pb(tst_y, p_ts_p)[3]
            # Calibrated AUC and F3 at default & best
            pb_th_n = mf2_best_threshold(tst_y, p_ts_n)
            pri_n = float(np.sum(p_ts_n[tst_y == 0] >= pb_th_n) / np.sum(tst_y == 0))
            c2_n = float(np.sum(tst_y == 1) / (np.sum(tst_y == 1) + pri_n * np.sum(tst_y == 0)))
            pbc_n = perfcurve_roc_cpb(tst_y, p_ts_n, c2_n)[3]
            f_def_n = f3_score_pbc(tst_y, (p_ts_n >= 0.5).astype(np.int8), c2_n)[0]
            f_best_n = f3_score_pbc(tst_y, (p_ts_n >= pb_th_n).astype(np.int8), c2_n)[0]

            pb_th_p = mf2_best_threshold(tst_y, p_ts_p)
            pri_p = float(np.sum(p_ts_p[tst_y == 0] >= pb_th_p) / np.sum(tst_y == 0))
            c2_p = float(np.sum(tst_y == 1) / (np.sum(tst_y == 1) + pri_p * np.sum(tst_y == 0)))
            pbc_p = perfcurve_roc_cpb(tst_y, p_ts_p, c2_p)[3]
            f_def_p = f3_score_pbc(tst_y, (p_ts_p >= 0.5).astype(np.int8), c2_p)[0]
            f_best_p = f3_score_pbc(tst_y, (p_ts_p >= pb_th_p).astype(np.int8), c2_p)[0]

            seed_records.append(
                {
                    "seed": sd,
                    "best_epoch": m.history_["best_epoch"],
                    "c": round(c_sd, 4),
                    "naive_auc_pb": round(pb_n, 4),
                    "naive_auc_pbc": round(pbc_n, 4),
                    "naive_f_def": round(f_def_n, 4),
                    "naive_f_best": round(f_best_n, 4),
                    "pbl_auc_pb": round(pb_p, 4),
                    "pbl_auc_pbc": round(pbc_p, 4),
                    "pbl_f_def": round(f_def_p, 4),
                    "pbl_f_best": round(f_best_p, 4),
                }
            )
        df_seeds = pd.DataFrame(seed_records)
        print(df_seeds.to_string(index=False))
        print(
            f"[10-seed summary] c = {df_seeds['c'].mean():.4f} +/- {df_seeds['c'].std():.4f} | "
            f"Naive PB-AUC = {df_seeds['naive_auc_pb'].mean():.4f} +/- {df_seeds['naive_auc_pb'].std():.4f} | "
            f"PBL PBC-AUC = {df_seeds['pbl_auc_pbc'].mean():.4f} +/- {df_seeds['pbl_auc_pbc'].std():.4f} | "
            f"F(0.5): Naive {df_seeds['naive_f_def'].mean():.4f} vs PBL {df_seeds['pbl_f_def'].mean():.4f}"
        )

        # ------------------------------------------------------------------
        # 4. Load allpixel.csv (19,152,144 rows) and run full-city inference
        # ------------------------------------------------------------------
        print("\n" + "-" * 72)
        print("Step 4: Loading allpixel.csv (19.15M pixels) & running full-city mapping")
        print("-" * 72)
        t0 = time.time()
        allpixel_df = pd.read_csv(
            ORIG_DIR / "allpixel.csv",
            header=None,
            usecols=list(range(14)),
            dtype=np.float32,
            engine="c",
        )
        allpixel_arr = allpixel_df.to_numpy(dtype=np.float32)
        del allpixel_df
        print(f"[Allpixel] Loaded shape {allpixel_arr.shape} in {time.time() - t0:.2f}s")

        # Save column 2 (index 1: DEM) as MATLAB's Feature map (reshape order='F')
        dem_grid = allpixel_arr[:, 1].reshape((nrows, ncols), order="F")
        np.save(OUT_DIR / "feature_dem.npy", dem_grid)
        # Also save landuse2 (idx 4), ndvi (idx 5), rainfall (idx 8), slope (idx 10) for supplementary check
        np.save(OUT_DIR / "feature_landuse2.npy", allpixel_arr[:, 4].reshape((nrows, ncols), order="F"))
        np.save(OUT_DIR / "feature_rainfall.npy", allpixel_arr[:, 8].reshape((nrows, ncols), order="F"))
        np.save(OUT_DIR / "feature_slope.npy", allpixel_arr[:, 10].reshape((nrows, ncols), order="F"))

        # Predict on valid pixels (mathematically identical to predicting all pixels then setting nind = -9999)
        t0 = time.time()
        valid_x = allpixel_arr[valid_flat_f]
        pred_naive_valid = net_naive.predict_proba(valid_x, batch_size=500_000)
        pred_pbl_valid = pbl_calibrate_prob(pred_naive_valid, c_pbl)
        print(f"[Inference] Predicted {len(valid_x):,} valid pixels in {time.time() - t0:.2f}s")

        # Reconstruct full 2D grids in Fortran column-major order matching MATLAB reshape(..., nrows, ncols)
        pred_naive_flat = np.full(nrows * ncols, nodata, dtype=np.float64)
        pred_naive_flat[valid_flat_f] = pred_naive_valid
        grid_naive = pred_naive_flat.reshape((nrows, ncols), order="F")

        pred_pbl_flat = np.full(nrows * ncols, nodata, dtype=np.float64)
        pred_pbl_flat[valid_flat_f] = pred_pbl_valid
        grid_pbl = pred_pbl_flat.reshape((nrows, ncols), order="F")

        # Save local float32 numpy caches for fast figure plotting
        np.save(OUT_DIR / "pred_naive.npy", grid_naive.astype(np.float32))
        np.save(OUT_DIR / "pred_pbl.npy", grid_pbl.astype(np.float32))

        # Write ESRI ASCII rasters via faithful imwriteasc2 port
        t0 = time.time()
        imwriteasc2(
            str(OUT_DIR / "ANN_naive.asc"),
            grid_naive,
            xllcorner,
            yllcorner,
            nrows,
            ncols,
            cellsize,
            nodata,
        )
        imwriteasc2(
            str(OUT_DIR / "ANN_pbl.asc"),
            grid_pbl,
            xllcorner,
            yllcorner,
            nrows,
            ncols,
            cellsize,
            nodata,
        )
        print(f"[Export] Wrote ANN_naive.asc and ANN_pbl.asc in {time.time() - t0:.2f}s")

        # Raster summary statistics
        def grid_stats(vals: np.ndarray) -> dict:
            return {
                "min": round(float(np.min(vals)), 6),
                "max": round(float(np.max(vals)), 6),
                "mean": round(float(np.mean(vals)), 6),
                "std": round(float(np.std(vals)), 6),
                "median": round(float(np.median(vals)), 6),
                "q75": round(float(np.quantile(vals, 0.75)), 6),
                "q90": round(float(np.quantile(vals, 0.90)), 6),
                "pct_ge_05": round(float(100.0 * np.mean(vals >= 0.5)), 2),
                "area_ge_05_km2": round(float(np.sum(vals >= 0.5) * cellsize**2 / 1e6), 2),
            }

        stats_naive = grid_stats(pred_naive_valid)
        stats_pbl = grid_stats(pred_pbl_valid)
        grades_naive = summarize_susceptibility_grades(grid_naive, valid_mask, cellsize)
        grades_pbl = summarize_susceptibility_grades(grid_pbl, valid_mask, cellsize)

        print(f"[Raster Naive] {stats_naive}")
        print(f"[Raster PBL  ] {stats_pbl}")

        # Compare mean factor values across low vs high risk pixels (based on PBL-ANN)
        high_risk_m = pred_pbl_valid >= 0.6
        low_risk_m = pred_pbl_valid < 0.2
        pixel_factor_profile = []
        for idx, fname in enumerate(feature_names):
            col_v = valid_x[:, idx]
            pixel_factor_profile.append(
                {
                    "feature": fname,
                    "all_valid_mean": round(float(np.mean(col_v)), 4),
                    "high_risk_mean": round(float(np.mean(col_v[high_risk_m])), 4),
                    "low_risk_mean": round(float(np.mean(col_v[low_risk_m])), 4),
                }
            )
        del allpixel_arr, valid_x

        # ------------------------------------------------------------------
        # 5. Post-hoc Consistency Check vs Teacher's Reference .asc Files
        # ------------------------------------------------------------------
        print("\n" + "-" * 72)
        print("Step 5: Post-hoc cross-check against teacher's reference MATLAB rasters")
        print("-" * 72)
        ref_naive = read_asc_grid(ORIG_DIR / "ANN_naive.asc", nrows, ncols)
        ref_pbl = read_asc_grid(ORIG_DIR / "ANN_pbl.asc", nrows, ncols)
        # Extract both our 2D grids and reference 2D grids using identical 2D valid_mask
        gn_v = grid_naive[valid_mask]
        gp_v = grid_pbl[valid_mask]
        rn_v = ref_naive[valid_mask]
        rp_v = ref_pbl[valid_mask]

        # Sample 200,000 valid pixels uniformly for fast exact Spearman, full 8M for Pearson/MAE/RMSE
        step = max(1, len(rn_v) // 200_000)
        r_naive_p = float(pearsonr(gn_v, rn_v)[0])
        r_naive_s = float(spearmanr(gn_v[::step], rn_v[::step])[0])
        mae_naive = float(np.mean(np.abs(gn_v - rn_v)))
        rmse_naive = float(np.sqrt(np.mean((gn_v - rn_v) ** 2)))

        r_pbl_p = float(pearsonr(gp_v, rp_v)[0])
        r_pbl_s = float(spearmanr(gp_v[::step], rp_v[::step])[0])
        mae_pbl = float(np.mean(np.abs(gp_v - rp_v)))
        rmse_pbl = float(np.sqrt(np.mean((gp_v - rp_v) ** 2)))

        # Infer teacher's calibration constant c from ref rasters
        cmask = (rn_v > 0.05) & (rn_v < 0.5) & (rp_v < 0.99)
        c_teacher = float(np.median(1.0 / (1.0 + rp_v[cmask] * (1.0 - rn_v[cmask]) / rn_v[cmask])))

        # Also evaluate teacher's reference rasters at tst_1.csv (row, col) pixel locations for reference!
        tst_rows = df_tst["row"].to_numpy(dtype=int) - 1  # MATLAB 1-based -> Python 0-based
        tst_cols = df_tst["col"].to_numpy(dtype=int) - 1
        ref_tst_naive = ref_naive[tst_rows, tst_cols]
        ref_tst_pbl = ref_pbl[tst_rows, tst_cols]
        ref_eval_naive = evaluate_predictions(tst_y, ref_tst_naive, "Teacher Ref Naive (sampled from .asc)")
        ref_eval_pbl = evaluate_predictions(tst_y, ref_tst_pbl, "Teacher Ref PBL   (sampled from .asc)")

        ref_comparison = {
            "teacher_inferred_c": round(c_teacher, 6),
            "repro_c": round(c_pbl, 6),
            "naive_pearson_r": round(r_naive_p, 4),
            "naive_spearman_rho": round(r_naive_s, 4),
            "naive_mae": round(mae_naive, 4),
            "naive_rmse": round(rmse_naive, 4),
            "pbl_pearson_r": round(r_pbl_p, 4),
            "pbl_spearman_rho": round(r_pbl_s, 4),
            "pbl_mae": round(mae_pbl, 4),
            "pbl_rmse": round(rmse_pbl, 4),
            "teacher_ref_naive_stats": grid_stats(rn_v),
            "teacher_ref_pbl_stats": grid_stats(rp_v),
            "teacher_ref_tst_eval": {
                "naive_auc_pb": round(ref_eval_naive["auc_roc_pb"], 4),
                "naive_auc_pbc": round(ref_eval_naive["auc_roc_pbc"], 4),
                "naive_default_F": round(ref_eval_naive["default_threshold"]["F"], 4),
                "naive_best_F": round(ref_eval_naive["best_threshold"]["F"], 4),
                "pbl_auc_pb": round(ref_eval_pbl["auc_roc_pb"], 4),
                "pbl_auc_pbc": round(ref_eval_pbl["auc_roc_pbc"], 4),
                "pbl_default_F": round(ref_eval_pbl["default_threshold"]["F"], 4),
                "pbl_best_F": round(ref_eval_pbl["best_threshold"]["F"], 4),
            },
        }
        print(
            f"[Cross-check vs Teacher MATLAB Reference]\n"
            f"  Naive ANN: Pearson r = {r_naive_p:.4f}, Spearman rho = {r_naive_s:.4f}, "
            f"MAE = {mae_naive:.4f}, RMSE = {rmse_naive:.4f}\n"
            f"  PBL-ANN:   Pearson r = {r_pbl_p:.4f}, Spearman rho = {r_pbl_s:.4f}, "
            f"MAE = {mae_pbl:.4f}, RMSE = {rmse_pbl:.4f}\n"
            f"  Calibration constant c: Python={c_pbl:.4f} vs MATLAB ref={c_teacher:.4f}"
        )

        # ------------------------------------------------------------------
        # 6. Save structured JSON & CSV deliverables
        # ------------------------------------------------------------------
        summary_rows = [
            {
                "Model": "Naive ANN (ann_naive)",
                "Calibration_c": "-",
                "Best_Threshold_p_best": round(res_naive["p_best"], 4),
                "Eval_c2": round(res_naive["c2"], 4),
                "Default0.5_F": round(res_naive["default_threshold"]["F"], 4),
                "Default0.5_Recall": round(res_naive["default_threshold"]["recall"], 4),
                "Default0.5_Precision": round(res_naive["default_threshold"]["precision"], 4),
                "BestTh_F": round(res_naive["best_threshold"]["F"], 4),
                "BestTh_Recall": round(res_naive["best_threshold"]["recall"], 4),
                "BestTh_Precision": round(res_naive["best_threshold"]["precision"], 4),
                "PB_AUCROC": round(res_naive["auc_roc_pb"], 4),
                "PBC_AUCROC": round(res_naive["auc_roc_pbc"], 4),
                "City_Mean_Prob": stats_naive["mean"],
                "City_HighProb_ge0.5_Pct": stats_naive["pct_ge_05"],
                "City_HighProb_ge0.5_km2": stats_naive["area_ge_05_km2"],
            },
            {
                "Model": "PBL-ANN (ann_pbl)",
                "Calibration_c": round(c_pbl, 4),
                "Best_Threshold_p_best": round(res_pbl["p_best"], 4),
                "Eval_c2": round(res_pbl["c2"], 4),
                "Default0.5_F": round(res_pbl["default_threshold"]["F"], 4),
                "Default0.5_Recall": round(res_pbl["default_threshold"]["recall"], 4),
                "Default0.5_Precision": round(res_pbl["default_threshold"]["precision"], 4),
                "BestTh_F": round(res_pbl["best_threshold"]["F"], 4),
                "BestTh_Recall": round(res_pbl["best_threshold"]["recall"], 4),
                "BestTh_Precision": round(res_pbl["best_threshold"]["precision"], 4),
                "PB_AUCROC": round(res_pbl["auc_roc_pb"], 4),
                "PBC_AUCROC": round(res_pbl["auc_roc_pbc"], 4),
                "City_Mean_Prob": stats_pbl["mean"],
                "City_HighProb_ge0.5_Pct": stats_pbl["pct_ge_05"],
                "City_HighProb_ge0.5_km2": stats_pbl["area_ge_05_km2"],
            },
        ]
        pd.DataFrame(summary_rows).to_csv(OUT_DIR / "模型精度指标汇总.csv", index=False, encoding="utf-8-sig")

        grade_table = []
        for gn, gp in zip(grades_naive, grades_pbl):
            grade_table.append(
                {
                    "Susceptibility_Grade": gn["grade"],
                    "Naive_Area_km2": gn["area_km2"],
                    "Naive_Pct": gn["ratio_pct"],
                    "PBL_Area_km2": gp["area_km2"],
                    "PBL_Pct": gp["ratio_pct"],
                    "Diff_Area_km2": round(gp["area_km2"] - gn["area_km2"], 2),
                    "Diff_Pct": round(gp["ratio_pct"] - gn["ratio_pct"], 2),
                }
            )
        pd.DataFrame(grade_table).to_csv(OUT_DIR / "内涝易发区面积统计.csv", index=False, encoding="utf-8-sig")
        df_seeds.to_csv(OUT_DIR / "多种子稳定性检验结果.csv", index=False, encoding="utf-8-sig")
        pd.DataFrame(factor_stats).to_csv(OUT_DIR / "样本环境因子统计.csv", index=False, encoding="utf-8-sig")
        pd.DataFrame(pixel_factor_profile).to_csv(OUT_DIR / "全区高低风险区因子特征.csv", index=False, encoding="utf-8-sig")

        payload = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "grid": {
                "nrows": nrows,
                "ncols": ncols,
                "cellsize": cellsize,
                "xllcorner": xllcorner,
                "yllcorner": yllcorner,
                "nodata": nodata,
                "valid_pixels": int(valid_mask.sum()),
                "valid_area_km2": round(float(valid_mask.sum() * cellsize**2 / 1e6), 2),
            },
            "samples": {
                "train_total": int(len(tra_y)),
                "train_pos": int((tra_y == 1).sum()),
                "train_bg": int((tra_y == 0).sum()),
                "test_total": int(len(tst_y)),
                "test_pos": int((tst_y == 1).sum()),
                "test_bg": int((tst_y == 0).sum()),
                "features": feature_names,
            },
            "training_history": {
                k: v
                for k, v in net_naive.history_.items()
                if k not in ("train_losses", "val_losses")
            },
            "training_curves": {
                "train_losses": net_naive.history_["train_losses"],
                "val_losses": net_naive.history_["val_losses"],
            },
            "naive_ann": {
                "test_eval": res_naive,
                "raster_stats": stats_naive,
                "grades": grades_naive,
            },
            "pbl_ann": {
                "test_eval": res_pbl,
                "raster_stats": stats_pbl,
                "grades": grades_pbl,
            },
            "teacher_reference_crosscheck": ref_comparison,
            "multiseed_records": seed_records,
            "sample_factor_stats": factor_stats,
            "pixel_factor_profile": pixel_factor_profile,
        }
        with open(OUT_DIR / "实验完整结果汇总.json", "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

        print("\n" + "=" * 72)
        print(f"ALL EXPERIMENTS COMPLETED SUCCESSFULLY in {time.time() - t_start:.2f}s")
        print("=" * 72)
    finally:
        sys.stdout = tee.terminal
        tee.close()


if __name__ == "__main__":
    main()
