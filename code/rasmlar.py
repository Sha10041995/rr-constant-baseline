"""Qo'lyozma rasmlari va matnda ishlatiladigan qo'shimcha sonlar. Baholar: kesh/baho_XX.npz (muzlatilgan tahlil)."""
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import nafas as N

sys.stdout.reconfigure(encoding="utf-8")
OUT = Path(__file__).resolve().parent / "qolyozma"; OUT.mkdir(exist_ok=True)
DAYS = [d for d in range(2, 20) if d != 13]
INK, SEC, GR = "#191919", "#666666", "#e3e3e3"
KO = {"CSI": ("CSI", "#257de0", "-", "o"), "CIR": ("UWB CIR", "#f47230", "--", "s"),
      "RSS": ("RSS", "#00b894", "-.", "^"), "CSI_v2": ("CSI-60", "#6a4ce2", ":", "D")}
plt.rcParams.update({"font.family": "Arial", "font.size": 8, "axes.edgecolor": SEC, "axes.labelcolor": INK, "xtick.color": SEC,
                     "ytick.color": SEC, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": .6,
                     "xtick.major.width": .6, "ytick.major.width": .6, "pdf.fonttype": 42, "legend.frameon": False})

Z = {d: dict(np.load(N.KESH / f"baho_{d:02d}.npz")) for d in DAYS}
med = {d: np.nanmedian(z["psd"][z["ok"]]) for d, z in Z.items()}
b2 = {d: np.median([med[o] for o in DAYS if o != d]) for d in DAYS}


def use(d, nm):
    return Z[d]["ok"] & np.isfinite(Z[d][nm])


def err(d, nm):
    u = use(d, nm); y = Z[d]["psd"][u]
    return np.abs(Z[d][nm][u] - y), np.abs(b2[d] - y)


def save(f, n):
    f.savefig(OUT / f"Figure_{n}.pdf", bbox_inches="tight"); f.savefig(OUT / f"Figure_{n}.png", dpi=400, bbox_inches="tight"); plt.close(f)


def grid(ax, axis="y"):
    ax.grid(axis=axis, color=GR, lw=.5); ax.set_axisbelow(True)


# 1. Bitta tun: CSI ustunligi bo'yicha aynan o'rtadagi bemor
sk = {d: 1 - err(d, "CSI")[0].mean() / err(d, "CSI")[1].mean() for d in DAYS}
d = sorted(sk, key=sk.get)[len(DAYS) // 2]
z = Z[d]; h = (z["tc"] - z["tc"][0]) / 3600; y = np.where(z["ok"], z["psd"], np.nan)
print(f"1-rasm: day{d:02d}, CSI ustunligi {sk[d]:+.2f}, B2 {b2[d]:.2f}, MAE {err(d, 'CSI')[0].mean():.2f} / {err(d, 'CSI')[1].mean():.2f}, mediana xato {np.median(err(d, 'CSI')[0]):.2f}")
f, ax = plt.subplots(figsize=(7.1, 2.4))
ax.plot(h, z["CSI"], ".", ms=1.6, color=KO["CSI"][1], alpha=.45, label="CSI estimate", rasterized=True)
ax.plot(h, y, color=INK, lw=.7, label="Reference (RIP belts)")
ax.axhline(b2[d], color="#dc3c3d", lw=1.2, ls="--", label="Constant guess (median of the other patients)")
ax.set(xlabel="Time from start of analysis (h)", ylabel="Respiratory rate (breaths/min)", xlim=(0, h[-1]), ylim=(5, 25)); grid(ax)
ax.legend(loc="lower center", bbox_to_anchor=(.5, 1), ncol=3, markerscale=5)
save(f, 1)

# 2. Xatoning yig'ma taqsimoti
f, ax = plt.subplots(figsize=(3.5, 2.9)); x = np.arange(0, 14.01, .05)
EB = []
for nm in ("CSI", "CIR", "RSS"):
    E = [err(d, nm) for d in DAYS if nm in Z[d]]
    c = np.mean([[(e <= v + 1e-9).mean() for v in x] for e, _ in E], 0)        # bemorlarga teng vazn
    ax.plot(x, 100 * c, color=KO[nm][1], ls=KO[nm][2], lw=1.6, label=KO[nm][0])
    if nm == "CSI":
        g = np.mean([[(e <= v + 1e-9).mean() for v in x] for _, e in E], 0); k = int(np.argmax((g > c) & (x > 1)))
        print(f"2-rasm: CSI va taxmin egri chiziqlari {x[k]:.2f} marta/daq da kesishadi ({100 * c[k]:.0f}%)")
ax.plot(x, 100 * g, color=INK, lw=1.6, label="Constant guess (B2)")
ax.set(xlabel="Absolute error (breaths/min)", ylabel="Windows within error (%)", xlim=(0, 14), ylim=(0, 100)); grid(ax); ax.legend(loc="lower right")
save(f, 2)

# 3. Ustunlik va ishonch oralig'i: muzlatilgan natija faylidan
T = (N.HERE / "natija_17.txt").read_text(encoding="utf-8-sig").split("== Ikki etalon")[0]
R = {}
for q in T.splitlines():
    m = re.match(r"^(CSI\w*|CIR\w*|RSS\w*)\s", q)
    if m:
        R[m[1]] = [tuple(map(float, v)) for v in re.findall(r"([+-]\d\.\d\d) \[([+-]\d\.\d\d); ([+-]\d\.\d\d)\]", q)]
nom = [("CSI", "CSI"), ("CIR", "UWB CIR"), ("RSS", "RSS"), ("CSI_v2", "CSI-60 (secondary)"), ("CSI_tanlashsiz", "CSI, no stream selection"),
       ("CIR_tanlashsiz", "UWB CIR, no stream selection"), ("RSS_tanlashsiz", "RSS, no stream selection")]
f, ax = plt.subplots(figsize=(5.2, 2.7))
for i, (k, t) in enumerate(nom):
    for j, (c, mk, lb, dy) in enumerate((("#257de0", "o", "vs other patients' median (B2)", -.14), (SEC, "s", "vs fixed 15 breaths/min (B1)", .14))):
        s, lo, hi = R[k][j]
        ax.plot([lo, hi], [i + dy] * 2, color=c, lw=1.4); ax.plot(s, i + dy, mk, color=c, ms=4.5, label=lb if i == 0 else None)
ax.axvline(0, color=INK, lw=.8); ax.axhline(2.5, color=SEC, lw=.5, ls=":")
ax.set_yticks(range(len(nom)), [t for _, t in nom]); ax.invert_yaxis(); grid(ax, "x")
ax.set_xlabel("Skill score (above 0: better than the constant guess)"); ax.legend(loc="lower center", bbox_to_anchor=(.4, 1), ncol=2)
save(f, 3)

# 4. Har bemor: usul xatosi va taxmin xatosi
f, axs = plt.subplots(1, 3, figsize=(7.1, 2.6), sharex=True, sharey=True)
for ax, nm in zip(axs, ("CSI", "CIR", "RSS")):
    P = np.array([[e.mean() for e in err(d, nm)] for d in DAYS if nm in Z[d]])
    ax.fill_between([0, 8], [0, 8], color="#f3f3f3", lw=0); ax.plot([0, 8], [0, 8], color=SEC, lw=.8)
    ax.plot(P[:, 1], P[:, 0], KO[nm][3], color=KO[nm][1], ms=5, mec="white", mew=.6)
    ax.set_title(f"{KO[nm][0]}: better in {(P[:, 0] < P[:, 1]).sum()} of {len(P)}", fontsize=8, color=INK)
    ax.set(xlim=(0, 8), ylim=(0, 8), aspect="equal", xlabel="MAE of the constant guess"); grid(ax, "both")
    dist = [abs(med[d] - b2[d]) for d in DAYS if nm in Z[d]]; s = 1 - P[:, 0] / P[:, 1]
    far = np.array(dist) >= np.median(dist)
    print(f"4-rasm {nm}: mediana masofasi katta bemorlar ustunligi {1 - P[far, 0].mean() / P[far, 1].mean():+.2f}, kichik {1 - P[~far, 0].mean() / P[~far, 1].mean():+.2f} (chegara {np.median(dist):.2f})")
axs[0].set_ylabel("MAE of the radio method"); axs[0].text(7.8, .3, "radio better", ha="right", color=SEC)
save(f, 4)

# 5. Tutish ulushi modeli
f, ax = plt.subplots(figsize=(3.5, 2.9)); p = np.linspace(0, 1, 50)
M = {"CSI": (4.62, .34, 2.63, 3.22), "CIR": (4.58, .38, 2.86, 3.25), "RSS": (4.88, .32, 2.86, 3.21), "CSI_v2": (4.49, .43, 2.35, 3.22)}
I, E = np.mean([v[0] for v in M.values()]), np.mean([v[1] for v in M.values()]); ps = (I - 3.22) / (I - E)
ax.plot(100 * p, p * E + (1 - p) * I, color=INK, lw=1.4); ax.axhline(3.22, color="#dc3c3d", lw=1.2, ls="--")
ax.text(99, 3.28, "constant guess (B2)", ha="right", color=SEC); ax.plot([100 * ps] * 2, [0, 3.22], color=SEC, lw=.8, ls=":")
ax.text(100 * ps + 2, .12, f"break-even {100 * ps:.0f}%", ha="left", color=SEC)
for nm, (i, e, m, _) in M.items():
    ax.plot(100 * (i - m) / (i - e), m, KO[nm][3], color=KO[nm][1], ms=6, mec="white", mew=.6, label=KO[nm][0])
ax.set(xlabel="Windows in which the method locks (%)", ylabel="MAE (breaths/min)", xlim=(0, 100), ylim=(0, 5)); grid(ax); ax.legend(loc="lower left", bbox_to_anchor=(0, .05), handletextpad=.2)
save(f, 5)
print(f"5-rasm: umumiy E_ind {I:.2f}, e_lock {E:.2f}, zarur ulush {ps:.0%}")

# 6. Qamrov va xato
f, ax = plt.subplots(figsize=(3.5, 2.9)); cov = np.arange(1, .049, -.05)
for nm in ("CSI", "CIR", "RSS", "CSI_v2"):
    a = []
    for c in cov:
        r = []
        for d in DAYS:
            if nm in Z[d]:
                u = use(d, nm); q = Z[d][nm + "_c"]; v = u & (q >= np.quantile(q[u], 1 - c)); r.append(np.abs(Z[d][nm] - Z[d]["psd"])[v].mean())
        a.append(np.mean(r))
    ax.plot(100 * cov, a, color=KO[nm][1], ls=KO[nm][2], lw=1.6, label=KO[nm][0])
ax.axhline(3.22, color=INK, lw=1); ax.text(6, 3.27, "constant guess (B2), all windows", color=SEC)
ax.set(xlabel="Windows kept, most confident first (%)", ylabel="MAE of the kept windows (breaths/min)", xlim=(5, 100), ylim=(0, 3.6)); grid(ax); ax.legend(loc="lower right")
save(f, 6)

print("\n<1 marta/daq ulushi (barcha oynalar birga):")
for nm in KO:
    e = np.concatenate([err(d, nm)[0] for d in DAYS if nm in Z[d]]); b = np.concatenate([err(d, nm)[1] for d in DAYS if nm in Z[d]])
    s = np.concatenate([(Z[d][nm] - Z[d]["psd"])[use(d, nm)] for d in DAYS if nm in Z[d]])
    print(f"  {nm:7s} <1: {(e < 1).mean():.0%} (B2 {(b < 1).mean():.0%}); B2 mediana xatosi {np.median(b):.2f}, <2 {(b < 2).mean():.0%}, 95% {np.percentile(b, 95):.2f}; siljish {s.mean():+.2f}")
bmi = [40.9, 40.9, 32.7, 26.7, 49.3, 28.4, 25.0, 35.8, 28.9, 31.6, 28.1, 39.2, 48.9, 37.5, 28.8, 29.1, 54.1]
yosh = [60, 52, 67, 77, 43, 39, 89, 65, 76, 54, 55, 73, 35, 66, 63, 70, 33]
print(f"yosh mediana {np.median(yosh)} ({min(yosh)}-{max(yosh)}), BMI {np.median(bmi)} ({min(bmi)}-{max(bmi)}); soat {sum(z['ok'].sum() for z in Z.values()) * 5 / 3600:.0f}")
print("RSS qamrovi bemor bo'yicha:", " ".join(f"{use(d, 'RSS').sum() / Z[d]['ok'].sum():.0%}" for d in DAYS))
print("yaroqli etalon oynalari:", f"{np.mean([z['ok'].mean() for z in Z.values()]):.1%}")
