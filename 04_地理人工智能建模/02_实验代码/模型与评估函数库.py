"""
Core utilities faithfully porting the teacher's MATLAB scripts for the
GeoAI Urban Flood Susceptibility Modeling (Naive ANN vs. PBL-ANN) experiment.

Faithful 1:1 ports of:
  - F2.m
  - MF2.m
  - F3.m
  - perfcurve_roc_cpb.m
  - imwriteasc.m / imwriteasc2.m
  - MATLAB patternnet(15) (mapminmax + initnw + tansig + logsig + crossentropy
    + Moller 1993 trainscg + 75%/25% early stopping)
"""

from __future__ import annotations

import numpy as np
from sklearn.metrics import roc_curve


# ---------------------------------------------------------------------------
# 1. Exact ports of teacher's evaluation helper functions (F2, MF2, F3, ROC)
# ---------------------------------------------------------------------------

def f2_score_pb(ref: np.ndarray, pre: np.ndarray) -> float:
    """Exact port of F2.m: F2 score without prevalence calibration."""
    ref_b = (ref == 1)
    pre_b = (pre == 1)
    tp = int(np.sum(ref_b & pre_b))
    fp = int(np.sum((~ref_b) & pre_b))
    fn = int(np.sum(ref_b & (~pre_b)))
    if tp + fp > 0:
        return 2.0 * tp / (tp + fn + fp)
    return 0.0


def mf2_best_threshold(ref: np.ndarray, pre: np.ndarray) -> float:
    """Exact port of MF2.m: 3-stage coarse-to-fine threshold search maximizing F2."""
    def _search(grid: np.ndarray) -> float:
        scores = np.array([f2_score_pb(ref, (pre >= c).astype(np.int8)) for c in grid])
        # MATLAB sortrows(Cs, 2) is stable ascending; Cs(end, 1) picks last max
        order = np.argsort(scores, kind="mergesort")
        return float(grid[order[-1]])

    # Stage 1: 0.1 : 0.1 : 0.9
    cbest = _search(np.round(np.arange(0.1, 0.9 + 1e-9, 0.1), 6))
    # Stage 2: cbest-0.09 : 0.01 : cbest+0.09
    cbest = _search(np.round(np.arange(cbest - 0.09, cbest + 0.09 + 1e-9, 0.01), 6))
    # Stage 3: cbest-0.009 : 0.001 : cbest+0.009
    cbest = _search(np.round(np.arange(cbest - 0.009, cbest + 0.009 + 1e-9, 0.001), 6))
    return float(np.round(cbest, 6))


def f3_score_pbc(ref: np.ndarray, pre: np.ndarray, c: float) -> tuple[float, float, float]:
    """Exact port of F3.m: calibrated F-score, recall, precision given c = P(s=1|y=1)."""
    ref_b = (ref == 1)
    pre_b = (pre == 1)
    tp = float(np.sum(ref_b & pre_b))
    fp = float(np.sum((~ref_b) & pre_b))
    fn = float(np.sum(ref_b & (~pre_b)))
    if tp + fp > 0:
        f_val = 2.0 * (1.0 - c) * tp / ((1.0 - c) * (tp + fn) + c * fp)
        r_val = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        p_val = ((1.0 - c) / c) * tp / fp if (c > 0 and fp > 0) else 0.0
        return float(f_val), float(r_val), float(p_val)
    return 0.0, 0.0, 0.0


def perfcurve_roc_pb(ref: np.ndarray, pre: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """Equivalent to MATLAB perfcurve(tst_y, ypre, '1')."""
    fpr, tpr, thresholds = roc_curve(ref, pre, pos_label=1)
    auc_val = float(np.trapezoid(tpr, fpr))
    return fpr, tpr, thresholds, auc_val


def perfcurve_roc_cpb(ref: np.ndarray, pre: np.ndarray, c: float) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """Exact port of perfcurve_roc_cpb.m: calibrated ROC for presence-background data."""
    d_eps = 1e-8
    ref = np.asarray(ref).ravel()
    pre = np.asarray(pre).ravel()
    a = np.unique(pre)  # ascending
    n_pos = float(np.sum(ref == 1))
    n_total = float(ref.shape[0])

    # Vectorized exact computation for all unique thresholds
    # Descend by threshold directly (matches sortrows(XYT, 3, 'descend'))
    thresholds = a[::-1]
    x_list = np.empty_like(thresholds, dtype=np.float64)
    y_list = np.empty_like(thresholds, dtype=np.float64)

    denom_x = n_total * c - n_pos
    for i, t in enumerate(thresholds):
        pre_bin = pre >= t
        tp = float(np.sum((ref == 1) & pre_bin))
        y_tpr = tp / n_pos
        x_fpr = (float(np.sum(pre_bin)) * c - tp) / denom_x
        x_list[i] = x_fpr
        y_list[i] = y_tpr

    # Add origin point if needed
    if x_list[0] + y_list[0] > d_eps:
        x_list = np.concatenate([[0.0], x_list])
        y_list = np.concatenate([[0.0], y_list])
        thresholds = np.concatenate([[float(np.max(a)) + d_eps], thresholds])

    # Normalize X (clip negative calibrated FPR to 0)
    x_list = np.where(x_list < 0.0, 0.0, x_list)
    auc_val = float(np.trapezoid(y_list, x_list))
    return x_list, y_list, thresholds, auc_val


def pbl_calibrate_prob(prob: np.ndarray, c: float) -> np.ndarray:
    """Exact port of PBL calibration equation in ann_pbl.m."""
    p = np.asarray(prob, dtype=np.float64)
    with np.errstate(divide="ignore", invalid="ignore"):
        cal = ((1.0 - c) / c) * (p / (1.0 - p))
    # Match MATLAB IEEE 754 semantics: p==1 -> Inf -> clamped to 1
    cal = np.where(np.isnan(cal), 1.0, cal)
    cal = np.clip(cal, 0.0, 1.0)
    return cal


def imwriteasc2(
    output_path: str,
    data: np.ndarray,
    xllcorner: float,
    yllcorner: float,
    nrows: int,
    ncols: int,
    cellsize: float,
    nodata_value: float = -9999,
    ori: int = 0,
) -> None:
    """Exact port of imwriteasc2.m / imwriteasc.m (ESRI ASCII Grid writer)."""
    arr = np.flipud(data) if ori == 1 else data
    header_lines = [
        f"ncols         {int(ncols)}",
        f"nrows         {int(nrows)}",
        f"xllcorner     {xllcorner:.16g}",
        f"yllcorner     {yllcorner:.16g}",
        f"cellsize      {cellsize:.16g}",
        f"NODATA_value  {int(nodata_value) if float(nodata_value).is_integer() else nodata_value}",
    ]
    with open(output_path, "w", encoding="utf-8") as f:
        for line in header_lines:
            f.write(line + "\n")
        # Fast row-by-row formatting; exact integer -9999 for nodata to match MATLAB
        nd = float(nodata_value)
        for r in range(arr.shape[0]):
            row = arr[r]
            tokens = [
                "-9999" if v == nd else f"{v:.16g}"
                for v in row
            ]
            f.write(" ".join(tokens) + "\n")


# ---------------------------------------------------------------------------
# 2. Faithful reproduction of MATLAB patternnet(15) + trainscg
# ---------------------------------------------------------------------------

class PatternNet15:
    """
    Faithful NumPy implementation of MATLAB's patternnet(15) for binary targets:
      - Input preprocessing: mapminmax to [-1, 1] fitted on training inputs
      - Architecture: n_in -> 15 (tansig/tanh) -> 1 (logsig/sigmoid)
      - Weight init: Nguyen-Widrow (initnw)
      - Loss: Binary cross-entropy (MATLAB crossentropy)
      - Data split: 75% train / 25% val / 0% test (dividerand)
      - Optimizer: Moller (1993) Scaled Conjugate Gradient (trainscg)
      - Early stopping: max_fail = 6 validation checks, restoring best validation weights
    """

    def __init__(
        self,
        hidden_size: int = 15,
        train_ratio: float = 0.75,
        val_ratio: float = 0.25,
        max_epochs: int = 1000,
        max_fail: int = 6,
        sigma: float = 5e-5,
        lambda_init: float = 5e-7,
        min_grad: float = 1e-6,
        seed: int = 0,
    ) -> None:
        self.hidden_size = hidden_size
        self.train_ratio = train_ratio
        self.val_ratio = val_ratio
        self.max_epochs = max_epochs
        self.max_fail = max_fail
        self.sigma = sigma
        self.lambda_init = lambda_init
        self.min_grad = min_grad
        self.seed = seed

        self.x_min_: np.ndarray | None = None
        self.x_span_: np.ndarray | None = None
        self.w_best_: np.ndarray | None = None
        self.n_in_: int = 0
        self.history_: dict = {}

    def _scale_inputs(self, x: np.ndarray) -> np.ndarray:
        return 2.0 * (x - self.x_min_) / self.x_span_ - 1.0

    def _unpack(self, w: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
        h = self.hidden_size
        d = self.n_in_
        idx1 = d * h
        idx2 = idx1 + h
        idx3 = idx2 + h
        W1 = w[:idx1].reshape(d, h)
        b1 = w[idx1:idx2]
        W2 = w[idx2:idx3].reshape(h, 1)
        b2 = float(w[idx3])
        return W1, b1, W2, b2

    def _init_nguyen_widrow(self, rng: np.random.Generator) -> np.ndarray:
        """MATLAB initnw style initialization for [-1, 1] scaled inputs."""
        d = self.n_in_
        h = self.hidden_size
        # Hidden layer Nguyen-Widrow
        W1 = rng.uniform(-1.0, 1.0, size=(d, h))
        norms = np.linalg.norm(W1, axis=0, keepdims=True)
        norms = np.where(norms == 0, 1.0, norms)
        beta = 0.7 * (h ** (1.0 / d))
        W1 = beta * W1 / norms
        b1 = rng.uniform(-beta, beta, size=(h,))
        # Output layer small uniform
        W2 = rng.uniform(-0.5, 0.5, size=(h, 1))
        b2 = rng.uniform(-0.5, 0.5, size=(1,))
        return np.concatenate([W1.ravel(), b1.ravel(), W2.ravel(), b2.ravel()])

    @staticmethod
    def _sigmoid(z: np.ndarray) -> np.ndarray:
        z_clip = np.clip(z, -500.0, 500.0)
        return 1.0 / (1.0 + np.exp(-z_clip))

    def _forward_and_loss(self, w: np.ndarray, X: np.ndarray, y: np.ndarray) -> tuple[float, np.ndarray]:
        W1, b1, W2, b2 = self._unpack(w)
        A1 = np.tanh(X @ W1 + b1)
        z2 = (A1 @ W2).ravel() + b2
        p = self._sigmoid(z2)
        eps = 1e-12
        p_safe = np.clip(p, eps, 1.0 - eps)
        loss = float(-np.mean(y * np.log(p_safe) + (1.0 - y) * np.log(1.0 - p_safe)))
        return loss, p

    def _loss_and_grad(self, w: np.ndarray, X: np.ndarray, y: np.ndarray) -> tuple[float, np.ndarray]:
        n = float(X.shape[0])
        W1, b1, W2, b2 = self._unpack(w)
        A1 = np.tanh(X @ W1 + b1)
        z2 = (A1 @ W2).ravel() + b2
        p = self._sigmoid(z2)
        eps = 1e-12
        p_safe = np.clip(p, eps, 1.0 - eps)
        loss = float(-np.mean(y * np.log(p_safe) + (1.0 - y) * np.log(1.0 - p_safe)))

        # Backprop for binary cross-entropy + sigmoid: dL/dz2 = (p - y) / n
        dz2 = (p - y) / n  # (n,)
        dW2 = A1.T @ dz2.reshape(-1, 1)  # (h, 1)
        db2 = np.array([np.sum(dz2)], dtype=np.float64)
        dA1 = np.outer(dz2, W2.ravel())  # (n, h)
        dz1 = dA1 * (1.0 - A1 * A1)  # tanh derivative
        dW1 = X.T @ dz1  # (d, h)
        db1 = np.sum(dz1, axis=0)  # (h,)

        grad = np.concatenate([dW1.ravel(), db1.ravel(), dW2.ravel(), db2.ravel()])
        return loss, grad

    def fit(self, X_raw: np.ndarray, y_raw: np.ndarray) -> "PatternNet15":
        X_raw = np.asarray(X_raw, dtype=np.float64)
        y_raw = np.asarray(y_raw, dtype=np.float64).ravel()
        n_samples, self.n_in_ = X_raw.shape

        # MATLAB mapminmax fitted on all provided training inputs (tra_x)
        self.x_min_ = np.min(X_raw, axis=0)
        x_max = np.max(X_raw, axis=0)
        self.x_span_ = np.where(x_max > self.x_min_, x_max - self.x_min_, 1.0)
        X = self._scale_inputs(X_raw)

        # dividerand: 75% train, 25% validation
        rng = np.random.default_rng(self.seed)
        perm = rng.permutation(n_samples)
        n_train = int(round(n_samples * self.train_ratio))
        tr_idx = perm[:n_train]
        va_idx = perm[n_train:]

        X_tr, y_tr = X[tr_idx], y_raw[tr_idx]
        X_va, y_va = X[va_idx], y_raw[va_idx]

        # Initialize weights
        w = self._init_nguyen_widrow(rng)
        n_params = w.size

        # Moller (1993) Scaled Conjugate Gradient (MATLAB trainscg)
        lam = self.lambda_init
        lam_bar = 0.0
        E_tr, g = self._loss_and_grad(w, X_tr, y_tr)
        r = -g.copy()
        p = r.copy()
        success = True

        E_va, _ = self._forward_and_loss(w, X_va, y_va)
        best_val_loss = E_va
        best_w = w.copy()
        best_epoch = 0
        val_fail = 0

        train_losses = [E_tr]
        val_losses = [E_va]
        stop_reason = "max_epochs"

        for k in range(1, self.max_epochs + 1):
            p_norm2 = float(np.dot(p, p))
            p_norm = np.sqrt(p_norm2)
            if p_norm == 0.0:
                stop_reason = "zero_direction"
                break

            if success:
                sigma_k = self.sigma / p_norm
                _, g_step = self._loss_and_grad(w + sigma_k * p, X_tr, y_tr)
                s = (g_step - g) / sigma_k
                delta = float(np.dot(p, s))

            delta = delta + (lam - lam_bar) * p_norm2
            if delta <= 0.0:
                lam_bar = 2.0 * (lam - delta / p_norm2)
                delta = -delta + lam * p_norm2
                lam = lam_bar

            mu = float(np.dot(p, r))
            alpha = mu / delta

            w_new = w + alpha * p
            E_new, _ = self._forward_and_loss(w_new, X_tr, y_tr)
            Delta = 2.0 * delta * (E_tr - E_new) / (mu * mu + 1e-30)

            if Delta >= 0.0:
                w = w_new
                E_tr, g_new = self._loss_and_grad(w, X_tr, y_tr)
                r_new = -g_new
                lam_bar = 0.0
                success = True
                if k % n_params == 0:
                    p = r_new.copy()
                else:
                    beta = (float(np.dot(r_new, r_new)) - float(np.dot(r_new, r))) / (mu + 1e-30)
                    p = r_new + beta * p
                r = r_new
                g = g_new
                if Delta >= 0.75:
                    lam = max(0.25 * lam, 1e-15)
            else:
                lam_bar = lam
                success = False

            if Delta < 0.25:
                lam = min(lam + delta * (1.0 - Delta) / p_norm2, 1e20)

            # Evaluate validation loss every epoch (MATLAB early stopping)
            E_va, _ = self._forward_and_loss(w, X_va, y_va)
            train_losses.append(E_tr)
            val_losses.append(E_va)

            if E_va < best_val_loss - 1e-9:
                best_val_loss = E_va
                best_w = w.copy()
                best_epoch = k
                val_fail = 0
            else:
                val_fail += 1

            if val_fail >= self.max_fail:
                stop_reason = f"validation_stop (max_fail={self.max_fail})"
                break

            if float(np.linalg.norm(g)) < self.min_grad:
                stop_reason = "min_grad"
                break

        self.w_best_ = best_w
        self.history_ = {
            "n_train": int(len(tr_idx)),
            "n_val": int(len(va_idx)),
            "n_params": int(n_params),
            "epochs_run": int(len(train_losses) - 1),
            "best_epoch": int(best_epoch),
            "best_val_loss": float(best_val_loss),
            "final_train_loss": float(train_losses[best_epoch]),
            "stop_reason": stop_reason,
            "train_losses": train_losses,
            "val_losses": val_losses,
        }
        return self

    def predict_proba(self, X_raw: np.ndarray, batch_size: int = 500_000) -> np.ndarray:
        """Predict posterior probability Pr(y=1|x), batched for memory efficiency on 19M pixels."""
        W1, b1, W2, b2 = self._unpack(self.w_best_)
        n = X_raw.shape[0]
        out = np.empty(n, dtype=np.float64)
        for start in range(0, n, batch_size):
            end = min(start + batch_size, n)
            Xb = self._scale_inputs(np.asarray(X_raw[start:end], dtype=np.float64))
            A1 = np.tanh(Xb @ W1 + b1)
            z2 = (A1 @ W2).ravel() + b2
            out[start:end] = self._sigmoid(z2)
        return out
