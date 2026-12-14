# Do radio-based respiratory rate estimators beat a constant guess?

Code, window-level estimates and analysis plan for the paper

> S. Abdukarimov, "Do radio-based respiratory rate estimators beat a constant guess? A re-evaluation of
> Wi-Fi, ultra-wideband and signal-strength sensing against overnight polysomnography" (submitted).

The recordings are **not** included. They are public (CC0) in the
[RF Respiration Monitoring Dataverse](https://dataverse.harvard.edu/dataverse/rf_respiration_monitoring)
(Hillyard et al., MobiCom 2018; first night: https://doi.org/10.7910/DVN/X7AYXQ).

## Contents

| Folder | What it holds |
| --- | --- |
| `estimates/` | One CSV per night: every 30 s window (hop 5 s) with the two reference rates and every radio estimate and its confidence. 19 nights, 12.8 MB. |
| `code/` | Analysis code. `nafas.py` and `asosiy.py` are the frozen primary analysis; the others are the development run, the exploratory analyses and the figures. |
| `results/` | Text output of the runs reported in the paper. |
| `plan/` | The analysis plan: an English summary and the original working notes (Uzbek). |

## Quick check without the raw data

```
python code/reproduce_main_table.py estimates
```

This needs only numpy and recomputes the primary table (skill against the leave-one-patient-out
constant, with patient-level bootstrap confidence intervals) from the CSV files. The output should match
`results/natija_17.txt`, first table, line by line.

## Full re-analysis from the raw recordings

Requires Python 3.11+, numpy and scipy, and about 42 GB of disk space.

1. Download the nights into `code/data/dayNN/` (for example with `code/yukla.ps1 -Kunlar 0,1,2,...`, which
   skips the sub-dB RSS files and checks MD5 sums), or by hand from the Dataverse.
2. `cd code`
3. `python asosiy.py baho 0 1 2 3 4 5 6 7 8 9 10 11 12 14 15 16 17 18 19` (window estimates, cached in `code/kesh/`)
4. `python asosiy.py natija 2 3 4 5 6 7 8 9 10 11 12 14 15 16 17 18 19 > natija_17.txt` (primary results)
5. `python qoshimcha.py` (exploratory analyses, needs the scored sleep files in `code/data/`);
   `python rasmlar.py` (figures, reads `natija_17.txt` from step 4 and writes `code/qolyozma/Figure_N.pdf`)
6. `python export_estimates.py kesh ../estimates` writes the CSV files in this repository.

The primary analysis was frozen after the two development nights (0 and 1) and before the other
17 nights were processed. SHA-256 of the frozen files, as recorded in the plan:

```
nafas.py   4621A0BFDD1F0D900C142EF2516A1A180DD1848AB91DB59EE71D3FE1D797A3A8
asosiy.py  29BB68E4270EE16B61DE157C67CC8132DC163A48499F9636781E8B2A39414117
```

## Columns of `estimates/night_NN.csv`

All rates are in breaths/min. An empty cell means there was no valid estimate for that window.

| Column | Meaning |
| --- | --- |
| `window_centre_unix_s` | Window centre, Unix time on the polysomnography clock |
| `ref_valid` | 1 if the reference window was complete and usable |
| `ref_rate_psd` | Reference rate: peak of the summed PSD of the chest and abdomen RIP belts (primary reference) |
| `ref_rate_interval` | Reference rate: median breath interval of the RIP belts (sensitivity reference) |
| `csi`, `uwb_cir`, `rss` | The three published estimators with stream selection (primary methods) |
| `*_no_selection` | The same estimators without stream selection |
| `csi60` | Secondary method: 60 s window, single CSI stream with the sharpest peak |
| `*_confidence` | Peak-to-mean ratio of the final PSD |

Only windows between lights off and lights on are included. Night 13 has no polysomnography and night 10 has no
UWB recording.

## Names in the code

The code comments and some identifiers are in Uzbek. The main ones:
`nafas` = breathing, `asosiy` = main, `qoshimcha` = additional (exploratory), `rasmlar` = figures,
`baho` = estimate, `natija` = result, `etalon` = reference, `kesh` = cache, `tanlashsiz` = without selection,
`chiroq` = lights (off/on times), `ustunlik` = skill, `bemor` = patient, `oyna` = window, `tun` = night.

## Licence

Code: MIT (see `LICENSE`). Estimates and results: CC BY 4.0. Please also cite the dataset as requested
by its authors.
