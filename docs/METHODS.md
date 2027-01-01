# Methods — PD Blood Transcriptomic Proxy

> **Audience:** new contributors. This document states what is done, what is intended, which analytical decisions are made versus open, and the hygiene rules every analysis must follow. **This repository builds on** `pd-multimodal-subtype-discovery` (subtype labels and assignment models) **and** `pd-progression-prediction-stratification` (progression endpoints and subtype-aware models used for downstream proxy validation).

## Done

- Repository scaffolding: `docs/INTRODUCTION.md`, `docs/EXTENDED_INTRODUCTION.md`, this methods document, `docs/RESULTS.md` (pre-registered results skeleton), and the `docs/figures/` concept schematic. `src/` (RNA-seq pipeline, proxy-classifier, and deconvolution-adjustment utilities) and `tests/` (synthetic tests runnable via `python -m pytest -q`) are **planned** deliverables that arrive with the first code tasks (#6, #16); they are not yet committed.
- Open issue backlog defining the intended work packages (see [Intended](#intended)).
- **Inherited from the companion repositories:** the `pd-multimodal-subtype-discovery` harmonization pipeline, SuStaIn-style EM subtyping with consensus clustering, nearest-centroid cross-cohort assignment models (validated by ARI/signature correlation), and Terra staging scripts; its semi-synthetic end-to-end validation (2 subtypes recovered, transfer ARI 0.95/1.0); and the `pd-progression-prediction-stratification` trajectory/survival framework, which defines the downstream validation target for the proxy.
- **Not done:** no real RNA-seq analysis. Real AMP-PD Tier 2 data (including blood RNA-seq) are **blocked on the DUA**; all decisions below are pre-registered before data arrival.

## Intended

| # | Issue | Planned output |
|---|---|---|
| 4 | Blood RNA-seq QC and batch correction | Versioned paired dataset: QC-passed RNA-seq samples joined to gold-standard subtype labels. (First in execution order.) |
| 3 | Transcriptomic subtype classifier | Trained, calibrated proxy classifiers with leakage-safe participant-level splits and external cohort validation. |
| 5 | Progression stratification with transcriptomic proxy | Proxy assignments passed through the companion progression framework; stratification benchmarked against gold-standard labels. |
| 1 | Pathway interpretation of proxy signature | Differential expression, GSEA/ORA, co-expression modules; intersection with PD GWAS loci and PPMI blood immune signatures. |
| 2 | Results writeup and proxy release | Paper + released classifier (or documented negative result) with robustness report. |

**Dependency chain:** 4 → 3 → {5, 1} → 2. Everything is gated on the Tier 2 DUA and on the final subtype assignments from `pd-multimodal-subtype-discovery`; the progression benchmark additionally requires `pd-progression-prediction-stratification` issue #4 (longitudinal endpoints) to be complete.

## Planned decisions and rationale

### Classifier choice for RNA-seq — *decided with a selection rule*

RNA-seq gives ~20,000 features (genes) against, at best, a few thousand labeled samples — a classic **p ≫ n** (more features than samples) regime where overfitting is the default failure mode. Candidates:

- *Regularized generalized linear model (elastic-net logistic/multinomial regression).* Strong in p ≫ n, interpretable coefficients, calibrated probabilities. **Primary choice.**
- *Gradient-boosted trees.* Captures non-linear gene interactions; needs careful regularization and is hungrier for data. **Comparator.**
- *Small neural network (1–2 hidden layers).* Only justified if n per class is large. **Exploratory only.**

**Rule (n/p ratio):** with n participants per class and p candidate features, prefer the regularized GLM whenever n/p < 1 (always true here even after filtering to ~5,000 expressed genes). Escalate to boosted trees only if the GLM's held-out kappa is below the pre-registered threshold *and* residual diagnostics suggest non-linearity (e.g., tree model beats GLM by >0.05 kappa in nested CV). The small net is trained only if n per class exceeds ~1,000; otherwise it is excluded to avoid a dead arm. Feature filtering (variance/expression thresholds) is fit on training folds only.

### Batch correction for RNA-seq — *partially decided*

RNA-seq measurements carry strong technical fingerprints: sequencing center, library-prep batch, cohort. Left alone, the classifier may learn "which center" instead of "which subtype." Options:

- *Option A — ComBat-style empirical-Bayes correction* on log-transformed normalized counts, with cohort/batch as the batch variable and subtype preserved as a biological covariate.
- *Option B — no explicit correction;* instead include batch/cohort as covariates in the model and rely on cohort-held-out validation to expose residual batch signal.

**Rule:** use Option A for visualization and pathway analysis; for the classifier, fit the batch correction **inside each training fold only** and apply frozen parameters to validation data (fitting on all data leaks batch information across the split). If frozen-transform validation performance collapses (>0.05 kappa drop vs. internal CV), fall back to Option B. Either way, success is defined by *cross-cohort* generalization, which batch effects cannot fake.

### "Good enough" agreement threshold — *pre-registered*

The primary endpoint is **Cohen's kappa between proxy and gold-standard subtype labels** on the held-out cohort. Pre-registered success criterion: **κ ≥ 0.6** (commonly read as "substantial" agreement) with the lower 95% confidence bound above 0.4, **and** proxy-based progression stratification that is statistically significant in the companion progression framework. A classifier with high AUROC but κ < 0.6 is reported as a *partial proxy*, not a validated one. This threshold is fixed now, before data access; lowering it post hoc is not permitted.

### Pathway methods: GSEA vs. ORA — *decided with guardrails*

- **GSEA** (rank-based, uses all genes without a cutoff) is the **primary** method: it avoids the arbitrary significance threshold and detects pathways whose members shift modestly but consistently.
- **ORA** (hypergeometric test on genes passing a cutoff) is **secondary/sensitivity**.
- *When each misleads:* ORA is sensitive to the chosen cutoff and to the background gene set (use only expressed genes as background — never the whole genome). GSEA can crown a pathway on the strength of one or two very strong genes, and correlated gene sets inflate each other. **Rule:** a pathway is reported only if GSEA (FDR < 0.05) is corroborated by ORA (p < 0.05) *or* by a co-expression module analysis; single-gene-driven GSEA hits are flagged. All results are intersected with PD GWAS loci and the PPMI blood immune-cell signatures for biological plausibility.
- **Cell-composition confounding:** blood RNA-seq partly measures *which cell types are present* (e.g., neutrophil-to-lymphocyte ratio shifts in PD). We adjust for estimated cell fractions (deconvolution utilities in `src/`) and report pathway results both before and after adjustment; a signal that vanishes after adjustment is labeled compositional, not regulatory.

## Parametric vs. non-parametric decision guide

**Parametric methods** assume a shape for the data (Gaussian-ish normalized counts, linear log-odds); **non-parametric methods** (rank tests, permutation, trees) trade power and interpretability for robustness. Policy: *start parametric, check the assumption, fall back on evidence.*

```mermaid
flowchart TB
    A[Analysis task] --> B{Task type}
    B -->|Differential expression| C[Fit parametric model<br/>negative-binomial / voom-limma]
    C --> D{Mean-variance fit OK?<br/>dispersion residuals}
    D -->|Yes| E[Report parametric DE]
    D -->|No| F[Rank-based test +<br/>permutation FDR 10,000 permutations]
    B -->|Classification| G[Elastic-net GLM<br/>parametric-ish]
    G --> H{Held-out kappa ≥ threshold?}
    H -->|Yes| I[Report + calibrate]
    H -->|No, and nonlinearity suspected| J[Gradient-boosted trees<br/>non-parametric comparator]
    B -->|Pathway enrichment| K[GSEA: permutation-based<br/>non-parametric by construction]
```

**Concrete rules:**

1. *Differential expression:* check the mean–variance relationship; if the parametric fit is poor (systematic residual trends), switch to rank-based tests with permutation-derived FDR and report both.
2. *Classification:* the GLM is the default; trees are the fallback per the n/p and kappa rules above. Never select the final model by test-set performance — selection happens in nested CV only.
3. *Enrichment:* GSEA's permutation null is inherently non-parametric; no additional fallback needed, but gene-set databases and versions are pinned and recorded.

## Hygiene rules (non-negotiable)

- **Cohort-held-out validation is the gold standard.** Train/tune on the discovery cohort (PPMI), evaluate once on a held-out cohort (e.g., PDBP). Because batch effects are cohort-correlated, only cross-cohort performance is trustworthy evidence that the proxy learned biology, not bookkeeping.
- **Participant-level splitting.** Longitudinal blood draws from one participant stay in one split. Splitting samples from the same person across train/test is leakage and a disqualifying bug.
- **All preprocessing inside the fold.** QC thresholds, gene filtering, normalization, batch correction, and feature selection are fit on training data only, frozen, and applied to validation data. This is the single most common leak in transcriptomic ML; it is checked in code review.
- **Imputation decisions.** Genes failing expression QC are removed, not imputed. Missing *clinical* covariates (for adjustment models): multiple imputation (m = 20), fit on training data only; drop any covariate >30% missing within a cohort.
- **Pre-registration.** This document — thresholds (κ ≥ 0.6), classifier selection rule, batch-correction rule, pathway corroboration rule, seeds — is the analysis plan, committed before Tier 2 access. Post-access deviations require a documented issue and are labeled *post hoc*.
- **Seeds and reproducibility.** Explicit seed per stochastic run; default project seed 20240101. Cross-validation fold assignments are generated from the seed and stored. Every reported figure must be regenerable end-to-end from committed code.
- **Calibration and honesty.** Report calibrated probabilities, confusion matrices per cohort, and the full distribution of per-participant prediction confidence — not just headline metrics. A negative result (κ below threshold) is reported with the same rigor as a positive one.
