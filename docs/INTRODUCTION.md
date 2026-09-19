# Introduction — PD Blood Transcriptomic Proxy

**Series note:** This is **Paper 3 of 3** in the PD multimodal subtyping series. **It builds on Paper 1** (`pd-multimodal-subtype-discovery`) *and* **Paper 2** (`pd-progression-prediction-stratification`): it asks whether a cheap blood transcriptomic signature can recover the Paper 1 multimodal subtypes and reproduce Paper 2's progression stratification without imaging or CSF.

## Background

The Paper 1 subtypes require MRI/DaTscan/CSF — too expensive and invasive for routine care or large-scale screening. AMP-PD includes whole-blood RNA-seq for a large subset of participants, making it possible to test whether peripheral transcriptomes carry subtype and progression signal.

## Research questions

1. Can blood RNA-seq classify Paper 1 multimodal subtypes with useful accuracy?
2. Do transcriptomic proxy scores stratify progression like the full multimodal assignments?
3. Which gene modules/pathways drive the proxy signal?

## Data

| Dataset | Size | Content | Access |
| --- | --- | --- | --- |
| AMP-PD Tier 2 blood RNA-seq | large subset of participants | Whole-blood transcriptomics + clinical labels | DUA via Terra |
| Paper 1 subtype assignments | all participants | gold-standard subtype labels | Internal |
| Paper 2 progression models | participants with follow-up | progression endpoints | Internal |

## Methods

- Supervised classification of subtypes from RNA-seq (with cohort-aware batch correction).
- Proxy-based progression stratification benchmarked against Paper 2 models.
- Gene-set/pathway interpretation of proxy signatures.

## Expected contributions

- A blood-based proxy for PD subtyping — dramatically lowering the cost of deployment.
- Interpretable pathway signatures linking subtypes to biology.

## Scope and boundary

- Proxy development/validation only; no prospective clinical testing.
- Contingent on RNA-seq availability and overlap with subtype assignments.
