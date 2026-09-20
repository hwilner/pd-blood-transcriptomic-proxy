# PD Blood-Transcriptomic Proxy Classifier (Paper 3)

This independent research repository plans and tracks a blood-derived transcriptomic classifier that proxies the Paper 1 imaging/clinical subtypes — a cheap assignment tool for clinical use. It provides proxy-modeling utilities for transparent review and extension.

## Series position

This is **Paper 3** of the Parkinson's multimodal series (3 papers). **It builds on Paper 1** (`pd-multimodal-subtype-discovery` — subtype labels) **and Paper 2** (`pd-progression-prediction-stratification` — progression-relevant subtype validation), using AMP-PD's 8,500 RNA-seq samples to predict subtype membership from blood.

## Research plan

| Planned work | Expected outcome |
|---|---|
| Assemble paired blood RNA-seq + subtype labels (AMP-PD) | Versioned paired dataset. |
| Train proxy classifiers with leakage-safe splits | Blood-based subtype assignment performance. |
| Validate proxy subtypes against Paper 2 progression outcomes | Clinical-utility evidence. |
| Confound analysis (cell composition, batch, medication) | Robustness report. |

**Current status:** planning stage; blocked on Papers 1–2.

## What is included

| Path | Contents |
|---|---|
| `src/` | Proxy-classifier and deconvolution-adjustment utilities. |
| `tests/` | Synthetic tests. |
| `docs/` | Research status, methods scope, and contribution guidance. |

## Use and validation

```bash
python -m pytest -q
```

## Keywords

Parkinson's disease, blood transcriptomics, RNA-seq, biomarker proxy, AMP-PD, reproducible research.

## Documentation

- [Introduction for new readers](docs/INTRODUCTION.md)
- [Extended introduction (no background assumed)](docs/EXTENDED_INTRODUCTION.md)
- [Methods, decisions, and hygiene rules](docs/METHODS.md)
