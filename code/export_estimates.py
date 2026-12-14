"""Export the window-level estimates (kesh/baho_XX.npz written by asosiy.py) to plain CSV files.

Usage:  python export_estimates.py <folder with baho_XX.npz> <output folder>

One file per night, one row per 30 s window (hop 5 s). Rates are in breaths/min.
Empty cells mean that no valid estimate existed for that window.
"""
import sys
from pathlib import Path

import numpy as np

COLUMNS = [  # (name in the npz written by asosiy.py, column name in the CSV)
    ("psd", "ref_rate_psd"),
    ("ibi", "ref_rate_interval"),
    ("CSI", "csi"), ("CSI_c", "csi_confidence"),
    ("CSI_tanlashsiz", "csi_no_selection"), ("CSI_tanlashsiz_c", "csi_no_selection_confidence"),
    ("CSI_v2", "csi60"), ("CSI_v2_c", "csi60_confidence"),
    ("CIR", "uwb_cir"), ("CIR_c", "uwb_cir_confidence"),
    ("CIR_tanlashsiz", "uwb_cir_no_selection"), ("CIR_tanlashsiz_c", "uwb_cir_no_selection_confidence"),
    ("RSS", "rss"), ("RSS_c", "rss_confidence"),
    ("RSS_tanlashsiz", "rss_no_selection"), ("RSS_tanlashsiz_c", "rss_no_selection_confidence"),
]


def fmt(v, digits):
    return "" if not np.isfinite(v) else f"{v:.{digits}f}"


def main(src, dst):
    src, dst = Path(src), Path(dst)
    dst.mkdir(parents=True, exist_ok=True)
    for f in sorted(src.glob("baho_*.npz")):
        z = np.load(f)
        day = int(f.stem.split("_")[1])
        tc, ok = z["tc"], z["ok"]
        cols = [(src_name, out_name) for src_name, out_name in COLUMNS if src_name in z.files]
        header = ["window_centre_unix_s", "ref_valid"] + [o for _, o in cols]
        with open(dst / f"night_{day:02d}.csv", "w", encoding="utf-8", newline="\n") as out:
            out.write(",".join(header) + "\n")
            for i in range(len(tc)):
                row = [f"{tc[i]:.1f}", "1" if ok[i] else "0"]
                for s, o in cols:
                    row.append(fmt(z[s][i], 4 if o.endswith("confidence") else 3))
                out.write(",".join(row) + "\n")
        missing = [o for s, o in COLUMNS if s not in z.files]
        print(f"night_{day:02d}.csv: {len(tc)} windows" + (f" (no {', '.join(missing)})" if missing else ""))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
