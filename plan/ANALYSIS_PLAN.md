# Analysis plan (English summary)

The plan was written on 2026-12-10 as dated working notes in Uzbek (`REJA_original_uz.md`, kept unchanged;
it also contains later dated sections with results and journal notes). This file is a faithful English
summary of the parts written **before** the data they govern were analysed. It is not a registered protocol:
there is no third-party timestamp, only the dated notes and the file hashes below.

## Question

During sleep the respiratory rate varies within a narrow range, so a constant guess may already have a
small error. How much better than such a guess are the published Wi-Fi CSI, UWB CIR and RSS estimators?

## Data

RF Respiration Monitoring Dataverse (Hillyard et al.), 20 nights, CC0. Night 13 has no polysomnography
(19 patients with a reference); night 10 has no UWB CIR. Timestamps are aligned with `add_sec` from
`ts_offsets.ini`.

## Split

Nights 0 and 1: development only (code checks and replication of the original medians).
Primary analysis: the other 17 patients (16 for UWB). Supplementary: all 19.

## Methods (pre-specified)

1. The original PSD-peak estimators (30 s window, 0.1–0.4 Hz, estimate every 5 s), with and without stream
   selection, for CSI, UWB CIR and RSS.
2. CSI-60: 60 s window, single CSI stream with the highest peak-to-mean ratio (taken from our separate
   ESP32 work, without its MCS-dependent step).

## Baselines

- B1: constant 15 breaths/min (middle of the band, no data needed).
- B2: median rate of the other patients (leave-one-patient-out). **Primary comparator.**
- B3: the patient's own median. Uses the reference, so it is reported only as an upper bound.

## Outcomes

- Primary: skill = 1 − MAE(method) / MAE(B2), averaged over patients, for CSI, UWB CIR and RSS with stream
  selection; 95% CI by patient-level bootstrap (10 000 resamples).
- Secondary: median and 95th-percentile error, share within 2 breaths/min, within-patient correlation,
  error–coverage curve when low-confidence windows are discarded.
- Reference: PSD peak of the RIP belts (primary) and breath interval (sensitivity). Windows where the two
  differ by more than 2 breaths/min are reported separately.

## Controls

- Shifted signal: the radio estimate shifted by 30 min within the same patient.
- Swapped patient: the radio estimate of another patient against this patient's reference.

## Decision rule after the development nights

If the CSI median error did not replicate the original order (median above 1.5 breaths/min), look for code
errors first. Whatever the result, it is reported as it comes out.

## Freeze

Before the remaining 17 nights were processed, the primary analysis was frozen in `asosiy.py` and `nafas.py`:

```
nafas.py   4621A0BFDD1F0D900C142EF2516A1A180DD1848AB91DB59EE71D3FE1D797A3A8
asosiy.py  29BB68E4270EE16B61DE157C67CC8132DC163A48499F9636781E8B2A39414117
```

## Exploratory analyses (rules written after the primary result, before these were computed)

- E1: error by sleep stage and during scored respiratory events.
- E2: two-state error model (locked vs uninformative windows) and the share of locked windows needed to equal B2.
- E3: confidence gating — replace low-confidence estimates by B2, or by the patient's own earlier confident
  estimates; the threshold is chosen on the other patients.

These are labelled "exploratory, not pre-specified" in the paper. Code: `code/qoshimcha.py`.
