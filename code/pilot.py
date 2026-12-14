"""2 tunlik sinov: asl natijani takrorlash va oddiy taxminlar bilan solishtirish. Faqat kodni sozlash uchun."""
import sys
import time

import numpy as np

import nafas as N

sys.stdout.reconfigure(encoding="utf-8")
days = [int(a) for a in sys.argv[1:]] or [0, 1]


R = {}
for d in days:
    tp, _ = N.load_simple(d, "poly", 5)
    off, on = N.lights(d, tp[0])
    t0, t1 = off or tp[0], on or tp[-1]
    print(f"\n== day{d:02d}: poly {(tp[-1] - tp[0]) / 3600:.2f} soat, chiroq o'chiq {(t1 - t0) / 3600:.2f} soat", flush=True)
    c0 = time.time()
    tc, psd, ibi, ok = N.rr_truth(d, t0, t1)
    agree = ok & (np.abs(psd - ibi) <= 2)
    q = np.nanpercentile(psd[ok], [5, 25, 50, 75, 95])
    print(f"   etalon: {len(tc)} oyna, yaroqli {ok.mean():.0%}, PSD va IBI mos {agree.sum() / ok.sum():.0%}")
    print(f"   haqiqiy tezlik 5/25/50/75/95%: {np.round(q, 1)}, SD {np.nanstd(psd[ok]):.2f}")
    r = dict(tc=tc, psd=psd, ibi=ibi, ok=ok, agree=agree, est={})
    for nm, fn, kw in (("CSI tanlash bilan", N.rr_csi, dict(select=True)), ("CSI tanlashsiz", N.rr_csi, dict(select=False)),
                       ("CIR tanlash bilan", N.rr_cir, dict(select=True)), ("CIR tanlashsiz", N.rr_cir, dict(select=False)),
                       ("RSS tanlash bilan", N.rr_rss, dict(select=True)), ("RSS tanlashsiz", N.rr_rss, dict(select=False))):
        t, f, g, _ = fn(d, t0, t1, **kw)
        j = np.clip(np.searchsorted(t, tc), 0, len(t) - 1)
        e = np.where(g[j] & (np.abs(t[j] - tc) < 2.6), f[j], np.nan)
        r["est"][nm] = e
        print(f"   {nm}: yaroqli oyna {np.isfinite(e).mean():.0%} ({time.time() - c0:.0f} s)", flush=True)
    R[d] = r

print("\n===== Natija (etalon: RIP PSD) =====")
for d in days:
    r = R[d]; others = [x for x in days if x != d]
    print(f"\n-- day{d:02d}, barcha yaroqli oynalar")
    c = lambda v: np.full(len(r["psd"]), float(v))
    rows = [(k, v) for k, v in r["est"].items()] + [("B1 doimiy 15", c(15))]
    if others:
        rows.append(("B2 boshqa bemor medianasi", c(np.nanmedian(np.concatenate([R[o]["psd"][R[o]["ok"]] for o in others])))))
    rows.append(("B3 o'z medianasi (chegara)", c(np.nanmedian(r["psd"][r["ok"]]))))
    for nm, e in rows:
        print("  ", N.summary(nm, e, r["psd"], r["ok"]))
    print("   -- ikki etalon mos oynalar")
    for nm, e in rows:
        print("  ", N.summary(nm, e, r["psd"], r["agree"]))
    print("   -- nazorat (signalda shu oyna haqida ma'lumot yo'q)")
    x = r["est"]["CSI tanlash bilan"]
    print("  ", N.summary("CSI 30 daq surilgan", np.roll(x, 360), r["psd"], r["ok"]))
    for o in others:
        z = R[o]["est"]["CSI tanlash bilan"]; n = min(len(z), len(x))
        u = r["ok"].copy(); u[n:] = False
        e = np.full(len(x), np.nan); e[:n] = z[:n]
        print("  ", N.summary(f"CSI day{o:02d} bemoridan", e, r["psd"], u))
    m = r["ok"] & np.isfinite(x)
    print(f"   CSI va etalon korrelyatsiyasi: {np.corrcoef(x[m], r['psd'][m])[0, 1]:.2f}")
np.savez(N.KESH / "pilot.npz", **{f"d{d}_{k}": v for d in days for k, v in
         {**{a: R[d][a] for a in ("tc", "psd", "ibi", "ok", "agree")}, **R[d]["est"]}.items()})
