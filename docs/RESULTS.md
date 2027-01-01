# Results — PD Blood-Transcriptomic Proxy

> **Status: pre-registered skeleton.** No real RNA-seq analysis has been run. Real AMP-PD Tier 2 data are blocked on the data-use agreement and on the `pd-multimodal-subtype-discovery` subtype release (issue #4). Every table and figure below is pre-registered here — with caption, planned contents, and the issue(s) that authorize filling it in — before any data arrive, per the pre-registration hygiene rule in [METHODS.md](METHODS.md). A negative result (e.g., κ below threshold) will be reported with the same rigor as a positive one.

## Tables

**Table 1. Blood RNA-seq sample inventory and quality control.** Per-cohort counts of RNA-seq samples, QC pass/fail with reasons, samples successfully joined to gold-standard multimodal subtype labels, and documented exclusions.

| Cohort | RNA-seq samples | QC-passed | QC-failed (reasons) | Joined to subtype labels | Exclusions |
|---|---|---|---|---|---|
| PPMI | — | — | — | — | — |
| PDBP | — | — | — | — | — |
| *other AMP-PD cohorts* | — | — | — | — | — |

*Status: pre-registered. Authorized by issues #6 (QC/normalization pipeline) and #15 (RNA-seq × subtype overlap table); both gated on issue #4 (Tier 2 DUA + companion subtype release).*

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

**Table 5. Proxy vs multimodal progression stratification — head-to-head.** Proxy-based subtype assignments passed through the `pd-progression-prediction-stratification` progression framework and benchmarked against gold-standard multimodal stratification on trajectory separation and survival discrimination.

| Progression endpoint | Multimodal C-index | Proxy C-index | Δ C-index | Trajectory separation (multimodal vs proxy) |
|---|---|---|---|---|
| — | — | — | — | — |

*Status: pre-registered. Authorized by issues #8 (comparison) and #17 (head-to-head table); depends on #3 and on `pd-progression-prediction-stratification` progression models.*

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

**Figure 1. Proxy-classifier design and validation strategy.** Concept schematic: AMP-PD blood RNA-seq → QC/normalization → batch correction → subtype classifier trained on gold-standard labels → cohort-held-out validation → progression-proxy validation vs the multimodal benchmark. *Status: committed at [figures/01-concept-schematic.svg](figures/01-concept-schematic.svg), rendered from a committed table of nodes and edges by `tools/render_concept_figure.py` ([source notes](figures/concept_figure.md)).*

**Figure 2. Classifier performance.** Nested-CV benchmark (Table 3) and cohort-held-out generalization (Table 4) with confidence intervals and the pre-registered κ = 0.6 threshold marked. *Status: planned. Authorized by issue #7 (figure and table scripts) from artifacts of #20 and #21.*

**Figure 3. Progression stratification head-to-head.** Trajectory separation and C-index comparison, proxy vs multimodal (Table 5). *Status: planned. Authorized by issue #7 from artifacts of #8/#17.*

## Validation and audit record

**Table 8. Repository validation log.** One row per audit run; tests are reported per branch where a suite exists, otherwise marked deferred with the reason.

| Date | Branch @ commit | Scope | Tests | Result |
|---|---|---|---|---|
| 2026-11-09 | main @ 7b530be (pre-commit) | Docs-only commit: added this pre-registered results skeleton; restructured README to the four paper sections; corrected stale `src/`/`tests/` claims in README and METHODS.md | None to run — no code or test suite committed | **Deferred (needs code — first code arrives with #6/#16, both gated on #4)** |
| 2026-12-05 | main @ 92a98d2 | Sweep: the concept figure is now rendered from committed code, the README's table number and its unsourced cohort size are corrected, and the repository gains its first automated checks | `python tools/check_docs_consistency.py` (11 checks), `python tools/render_concept_figure.py --check`, `python tools/check_guards.py` (16 mutations) | **Pass — see the software verification record below** |
| 2026-12-05 | main @ 92a98d2 | The same tree, executed in a fresh clone of `origin` at 92a98d2 and in GitHub Actions run 47491206569 on Python 3.10, 3.11 and 3.12 | 11 checks, the figure check, 16 mutations, and the live issue map | **Pass — 5 jobs green** |
| — | — | Real-data compute (QC, training, validation, pathways) | — | **Deferred (needs environment/data — AMP-PD Tier 2 DUA + companion subtype release, issue #4)** |

## Software verification record — 2026-12-05

This section records what was **executed** against the committed tree on 2026-12-05. It is a record about this repository's own software and documentation, not about Parkinson's disease, and it **establishes no scientific result**. Tables 1–7 and the figure register above are unchanged and remain empty, and the validation-log row dated 2026-11-09 is left exactly as it was.

| Run | Environment | Command | Outcome |
|---|---|---|---|
| 1 | CPython 3.11.2, Linux | `python tools/check_docs_consistency.py` | 11 checks pass: links, numbering, references, figure, pre-registered-stages, code-claim, batch-example, kappa-example, ora-example, sample-counts, issue-map |
| 2 | CPython 3.11.2, Linux | `python tools/render_concept_figure.py --check` | PASS — the tracked figure is byte-identical to a fresh rendering |
| 3 | CPython 3.11.2, Linux | `python tools/check_guards.py` | PASS — 16 of 16 mutations applied, and every one caught by the check it targets |
| 4 | Fresh clone of `main` at `92a98d2` from `origin`, CPython 3.11.2, Linux | `python tools/check_docs_consistency.py` (all eleven checks, including the live issue-map check) | 11 checks pass; the clone showed no working-tree modification after the run |
| 5 | Fresh clone of `main` at `92a98d2` from `origin`, CPython 3.11.2, Linux | `python tools/render_concept_figure.py --check` | PASS |
| 6 | Fresh clone of `main` at `92a98d2` from `origin`, CPython 3.11.2, Linux | `python tools/check_guards.py` | PASS — 16 of 16 mutations applied and caught |
| 7 | GitHub Actions run 47491206569 on `main` at `92a98d2`, Ubuntu, CPython 3.10 / 3.11 / 3.12 | `python tools/check_docs_consistency.py --skip issue-map`, `python tools/render_concept_figure.py --check`, `python tools/check_guards.py`, `python tools/check_docs_consistency.py --only issue-map` | 5 jobs green: the ten offline checks and the figure check pass on 3.10, 3.11 and 3.12; the mutation harness reports 16 of 16 mutations applied and caught; the issue-map check passes |

The first sweep merge, 6852524, also ran green (GitHub Actions run 47490981072); the mutation harness reported 15 of 15 mutations at that revision, and the sixteenth was added with the commit that scoped the cohort-size check. The recorded state above is the one at 92a98d2.

The concept figure was additionally rendered and inspected visually in a headless browser; that inspection is a human check of the layout and cannot fail automatically, so it is reported here and is not part of the automated runs above.

### What changed in this run

- The concept figure was a stock illustration that depicted none of this paper's pipeline, and `docs/figures/concept_figure.md` claimed both that binary assets could not be committed (the 315,887-byte PNG was tracked) and that its Mermaid was the source of "the same diagram" (it was a different, five-node pipeline). The figure is now a deterministic SVG rendered from a committed table of nodes and edges, and the false provenance statement is removed.
- The README quoted a cohort size of 8,500 RNA-seq samples that no source in this repository supports; it now quotes the PPMI cohort size the repository can cite, and the check `sample-counts` fails if a cohort size appears that the introduction pair does not document.
- The README captioned its status table "Table 1", which shadowed the pre-registered Table 1 in this document. The live document drops the number and the pre-registered numbering is unchanged.
- The extended introduction stated its within-batch subtype difference as "~30 points", which no check could verify; the table gives exactly 27.5 points in both batches, and the document now says so.
- The cohort-size check exempts the validation log and the verification record, because those are dated historical records that quote what was wrong in order to document its removal. The exemption is proved narrow: a mutation that puts an unsourced cohort size in the pre-registered sample-inventory table is still caught.
- The repository had no automated check and no continuous integration at all. It now has eleven repository checks, a mutation harness that proves each of them can fail, and a workflow that runs them on every push.

### What this record does NOT establish

- **No empirical result of any kind.** No AMP-PD data was accessed, no cohort was analysed, and no classifier, kappa, AUROC, calibration or pathway number was produced.
- **No scientific claim is verified.** The checks read this repository's own text. They cannot say whether the pre-registered protocol is the right one, whether a blood proxy can recover multimodal subtypes, or whether the proxy would reproduce progression stratification.
- **The issue-map check is a repository check, not a scientific one.** It confirms that the issue numbers the documents cite exist. It does not evaluate whether the work those issues describe has been done.
- **The `code-claim` check is a ratchet, not a test of the analysis.** It fails only when `src/` or `tests/` appears while the documentation still describes the analysis code as uncommitted. It runs no model.
- **Coverage was not measured.** The checks verify named claims; they are not a statement that every sentence in the documentation is correct.
- **The continuous-integration run confirms execution, not correctness.** Run 47491206569 shows that the checks run as documented on three Python versions and that every mutation is caught. It does not show that the documentation is right: the workflow was added by the same work that produced this record.
