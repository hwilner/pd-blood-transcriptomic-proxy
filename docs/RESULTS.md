# Results — PD Blood-Transcriptomic Proxy

> **Status: pre-registered skeleton.** No real RNA-seq analysis has been run. Real AMP-PD Tier 2 data are blocked on the data-use agreement and on Paper 1 subtype release (issue #4). Every table and figure below is pre-registered here — with caption, planned contents, and the issue(s) that authorize filling it in — before any data arrive, per the pre-registration hygiene rule in [METHODS.md](METHODS.md). A negative result (e.g., κ below threshold) will be reported with the same rigor as a positive one.

## Tables

**Table 1. Blood RNA-seq sample inventory and quality control.** Per-cohort counts of RNA-seq samples, QC pass/fail with reasons, samples successfully joined to Paper 1 multimodal subtype labels, and documented exclusions.

| Cohort | RNA-seq samples | QC-passed | QC-failed (reasons) | Joined to subtype labels | Exclusions |
|---|---|---|---|---|---|
| PPMI | — | — | — | — | — |
| PDBP | — | — | — | — | — |
| *other AMP-PD cohorts* | — | — | — | — | — |

*Status: pre-registered. Authorized by issues #6 (QC/normalization pipeline) and #15 (RNA-seq × subtype overlap table); both gated on issue #4 (Tier 2 DUA + Paper 1 subtype release).*

**Table 2. Batch-effect diagnostics before and after correction.** Per batch variable (sequencing center, library-prep batch, cohort), the fraction of expression variance attributable to batch before and after ComBat-style correction, with the correction fit inside training folds only.

| Batch variable | Pre-correction variance fraction | Post-correction variance fraction | Verdict |
|---|---|---|---|
| Sequencing center | — | — | — |
| Library-prep batch | — | — | — |
| Cohort | — | — | — |

*Status: pre-registered. Authorized by issue #19 (expression batch correction and diagnostics); depends on #6.*

**Table 3. Nested-CV classifier benchmark across model classes.** Performance of each pre-registered model class on the batch-corrected expression matrix, against chance and clinical-only reference baselines. Model selection occurs in nested CV only — never by test-set performance.

| Model class | Features | AUROC | Balanced accuracy | Cohen's κ | Calibration slope |
|---|---|---|---|---|---|
| Chance baseline | — | — | — | — | — |
| Clinical-only baseline | clinical covariates | — | — | — | — |
| Elastic-net GLM (primary) | filtered expressed genes | — | — | — | — |
| Gradient-boosted trees (comparator) | filtered expressed genes | — | — | — | — |
| Small neural network (exploratory; only if n/class > ~1,000) | filtered expressed genes | — | — | — | — |

*Status: pre-registered. Authorized by issues #16 (baseline classifier) and #20 (full benchmark); depends on #9 (pre-registered evaluation protocol) and #4. Pre-registered escalation rule: trees only if GLM held-out κ is below threshold and residual diagnostics suggest non-linearity (see METHODS.md).*

**Table 4. Cohort-held-out generalization — primary endpoint.** Each row trains on all-but-one cohort and evaluates once on the held-out cohort. Pre-registered success criterion: **κ ≥ 0.6 with the lower 95% confidence bound above 0.4**. A classifier with high AUROC but κ < 0.6 is reported as a *partial proxy*, not a validated one.

| Training cohort(s) | Held-out cohort | AUROC | Cohen's κ (95% CI) | κ ≥ 0.6 and lower bound > 0.4? |
|---|---|---|---|---|
| all-but-PPMI | PPMI | — | — | — |
| all-but-PDBP | PDBP | — | — | — |

*Status: pre-registered. Authorized by issue #21 (cohort-held-out generalization test); depends on #20. Threshold fixed pre-data in METHODS.md; lowering it post hoc is not permitted.*

**Table 5. Proxy vs multimodal progression stratification — head-to-head.** Proxy-based subtype assignments passed through Paper 2's progression framework and benchmarked against gold-standard multimodal stratification on trajectory separation and survival discrimination.

| Progression endpoint | Multimodal C-index | Proxy C-index | Δ C-index | Trajectory separation (multimodal vs proxy) |
|---|---|---|---|---|
| — | — | — | — | — |

*Status: pre-registered. Authorized by issues #8 (comparison) and #17 (head-to-head table); depends on #3 and on Paper 2 progression models.*

**Table 6. Limits-of-proxy analysis.** Where the transcriptomic proxy underperforms multimodal stratification — by subtype, endpoint, and cohort — with the gap quantified and interpreted.

| Dimension | Where proxy underperforms | Gap magnitude | Interpretation |
|---|---|---|---|
| Subtype | — | — | — |
| Endpoint | — | — | — |
| Cohort | — | — | — |

*Status: pre-registered. Authorized by issue #13 (limits-of-proxy analysis); depends on #8.*

**Table 7. Pathway interpretation and cross-cohort replication.** Per subtype, top GSEA pathways (FDR < 0.05) with ORA corroboration (p < 0.05, expressed-genes background) and co-expression module overlap; cross-cohort replication quantified as direction/effect-size concordance; results reported before and after cell-fraction (deconvolution) adjustment, with signals that vanish after adjustment labeled compositional.

| Subtype | Top GSEA pathways (FDR < 0.05) | ORA corroboration | Module overlap | Cross-cohort replication | Compositional after adjustment? |
|---|---|---|---|---|---|
| — | — | — | — | — | — |

*Status: pre-registered. Authorized by issues #10 (GSEA/module scoring), #18 (cross-cohort replication), and #14 (pathway report); depends on #3. Intersected with PD GWAS loci and PPMI blood immune signatures for plausibility (METHODS.md).*

## Figures

**Figure 1. Proxy-classifier design and validation strategy.** Concept schematic: AMP-PD blood RNA-seq → QC/normalization → batch correction → subtype classifier trained on Paper 1 labels → cohort-held-out validation → progression-proxy validation via Paper 2. *Status: committed at [figures/01-concept-schematic.svg](figures/01-concept-schematic.svg), rendered from a committed table of nodes and edges by `tools/render_concept_figure.py` ([source notes](figures/concept_figure.md)).*

**Figure 2. Classifier performance.** Nested-CV benchmark (Table 3) and cohort-held-out generalization (Table 4) with confidence intervals and the pre-registered κ = 0.6 threshold marked. *Status: planned. Authorized by issue #7 (figure and table scripts) from artifacts of #20 and #21.*

**Figure 3. Progression stratification head-to-head.** Trajectory separation and C-index comparison, proxy vs multimodal (Table 5). *Status: planned. Authorized by issue #7 from artifacts of #8/#17.*

## Validation and audit record

**Table 8. Repository validation log.** One row per audit run; tests are reported per branch where a suite exists, otherwise marked deferred with the reason.

| Date | Branch @ commit | Scope | Tests | Result |
|---|---|---|---|---|
| 2026-11-09 | main @ 7b530be (pre-commit) | Docs-only commit: added this pre-registered results skeleton; restructured README to the four paper sections; corrected stale `src/`/`tests/` claims in README and METHODS.md | None to run — no code or test suite committed | **Deferred (needs code — first code arrives with #6/#16, both gated on #4)** |
| — | — | Real-data compute (QC, training, validation, pathways) | — | **Deferred (needs environment/data — AMP-PD Tier 2 DUA + Paper 1 subtype release, issue #4)** |
