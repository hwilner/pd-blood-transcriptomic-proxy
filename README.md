# PD Blood-Transcriptomic Proxy Classifier

This independent research repository plans and tracks a blood-derived transcriptomic classifier that proxies the imaging/clinical subtypes defined in `pd-multimodal-subtype-discovery` — a cheap assignment tool for clinical use. It provides proxy-modeling utilities for transparent review and extension. It builds on `pd-multimodal-subtype-discovery` (subtype labels) and `pd-progression-prediction-stratification` (progression-relevant subtype validation), using AMP-PD whole-blood RNA-seq to predict subtype membership from blood. The cohort size this repository can cite is the PPMI cohort of that resource — 4,871 longitudinal samples from 1,570 participants ([7](docs/INTRODUCTION.md#references)); the inventory of the remaining cohorts is pre-registered in the results document and is still empty.

## Introduction

Parkinson's disease subtyping currently depends on multimodal imaging and deep clinical phenotyping — expensive and available only in specialist cohorts. A blood-based transcriptomic proxy — a classifier that predicts a participant's multimodal subtype from a routine blood RNA-seq sample — would make subtype assignment cheap enough for clinical-trial stratification and routine care. This repository plans, pre-registers, and tracks the development and validation of that proxy on AMP-PD blood RNA-seq. Agreement with gold-standard subtypes is measured by Cohen's kappa (pre-registered success criterion κ ≥ 0.6 on a held-out cohort), and clinical utility is tested by passing proxy assignments through the progression-stratification framework of `pd-progression-prediction-stratification`. A negative result is reported with the same rigor as a positive one.

## Extended introduction

A full introduction assuming no background — why blood, why transcriptomics, why proxy the multimodal subtypes rather than re-derive subtypes from blood, and how this repository relates to the companion repositories — is in [docs/EXTENDED_INTRODUCTION.md](docs/EXTENDED_INTRODUCTION.md). A shorter orientation for new readers is in [docs/INTRODUCTION.md](docs/INTRODUCTION.md).

## Materials and methods

Full methods, analytical decisions with rationale (classifier selection under p ≫ n, fold-internal batch correction, the pre-registered κ ≥ 0.6 agreement threshold, GSEA-vs-ORA corroboration guardrails, cell-composition deconvolution adjustment), the parametric/non-parametric decision guide, and the hygiene rules (cohort-held-out validation as gold standard, participant-level splitting, all preprocessing inside the fold, pre-registration before data access) are documented in [docs/METHODS.md](docs/METHODS.md). All decisions were committed before AMP-PD Tier 2 access.

## Results

**Current status: planning and pre-registration stage.** No real RNA-seq analysis has been run; AMP-PD Tier 2 data are blocked on the data-use agreement and on the `pd-multimodal-subtype-discovery` subtype release (issue #4). All results tables and figures are pre-registered with captions and acceptance criteria in [docs/RESULTS.md](docs/RESULTS.md), each linked to the issue(s) that authorize filling it in.

**Repository status as of 2026-11-09.**

| Component | Status | Tracking |
|---|---|---|
| Introduction / extended introduction / methods docs | Complete | — |
| Pre-registered results skeleton (`docs/RESULTS.md`) | Complete | — |
| Blood RNA-seq QC + batch correction | Blocked on Tier 2 DUA + companion subtype release | #4 → #6 → #19, #15 |
| Transcriptomic subtype classifier | Pre-registered; blocked on #4 | #3 → #9 → #16 → #20 → #21 |
| Progression-proxy validation | Blocked on classifier + companion progression models | #5 → #8 → #17, #13 |
| Pathway interpretation | Blocked on classifier | #1 → #10 → #18, #14 |
| Writeup, release, manuscript | Blocked on results | #2 → #7 → #11, #12, #22 |
| Test suite | Planned — arrives with first code (#6/#16) | deferred |

## Research plan

Atomic subtasks are tracked as GitHub issues with dependency notes (5 umbrella issues, 17 atomic children). Everything is gated on the Tier 2 DUA and the companion subtype release (issue #4).

| Issue | Task | Depends on |
|---|---|---|
| #4 | Blood RNA-seq QC and batch correction (umbrella) | External: Tier 2 DUA + companion subtype release |
| #6 | RNA-seq QC and normalization pipeline | #4 (external gate) |
| #19 | Expression batch correction and diagnostics | #6 |
| #15 | RNA-seq × subtype overlap table | #6 + companion subtype release |
| #3 | Transcriptomic subtype classifier (umbrella) | #4 |
| #9 | Pre-register classifier evaluation protocol | #4 |
| #16 | Baseline transcriptomic classifier with nested CV | #9 |
| #20 | Full nested-CV benchmark across model classes | #16 |
| #21 | Cohort-held-out generalization test | #20 |
| #5 | Progression stratification with proxy (umbrella) | #3 + companion progression models |
| #8 | Proxy vs multimodal stratification comparison | #3 + companion-repo progression models |
| #17 | Proxy vs multimodal head-to-head performance table | #8 |
| #13 | Limits-of-proxy analysis | #8 |
| #1 | Pathway interpretation of proxy signature (umbrella) | #3 |
| #10 | GSEA/module scoring per subtype | #3 |
| #18 | Cross-cohort pathway replication | #10 |
| #14 | Pathway interpretation report | #10 |
| #2 | Results writeup and proxy release (umbrella) | #5 + #1 |
| #7 | Figure and table scripts | #5 + #1 |
| #11 | Reproducibility re-run and proxy release | #7 |
| #12 | Manuscript draft | #7 |
| #22 | PD project-level summary in project README | #7 |

## What is included

| Path | Contents |
|---|---|
| `docs/` | Introduction, extended introduction, methods and hygiene rules, pre-registered results skeleton, concept figure. |
| `tools/` | Repository checks, the concept-figure renderer, and the mutation harness that proves those checks can fail. |
| `src/` | **Planned, not yet committed:** RNA-seq QC/normalization pipeline (#6), proxy-classifier and deconvolution-adjustment utilities (#16). |
| `tests/` | **Planned, not yet committed:** synthetic unit tests arriving with the first code (#16), runnable via `python -m pytest -q`. |

## Use and validation

There is no analysis code in the current tree: `src/` and `tests/` are the implementation deliverables of issues #6 and #16, so there is no synthetic test suite for model behaviour to run. What *is* executable today is the repository's own documentation tooling, which checks the claims these documents make about themselves:

```bash
python tools/check_docs_consistency.py         # links, numbering, references, figure, cohort sizes, worked examples
python tools/render_concept_figure.py --check  # the tracked figure matches its renderer
python tools/check_guards.py                   # proves that each of those checks can fail
```

Continuous integration runs these checks on every push to `main`; the issue-map check is separated into its own job because it calls the GitHub API. When the first code lands with issue #6 or issue #16, the expected validation command for the analysis code will be:

```bash
python -m pytest -q
```

Until then, claims about model behaviour should be treated as planned work. Real-data analyses are deferred because they need AMP-PD Tier 2 access, the companion subtype release, and the downstream compute environment.

## Keywords

Parkinson's disease, blood transcriptomics, RNA-seq, biomarker proxy, AMP-PD, reproducible research.

## Documentation

- [Introduction for new readers](docs/INTRODUCTION.md)
- [Extended introduction (no background assumed)](docs/EXTENDED_INTRODUCTION.md)
- [Methods, decisions, and hygiene rules](docs/METHODS.md)
- [Pre-registered results (captioned tables and figures)](docs/RESULTS.md)
- [Concept figure source and image](docs/figures/concept_figure.md)
