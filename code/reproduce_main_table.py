"""Recompute the primary results (Table 2 of the paper) from the exported CSV files only.

Usage:  python reproduce_main_table.py <estimates folder>

Needs only numpy. Uses the same rules and the same bootstrap seed as asosiy.py (function `natija`),
so the numbers should match results/natija_17.txt exactly.
Primary set: nights 2-12 and 14-19 (17 patients; nights 0 and 1 were used for development, night 13 has
no polysomnography). Skill = 1 - MAE(method) / MAE(B2); B2 = median rate of the other patients.
"""
import sys
from pathlib import Path

import numpy as np

NIGHTS = list(range(2, 13)) + list(range(14, 20))
METHODS = ["csi", "csi_no_selection", "csi60", "uwb_cir", "uwb_cir_no_selection", "rss", "rss_no_selection"]
B = 10000


def load(folder, night):
    path = Path(folder) / f"night_{night:02d}.csv"
    names = path.open(encoding="utf-8").readline().strip().split(",")
    a = np.genfromtxt(path, delimiter=",", skip_header=1)
    return {n: a[:, i] for i, n in enumerate(names)}


def main(folder):
    Z = {d: load(folder, d) for d in NIGHTS}
    for z in Z.values():
        z["ok"] = z["ref_valid"] == 1
    med = {d: np.nanmedian(z["ref_rate_psd"][z["ok"]]) for d, z in Z.items()}
    rng = np.random.default_rng(20261210)
    print(f"{'method':22s}{'n':>3s}{'median':>10s}{'MAE':>7s}{'B2':>7s}   skill vs B2 [95% CI]")
    for nm in METHODS:
        P = []
        for d, z in Z.items():
            if nm not in z:
                continue
            u = z["ok"] & np.isfinite(z[nm])
            if u.sum() < 100:
                continue
            y = z["ref_rate_psd"][u]
            b2 = np.median([med[o] for o in NIGHTS if o != d])
            e = np.abs(z[nm][u] - y)
            P.append([e.mean(), np.abs(15 - y).mean(), np.abs(b2 - y).mean(), np.median(e)])
        P = np.array(P); n = len(P)
        m = P[rng.integers(0, n, (B, n))].mean(1)
        lo, hi = np.percentile(1 - m[:, 0] / m[:, 2], [2.5, 97.5])
        q = P.mean(0)
        all_e = np.concatenate([np.abs(Z[d][nm] - Z[d]["ref_rate_psd"])[Z[d]["ok"] & np.isfinite(Z[d][nm])]
                                for d in Z if nm in Z[d]])
        print(f"{nm:22s}{n:3d}{np.median(all_e):10.2f}{q[0]:7.2f}{q[2]:7.2f}   {1 - q[0] / q[2]:+.2f} [{lo:+.2f}; {hi:+.2f}]")


if __name__ == "__main__":
    main(sys.argv[1])
