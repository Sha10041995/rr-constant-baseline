"""Qo'shimcha (izlanish) tahlillar E1-E3. Qoidalar REJA.md da hisobdan oldin yozilgan.

  python qoshimcha.py            17 ta asosiy bemor
"""
import datetime as dt
import re
import sys
from bisect import insort

import numpy as np

import nafas as N

sys.stdout.reconfigure(encoding="utf-8")
DAYS = [d for d in range(2, 20) if d != 13]
USUL = ("CSI", "CSI_v2", "CIR", "RSS")
B = 10000
HODISA = ("Obstructive Hypopnea", "Obstructive Apnea", "Central Apnea", "Mixed Apnea", "RERA")


def izohlar(d, t_first):
    """scored.txt qatorlari: vaqt (poly vaqt o'qida), bosqich, davomiylik (s), nom."""
    add = N.offsets(d)["poly"]
    base = dt.datetime.fromtimestamp(t_first - add, dt.UTC) - dt.timedelta(hours=6)
    out = []
    for q in N.find(d, r".*_scored\.txt$").read_text(encoding="latin-1").splitlines():
        p = [x.strip() for x in q.split("\t")]
        if not re.match(r"^\d\d:\d\d:\d\d", p[0]) or len(p) < 5:
            continue
        h, m, s = map(int, p[0][:8].split(":"))
        c = base.replace(hour=h, minute=m, second=s, microsecond=0)
        if h < 12 <= base.hour:
            c += dt.timedelta(days=1)
        dur = 0.0
        if p[3]:
            mm, ss = p[3].split(":"); dur = 60 * int(mm) + float(ss)
        out.append(((c - base).total_seconds() + t_first, p[2], dur, p[4]))
    return out


def belgilar(d, tc):
    tp, _ = N.load_simple(d, "poly", 5)
    iz = izohlar(d, tp[0])
    s = sorted([(t, b) for t, b, _, _ in iz if b in ("W", "N1", "N2", "N3", "R")])
    ts = np.array([x[0] for x in s]); bs = np.array([x[1] for x in s])
    j = np.clip(np.searchsorted(ts, tc), 1, len(ts) - 1)
    ok = (bs[j - 1] == bs[j]) & (ts[j] - ts[j - 1] <= 300) & (ts[j - 1] <= tc) & (ts[j] >= tc)
    st = np.where(ok, bs[j], "?")
    ev = np.zeros(len(tc), bool); n = 0
    for t, b, u, nom in iz:
        if nom in HODISA:
            n += 1
            ev |= (tc + 15 > t) & (tc - 15 < t + u)
    return st, ev, n


def boot(P, rng):
    """P: bemor x (usul, taxmin). 1 - nisbat va 95% IO."""
    P = np.asarray(P); m = P[rng.integers(0, len(P), (B, len(P)))].mean(1)
    lo, hi = np.percentile(1 - m[:, 0] / m[:, 1], [2.5, 97.5]); q = P.mean(0)
    return f"{1 - q[0] / q[1]:+.2f} [{lo:+.2f}; {hi:+.2f}]"


def main():
    Z = {d: dict(np.load(N.KESH / f"baho_{d:02d}.npz")) for d in DAYS}
    med = {d: np.nanmedian(z["psd"][z["ok"]]) for d, z in Z.items()}
    b2 = {d: np.median([med[o] for o in DAYS if o != d]) for d in DAYS}
    rng = np.random.default_rng(20261211)

    print("== E1. Uyqu bosqichi va nafas hodisalari (bemor bo'yicha MAE o'rtachasi; qavsda shu bemorlarda B2)")
    BL = {d: belgilar(d, z["tc"]) for d, z in Z.items()}
    st = np.concatenate([BL[d][0][Z[d]["ok"]] for d in DAYS]); ev = np.concatenate([BL[d][1][Z[d]["ok"]] for d in DAYS])
    print("oynalar ulushi:", {k: f"{(st == k).mean():.0%}" for k in ("W", "N1", "N2", "N3", "R", "?")}, f"hodisali {ev.mean():.0%}")
    guruh = {k: (lambda d, k=k: BL[d][0] == k) for k in ("W", "N1", "N2", "N3", "R")}
    guruh["hodisali"] = lambda d: BL[d][1]
    guruh["hodisasiz"] = lambda d: ~BL[d][1]
    print(f"{'guruh':12s}{'etalon mosligi':>16s}" + "".join(f"{nm:>28s}" for nm in USUL))
    for g, f in guruh.items():
        ag = [(np.abs(Z[d]["psd"] - Z[d]["ibi"]) <= 2)[Z[d]["ok"] & f(d)].mean() for d in DAYS if (Z[d]["ok"] & f(d)).sum() >= 60]
        s = ""
        for nm in USUL:
            P = []
            for d, z in Z.items():
                if nm in z:
                    u = z["ok"] & np.isfinite(z[nm]) & f(d)
                    if u.sum() >= 60:
                        P.append([np.abs(z[nm] - z["psd"])[u].mean(), np.abs(b2[d] - z["psd"])[u].mean()])
            q = np.mean(P, 0); s += f"{q[0]:6.2f} ({q[1]:.2f}) {1 - q[0] / q[1]:+.2f} n={len(P):<3d}".rjust(28)
        print(f"{g:12s}{np.mean(ag):16.0%}{s}")

    print("\n== E2. Tutish ulushi modeli")
    print(f"{'usul':8s}{'E_ind':>7s}{'e_lock':>8s}{'p':>6s}{'p*':>6s}{'<2 kutilgan':>13s}{'<2 haqiqiy':>12s}")
    for nm in USUL:
        D = [d for d in DAYS if nm in Z[d]]; ind, ind2, mae, l2, el, bb = [], [], [], [], [], []
        for i, d in enumerate(D):
            z = Z[d]; u = z["ok"] & np.isfinite(z[nm]); e = np.abs(z[nm] - z["psd"])
            o = Z[D[(i + 1) % len(D)]][nm]; v = np.full(len(e), np.nan); m = min(len(o), len(v)); v[:m] = o[:m]
            w = z["ok"] & np.isfinite(v); ei = np.abs(v - z["psd"])[w]
            ind.append(ei.mean()); ind2.append((ei < 2).mean()); mae.append(e[u].mean()); l2.append((e[u] < 2).mean())
            el.append(e[u][e[u] < 2].mean()); bb.append(np.abs(b2[d] - z["psd"])[u].mean())
        I, I2, M, L2, E, BB = map(np.mean, (ind, ind2, mae, l2, el, bb))
        p = (I - M) / (I - E); ps = (I - BB) / (I - E)
        print(f"{nm:8s}{I:7.2f}{E:8.2f}{p:6.0%}{ps:6.0%}{p + (1 - p) * I2:13.0%}{L2:12.0%}")

    print("\n== E3. Ishonch bilan almashtirish (chegara boshqa bemorlarda tanlangan)")
    print(f"{'usul':8s}{'MAE':>6s}{'radio ulushi':>14s}  {'ustunlik B2 ga':26s}{'ustunlik radioning oziga':28s}{'ustunlik B3 ga':26s}B2/radio/B3 dan yaxshi bemor")
    saqla = {}
    for nm in USUL:
        D = [d for d in DAYS if nm in Z[d]]
        U = {d: Z[d]["ok"] & np.isfinite(Z[d][nm]) for d in D}
        grid = np.quantile(np.concatenate([Z[d][nm + "_c"][U[d]] for d in D]), np.arange(0, 0.951, 0.05))

        def chiqish(d, th, tur):
            u = U[d]; x, c = Z[d][nm][u], Z[d][nm + "_c"][u]; k = c >= th
            if tur == "a":
                f = np.full(len(x), b2[d])
            else:
                f = np.full(len(x), b2[d]); h = []
                for i in range(len(x)):
                    if len(h) >= 60:
                        n = len(h); f[i] = (h[(n - 1) // 2] + h[n // 2]) / 2      # h tartiblangan
                    if k[i]:
                        insort(h, x[i])
            return np.where(k, x, f), k.mean()

        for tur in "ab":
            M = np.array([[np.abs(chiqish(d, th, tur)[0] - Z[d]["psd"][U[d]]).mean() for th in grid] for d in D])
            P = []; ul = []
            for i, d in enumerate(D):
                th = int(np.argmin(np.delete(M, i, 0).mean(0))); y = Z[d]["psd"][U[d]]
                ul.append(chiqish(d, grid[th], tur)[1])
                P.append([M[i, th], np.abs(b2[d] - y).mean(), np.abs(Z[d][nm][U[d]] - y).mean(), np.abs(med[d] - y).mean()])
            P = np.array(P); saqla[f"{nm}_{tur}"] = P
            print(f"{nm + ' ' + tur:8s}{P[:, 0].mean():6.2f}{np.mean(ul):14.0%}  " + "".join(f"{boot(P[:, [0, j]], rng):28s}" for j in (1, 2, 3))
                  + "/".join(str((P[:, 0] < P[:, j]).sum()) for j in (1, 2, 3)) + f" ({len(D)})")
    np.savez(N.KESH / "qoshimcha.npz", **saqla)

    print("\n== Bemorlar va hodisalar soni (lights off-on)")
    for d in DAYS:
        z = Z[d]; a = np.abs(z["psd"] - z["ibi"])[z["ok"]] <= 2
        r = {nm: np.nanmean(np.abs(z[nm] - z["psd"])[z["ok"]]) for nm in USUL if nm in z}
        print(f"  day{d:02d}: oyna {z['ok'].sum()}, mediana {med[d]:.1f}, etalon mos {a.mean():.0%}, hodisa {BL[d][2]}, B2 {np.abs(b2[d] - z['psd'])[z['ok']].mean():.2f}  "
              + "  ".join(f"{k} {v:.2f}" for k, v in r.items()))


if __name__ == "__main__":
    main()
