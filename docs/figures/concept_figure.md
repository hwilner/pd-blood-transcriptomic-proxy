# Concept figure — PD Blood Transcriptomic Proxy

**Caption:** Can a blood draw replace the scanner? Whole-blood RNA-seq is quality-controlled, normalized, and batch-corrected; a classifier trained on the gold-standard multimodal subtype labels predicts subtype membership from blood expression alone. The proxy is accepted only if it agrees with the gold standard across cohorts (pre-registered Cohen's kappa, with AUROC and calibration secondary) *and* reproduces the progression stratification of `pd-progression-prediction-stratification`; pathway enrichment then explains which biology — immune, lysosomal, mitochondrial — the blood signal reflects.

```mermaid
flowchart LR
    A["AMP-PD blood RNA-seq"]
    Q["QC + normalization"]
    B["Batch correction<br/>inside training folds"]
    C["Subtype classifier<br/>trained on gold-standard labels"]
    V{"Cohort-held-out<br/>validation<br/>κ ≥ 0.6"}
    G["Progression-proxy<br/>validation vs the multimodal<br/>benchmark"]
    P["Pathway enrichment<br/>immune, lysosomal"]
    A --> Q
    Q --> B
    B --> C
    C --> V
    V --> G
    C --> P
```

**Rendered figure:** ![Concept pipeline](01-concept-schematic.svg)

## Where the figure comes from

The rendered figure and the Mermaid source above are both generated from a single table of nodes and edges in `tools/render_concept_figure.py`, so the picture and its editable source cannot drift apart. The renderer uses only the Python standard library and produces the same bytes on every run.

Regenerate the figure after editing the pipeline:

```bash
python tools/render_concept_figure.py
```

Verify that the tracked figure and both Mermaid copies still match that table:

```bash
python tools/render_concept_figure.py --check
```

The check exits non-zero when the tracked figure differs from a fresh rendering, or when the Mermaid source in this file or in `docs/EXTENDED_INTRODUCTION.md` differs from the canonical pipeline. Continuous integration runs it on every push, which is how the repository keeps the pre-registered rule in `docs/METHODS.md` — "Every reported figure must be regenerable end-to-end from committed code" — enforceable rather than aspirational.

The pipeline stages are the ones the pre-registered Figure 1 caption in `docs/RESULTS.md` names, and `tools/check_docs_consistency.py` verifies that every stage it names appears in the rendered figure.
