"""Yakuniy tahlil. 1) har tun uchun baholar (kesh/baho_XX.npz); 2) bemorlar bo'yicha natija.

  python asosiy.py baho 2 3 4 ...     baholarni hisoblash (xom fayllar kerak)
  python asosiy.py natija 2 3 4 ...   jadval, ishonch oraliqlari, nazorat sinovlari
"""
import sys
import time

import numpy as np

import nafas as N

sys.stdout.reconfigure(encoding="utf-8")
USUL = {"CSI": (N.rr_csi, dict(select=True)), "CSI_tanlashsiz": (N.rr_csi, dict(select=False)),
        "CSI_v2": (N.rr_csi_v2, {}), "CIR": (N.rr_cir, dict(select=True)),
        "CIR_tanlashsiz": (N.rr_cir, dict(select=False)), "RSS": (N.rr_rss, dict(select=True)),
        "RSS_tanlashsiz": (N.rr_rss, dict(select=False))}
B = 10000


def baho(d):
    out = N.KESH / f"baho_{d:02d}.npz"
    if out.exists():
        print(f"day{d:02d}: tayyor"); return
    c0 = time.time()
    tp, _ = N.load_simple(d, "poly", 5)
    off, on = N.lights(d, tp[0])
    t0, t1 = max(off or tp[0], tp[0]), min(on or tp[-1], tp[-1])
    tc, psd, ibi, ok = N.rr_truth(d, t0, t1)
    r = dict(tc=tc, psd=psd, ibi=ibi, ok=ok, chiroq=np.array([off or np.nan, on or np.nan]))
    for nm, (fn, kw) in USUL.items():
        try:
            t, f, g, c = fn(d, t0, t1, **kw)
        except FileNotFoundError as e:
            print(f"  day{d:02d} {nm}: fayl yo'q ({e})"); continue
        j = np.clip(np.searchsorted(t, tc - 2.5), 0, len(t) - 1)
        u = g[j] & (np.abs(t[j] - tc) < 2.6)
        r[nm], r[nm + "_c"] = np.where(u, f[j], np.nan), np.where(u, c[j], np.nan)
    np.savez(out, **r)
    for k in ("csi", "cir"):
        (N.KESH / f"{k}_{d:02d}.npz").unlink(missing_ok=True)       # joy tejash; xom fayl qoladi
    print(f"day{d:02d}: {len(tc)} oyna, etalon yaroqli {ok.mean():.0%}, {time.time() - c0:.0f} s", flush=True)


def natija(days):
    Z = {d: dict(np.load(N.KESH / f"baho_{d:02d}.npz")) for d in days}
    med = {d: np.nanmedian(z["psd"][z["ok"]]) for d, z in Z.items()}
    allr = np.concatenate([z["psd"][z["ok"]] for z in Z.values()])
    print(f"{len(days)} bemor, {len(allr)} oyna. Haqiqiy tezlik: o'rtacha {allr.mean():.2f}, SD {allr.std():.2f}, "
          f"5-95% {np.percentile(allr, 5):.1f}-{np.percentile(allr, 95):.1f}; bemor medianalari {min(med.values()):.1f}-{max(med.values()):.1f}")
    print("Bemor ichidagi SD (mediana):", round(float(np.median([np.nanstd(z['psd'][z['ok']]) for z in Z.values()])), 2))
    ag = [(np.abs(z["psd"] - z["ibi"])[z["ok"]] <= 2).mean() for z in Z.values()]
    print(f"Ikki etalon mosligi: {np.mean(ag):.0%} ({min(ag):.0%}-{max(ag):.0%})\n")
    rng = np.random.default_rng(20261210)

    def jadval(sarlavha, tanla):
        print("==", sarlavha)
        print(f"{'usul':16s}{'bemor':>6s}{'qamrov':>8s}{'mediana':>9s}{'95%':>7s}{'<2/daq':>8s}{'MAE':>7s}{'B1':>7s}{'B2':>7s}{'B3':>7s}"
              f"   ustunlik B2 ga [95% IO]      ustunlik B1 ga [95% IO]   yutgan bemor B1/B2/B3")
        for nm in USUL:
            P, E = [], []
            for d, z in Z.items():
                if nm not in z:
                    continue
                u0 = tanla(z); u = u0 & np.isfinite(z[nm]); y = z["psd"][u]
                if u.sum() < 100:
                    continue
                b2 = np.median([med[o] for o in days if o != d])
                e = np.abs(z[nm][u] - y); E.append(e)
                P.append([e.mean(), np.abs(15 - y).mean(), np.abs(b2 - y).mean(), np.abs(med[d] - y).mean(), u.sum() / u0.sum()])
            P, E = np.array(P), np.concatenate(E); n = len(P)
            k = rng.integers(0, n, (B, n)); m = P[k].mean(1)
            ci = lambda j: np.percentile(1 - m[:, 0] / m[:, j], [2.5, 97.5]); q = P.mean(0)
            s = lambda j: f"{1 - q[0] / q[j]:+.2f} [{ci(j)[0]:+.2f}; {ci(j)[1]:+.2f}]"
            print(f"{nm:16s}{n:6d}{q[4]:8.0%}{np.median(E):9.2f}{np.percentile(E, 95):7.2f}{(E < 2).mean():8.0%}{q[0]:7.2f}{q[1]:7.2f}{q[2]:7.2f}{q[3]:7.2f}"
                  f"   {s(2):28s}{s(1):28s}{(P[:, 0] < P[:, 1]).sum()}/{(P[:, 0] < P[:, 2]).sum()}/{(P[:, 0] < P[:, 3]).sum()}")
        print()

    jadval("Asosiy: etalon yaroqli barcha oynalar", lambda z: z["ok"])
    jadval("Ikki etalon mos oynalar", lambda z: z["ok"] & (np.abs(z["psd"] - z["ibi"]) <= 2))

    print("== Nazorat: signalda shu oyna haqida ma'lumot yo'q (bemorlar o'rtachasi, MAE)")
    for nm in ("CSI", "CIR", "RSS"):
        D = [d for d in days if nm in Z[d]]; a, b, c = [], [], []
        for i, d in enumerate(D):
            z = Z[d]; x, y, ok = z[nm], z["psd"], z["ok"]
            f = lambda v: np.nanmean(np.abs(v - y)[ok])
            a.append(f(x)); b.append(f(np.roll(x, 360)))
            o = Z[D[(i + 1) % len(D)]][nm]; v = np.full(len(x), np.nan); m = min(len(o), len(x)); v[:m] = o[:m]; c.append(f(v))
        print(f"  {nm}: haqiqiy {np.mean(a):.2f}, 30 daqiqa surilgan {np.mean(b):.2f}, boshqa bemor signali {np.mean(c):.2f}")

    print("\n== Bemor ichidagi korrelyatsiya (mediana, min-max)")
    for nm in USUL:
        r = [np.corrcoef(z[nm][u], z["psd"][u])[0, 1] for z in Z.values() if nm in z for u in [z["ok"] & np.isfinite(z[nm])]]
        print(f"  {nm:16s}{np.median(r):.2f} ({min(r):.2f}-{max(r):.2f})")

    print("\n== Ishonchsiz oynalarni tashlaganda: MAE (o'sha oynalarda B2 ning MAE)")
    for nm in ("CSI", "CSI_v2", "CIR", "RSS"):
        s = []
        for cov in (1, .9, .75, .5, .25):
            a, b = [], []
            for d, z in Z.items():
                if nm not in z:
                    continue
                u = z["ok"] & np.isfinite(z[nm]); c = z[nm + "_c"]
                v = u & (c >= np.quantile(c[u], 1 - cov)); b2 = np.median([med[o] for o in days if o != d])
                a.append(np.abs(z[nm] - z["psd"])[v].mean()); b.append(np.abs(b2 - z["psd"])[v].mean())
            s.append(f"{cov:.0%}: {np.mean(a):.2f} ({np.mean(b):.2f})")
        print(f"  {nm:8s}" + "   ".join(s))


if __name__ == "__main__":
    ish, days = sys.argv[1], [int(x) for x in sys.argv[2:]]
    if ish == "baho":
        for d in days:
            baho(d)
    else:
        natija(days)
