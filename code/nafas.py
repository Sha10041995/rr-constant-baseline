"""Scopus-2: RF Respiration Monitoring Dataverse'ni o'qish va nafas tezligini baholash.

Asl usul: Hillyard va boshq., arXiv 1807.06767, 5-bo'lim.
Undan farqlarimiz (qo'lyozmada ham yoziladi):
  - CSI va poly bir tekis vaqt to'riga interpolyatsiya qilinadi (asl ishda aytilmagan);
  - filtrlar nol fazali (sosfiltfilt), asl ishda turi aytilmagan;
  - etalon: har kamar oynada normallanadi (asl ishda 4 datchik, birliklari haqida aytilmagan).
"""
import configparser
import datetime as dt
import re
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import median_filter
from scipy.signal import butter, find_peaks, resample, sosfiltfilt

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
KESH = HERE / "kesh"
FREQ = np.arange(0.1, 0.4 + 1e-9, 0.002)     # Hz, asl maqoladagi to'r
WIN, HOP = 30.0, 5.0                          # s


def day_dir(day):
    return DATA / f"day{day:02d}"


def find(day, pat):
    r = [p for p in day_dir(day).iterdir() if re.match(pat, p.name)]
    if not r:
        raise FileNotFoundError(f"day{day:02d}: {pat}")
    return r[0]


def offsets(day):
    c = configparser.ConfigParser()
    c.read(find(day, r".*ts_offsets?\.ini$"))
    return {s: float(c[s]["add_sec"]) for s in c.sections()}


def read_rows(path, ncol, cols=None, lines=20000):
    """Bo'shliq bilan ajratilgan katta faylni bo'lib o'qiydi; buzilgan qatorlar sanaladi va tashlanadi."""
    bad = 0
    with open(path, "rb") as f:
        while True:
            buf = [x for x in (f.readline() for _ in range(lines)) if x]
            if not buf:
                break
            a = None
            try:
                a = np.array(b" ".join(buf).split(), dtype=np.float64)
            except ValueError:
                pass
            if a is None or a.size != ncol * len(buf):
                rows = []
                for x in buf:
                    p = x.split()
                    try:
                        if len(p) != ncol:
                            raise ValueError
                        rows.append([float(v) for v in p])
                    except ValueError:
                        bad += 1
                a = np.array(rows, dtype=np.float64)
                if not a.size:
                    continue
            a = a.reshape(-1, ncol)
            yield a if cols is None else a[:, cols]
    if bad:
        print(f"  {path.name}: {bad} buzilgan qator tashlandi")


def load_csi(day):
    """t (poly soatiga moslangan), rate, dB magnituda (n, 456). Ustun: subcarrier-tx-rx, rx eng tez o'zgaradi."""
    c = KESH / f"csi_{day:02d}.npz"
    if c.exists():
        z = np.load(c)
        return z["t"], z["rate"], z["mag"]
    T, R, M = [], [], []
    for a in read_rows(find(day, r"^csi_"), 14 + 114 * 8 + 1, lines=4000):
        x = a[:, 14:14 + 912].reshape(len(a), 456, 2).astype(np.float32)
        p = np.hypot(x[..., 0], x[..., 1])
        p[p == 0] = np.nan
        M.append((10 * np.log10(p)).astype(np.float32))
        T.append(a[:, -1]); R.append(a[:, 2])
    t = np.concatenate(T) + offsets(day)["csi"]
    rate, mag = np.concatenate(R), np.concatenate(M)
    KESH.mkdir(exist_ok=True)
    np.savez(c, t=t, rate=rate, mag=mag)
    return t, rate, mag


def load_simple(day, kind, ncol):
    c = KESH / f"{kind}_{day:02d}.npz"
    if c.exists():
        z = np.load(c)
        return z["t"], z["x"]
    a = np.concatenate(list(read_rows(find(day, rf"^{kind}_"), ncol)))
    t, x = a[:, -1] + offsets(day)[kind], a[:, :-1].astype(np.float32)
    KESH.mkdir(exist_ok=True)
    np.savez(c, t=t, x=x)
    return t, x


def to_grid(t, x, fs, t0, t1, maxgap=1.0):
    """Bir tekis to'r; maxgap'dan uzun uzilishlar ok=False bo'ladi."""
    o = np.argsort(t, kind="stable"); t, x = t[o], x[o]
    g = np.arange(t0, t1, 1 / fs)
    out = np.empty((len(g), x.shape[1]), np.float32)
    for j in range(x.shape[1]):
        v = x[:, j]; m = np.isfinite(v)
        out[:, j] = np.interp(g, t[m], v[m]) if m.sum() > 10 else 0.0
    i = np.clip(np.searchsorted(t, g), 1, len(t) - 1)
    ok = (t[i] - t[i - 1] <= maxgap) & (g >= t[0]) & (g <= t[-1])
    return g, out, ok


def band(x, fs):
    lo = butter(5, 0.4, "low", fs=fs, output="sos")
    hi = butter(5, 0.1, "high", fs=fs, output="sos")
    return sosfiltfilt(hi, sosfiltfilt(lo, x, axis=0), axis=0).astype(np.float32)


class Psd:
    def __init__(self, fs, win=WIN):
        self.n = int(round(win * fs)); t = np.arange(self.n) / fs
        ph = 2 * np.pi * FREQ[:, None] * t[None]
        self.c, self.s = np.cos(ph).astype(np.float32), np.sin(ph).astype(np.float32)

    def __call__(self, w):
        w = w - w.mean(0)
        return (self.c @ w) ** 2 + (self.s @ w) ** 2     # (freq, stream)


def pick(q):
    """Yig'ma PSD'dan tezlik (marta/daq) va cho'qqi keskinligi (cho'qqi / band o'rtachasi)."""
    k = int(np.argmax(q))
    return 60 * FREQ[k], float(q[k] / (q.mean() + 1e-20))


def windows(g, fs, win=WIN, hop=HOP):
    n, h = int(round(win * fs)), int(round(hop * fs))
    return np.arange(0, len(g) - n + 1, h), n


def rr_truth(day, t0=None, t1=None, fs=25.0):
    """Ko'krak va qorin RIP: PSD cho'qqisi va nafas oralig'i. Qaytaradi: oyna markazi, psd, ibi, ok."""
    t, x = load_simple(day, "poly", 5)
    t0, t1 = t0 or t[0], t1 or t[-1]
    g, y, ok = to_grid(t, x[:, :2], fs, t0, t1)
    b = band(y, fs); P = Psd(fs); s, n = windows(g, fs)
    f1, f2, good = np.full(len(s), np.nan), np.full(len(s), np.nan), np.zeros(len(s), bool)
    for k, i in enumerate(s):
        w = b[i:i + n]; sd = w.std(0)
        good[k] = ok[i:i + n].all() and (sd > 1e-6).all()
        if not good[k]:
            continue
        w = w / sd
        f1[k] = 60 * FREQ[np.argmax(P(w).sum(1))]
        r = []
        for j in range(2):
            p, _ = find_peaks(w[:, j], distance=int(1.5 * fs), prominence=0.6)
            if len(p) >= 3:
                r.append(60 * fs / np.median(np.diff(p)))
        if r:
            f2[k] = np.mean(r)
    return g[s] + n / fs / 2, f1, f2, good


def rr_csi(day, t0, t1, select=True, fs=10.0):
    t, rate, mag = load_csi(day)
    m = (t > t0 - 60) & (t < t1 + 60)
    g, y, ok = to_grid(t[m], mag[m], fs, t0, t1)
    y = median_filter(y, size=(7, 1))
    b = band(y, fs); P = Psd(fs); s, n = windows(g, fs)
    f, good, last = np.full(len(s), np.nan), np.zeros(len(s), bool), 0
    conf = np.full(len(s), np.nan)
    for k, i in enumerate(s):
        good[k] = ok[i:i + n].all()
        p = P(b[i:i + n])
        if select:
            v = y[i:i + n].var(0); a, c = v[0::2], v[1::2]
            q = lambda z: np.array([z.min(), z.mean(), np.median(z), z.max()])
            d = (q(a) < q(c)).sum() - (q(a) > q(c)).sum()
            last = last if d == 0 else (0 if d > 0 else 1)
            p = p[:, last::2]
        f[k], conf[k] = pick(p.sum(1))
    return g[s] + n / fs / 2, f, good, conf


def rr_csi_v2(day, t0, t1, fs=10.0, win=60.0):
    """Bizning v2 ning MCS'siz qismi: 60 s oyna, eng keskin cho'qqili bitta oqim."""
    t, rate, mag = load_csi(day)
    m = (t > t0 - 60) & (t < t1 + 60)
    g, y, ok = to_grid(t[m], mag[m], fs, t0, t1)
    b = band(median_filter(y, size=(7, 1)), fs); P = Psd(fs, win); s, n = windows(g, fs, win)
    f, good, conf = np.full(len(s), np.nan), np.zeros(len(s), bool), np.full(len(s), np.nan)
    for k, i in enumerate(s):
        good[k] = ok[i:i + n].all()
        p = P(b[i:i + n])
        f[k], conf[k] = pick(p[:, np.argmax(p.max(0) / (p.mean(0) + 1e-20))])
    return g[s] + n / fs / 2, f, good, conf


def lights(day, t_first):
    """Lights Off / Lights On vaqtlari (poly soatida), scored.txt dan."""
    txt = find(day, r".*_scored\.txt$").read_text(encoding="latin-1")
    base = dt.datetime.fromtimestamp(t_first, dt.UTC) - dt.timedelta(hours=6)     # Yuta, yozgi vaqt
    out = {}
    for h, m, s, lab in re.findall(r"^\s*(\d\d):(\d\d):(\d\d)[^\n]*\t(Lights Off|Lights On)\s*$", txt, re.M):
        c = base.replace(hour=int(h), minute=int(m), second=int(s), microsecond=0)
        if int(h) < 12 <= base.hour:
            c += dt.timedelta(days=1)
        out.setdefault(lab, (c - base).total_seconds() + t_first)
    return out.get("Lights Off"), out.get("Lights On")


def rr_rss(day, t0, t1, select=True, fs=5.0):
    t, x = load_simple(day, "rss", 33)
    x = np.where(x > 0, np.nan, x)          # 127 = paket kelmagan (Zigbee belgisi), RSSI emas
    g, y, ok = to_grid(t, x, fs, t0, t1)
    b = band(y, fs); P = Psd(fs); s, n = windows(g, fs)
    f, good = np.full(len(s), np.nan), np.zeros(len(s), bool)
    conf = np.full(len(s), np.nan)
    for k, i in enumerate(s):
        good[k] = ok[i:i + n].all()
        p = P(b[i:i + n])
        if select:
            v = y[i:i + n].var(0); lo, hi = np.percentile(v, [25, 75])
            u = (v >= lo) & (v <= hi)
            p = p[:, u]
        f[k], conf[k] = pick(p.sum(1))
    return g[s] + n / fs / 2, f, good, conf


def load_cir(day, alpha=0.005, block=19, up=16, maxlag=24, keep=4):
    """UWB CIR fazasi: 16 barobar yuqori diskretlash, kechikish va fazani yuguruvchi etalonga moslash (asl ish, 5.1).

    alpha asl ishda aytilmagan; 0.005 taxminan 10 s xotira beradi, natijaga qarab tanlanmagan.
    Etalon CIR har o'lchovda emas, har blokda (1 s) yangilanadi. Oqimlar: 320 nuqtadan har to'rtinchisi (80 ta).
    """
    c = KESH / f"cir_{day:02d}.npz"
    if c.exists():
        z = np.load(c)
        return z["t"], z["ph"]
    a = np.concatenate(list(read_rows(find(day, r"^cir_"), 42)))
    t = a[:, -1] + offsets(day)["cir"]
    o = np.argsort(t, kind="stable"); t, a = t[o], a[o]
    raw = (a[:, 0:40:2] + 1j * a[:, 1:40:2]).astype(np.complex64)
    n = 20 * up; ph = np.empty((len(raw), n // keep), np.float32)
    lag = np.arange(-maxlag, maxlag + 1); idx = np.arange(n)
    ref = None; w = 1 - (1 - alpha) ** block
    for i in range(0, len(raw), block):
        x = resample(raw[i:i + block], n, axis=1)
        if ref is None:
            ref = x[0].copy()
        m = np.abs(x); r = np.abs(ref)
        cc = np.fft.irfft(np.fft.rfft(m, 2 * n, axis=1) * np.conj(np.fft.rfft(r, 2 * n)), axis=1)
        L = lag[np.argmax(cc[:, lag], axis=1)]                    # x ref'dan L nuqtaga kechikkan
        j = idx[None] + L[:, None]; ins = (j >= 0) & (j < n)
        z = np.where(ins, np.take_along_axis(x, np.clip(j, 0, n - 1), axis=1), 0)
        z = z * np.exp(1j * np.angle((ref[None] * np.conj(z)).sum(1)))[:, None]
        ph[i:i + block] = np.angle(z[:, ::keep])
        ref = (1 - w) * ref + w * z.mean(0)
    KESH.mkdir(exist_ok=True)
    np.savez(c, t=t, ph=ph)
    return t, ph


def rr_cir(day, t0, t1, select=True, fs=18.0):
    t, x = load_cir(day)
    m = (t > t0 - 60) & (t < t1 + 60)
    g, y, ok = to_grid(t[m], x[m], fs, t0, t1)
    b = band(y, fs); P = Psd(fs); s, n = windows(g, fs)
    f, good = np.full(len(s), np.nan), np.zeros(len(s), bool)
    conf = np.full(len(s), np.nan)
    for k, i in enumerate(s):
        good[k] = ok[i:i + n].all()
        p = P(b[i:i + n])
        if select:
            v = y[i:i + n].var(0)
            p = p[:, v <= np.median(v)]
        f[k], conf[k] = pick(p.sum(1))
    return g[s] + n / fs / 2, f, good, conf


def summary(name, est, ref, use):
    e = np.abs(est - ref)[use & np.isfinite(est) & np.isfinite(ref)]
    return (f"{name:26s} n={len(e):5d}  MAE {e.mean():5.2f}  mediana {np.median(e):5.2f}  "
            f"95% {np.percentile(e, 95):5.2f}  <1: {100 * (e < 1).mean():4.0f}%  <2: {100 * (e < 2).mean():4.0f}%")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for d in map(int, sys.argv[1:] or ["0"]):
        tc, psd, ibi, ok = rr_truth(d)
        agree = ok & (np.abs(psd - ibi) <= 2)
        print(f"== day{d:02d}: etalon {len(tc)} oyna, yaroqli {ok.mean():.0%}, ikki etalon mos {agree.sum() / max(ok.sum(), 1):.0%}")
        print(f"   haqiqiy tezlik (PSD): mediana {np.nanmedian(psd[ok]):.1f}, o'rtacha {np.nanmean(psd[ok]):.1f}, "
              f"SD {np.nanstd(psd[ok]):.1f}, 5-95%: {np.nanpercentile(psd[ok], 5):.1f}-{np.nanpercentile(psd[ok], 95):.1f}")
