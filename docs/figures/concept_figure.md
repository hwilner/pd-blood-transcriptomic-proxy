# Concept figure — PD Blood Transcriptomic Proxy

**Caption:** Can a blood draw replace the scanner? Whole-blood RNA-seq is quality-controlled, normalized, and batch-corrected; a classifier trained on Paper 1's gold-standard multimodal subtype labels predicts subtype membership from blood expression alone. The proxy is accepted only if it agrees with the gold standard across cohorts (pre-registered Cohen's kappa, with AUROC and calibration secondary) *and* reproduces Paper 2's progression stratification; pathway enrichment then explains which biology — immune, lysosomal, mitochondrial — the blood signal reflects.

```mermaid
flowchart LR
    A["Blood RNA-seq<br/>(gene expression)"] --> Q["QC + normalization<br/>+ batch correction"]
    Q --> C["Classifier: predict<br/>Paper 1 subtype from blood"]
    C --> V{"Cross-cohort agreement<br/>with gold standard"}
    C --> P["Pathway enrichment:<br/>what biology?"]
    V --> R["Cheap blood proxy<br/>for trials & screening"]
```

*A rendered PNG concept figure was generated for this repository; because binary assets cannot be committed through the tooling used for this update, this file carries the faithful Mermaid source of the same diagram.*
