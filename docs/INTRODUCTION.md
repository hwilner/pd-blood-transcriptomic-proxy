# Introduction — PD Blood Transcriptomic Proxy

This repository builds on `pd-multimodal-subtype-discovery` *and* `pd-progression-prediction-stratification`: it asks whether a cheap blood transcriptomic signature can recover the gold-standard multimodal subtypes and reproduce the companion progression stratification without imaging or CSF.

## Concept figure

The pipeline in one picture — blood RNA-seq is cleaned and batch-corrected, a classifier predicts the gold-standard subtype labels from blood alone, and the proxy is accepted only if it agrees with the gold standard across cohorts and reproduces the companion progression stratification, with pathway analysis explaining the biology (standalone version: [figures/concept_figure.md](figures/concept_figure.md)):

![Concept figure: blood RNA-seq is quality-controlled, normalized and batch-corrected; a classifier trained on gold-standard subtype labels predicts subtype membership from blood; the proxy is accepted only if it agrees with the gold standard on a held-out cohort, and pathway enrichment explains the biology](figures/01-concept-schematic.svg)

*Concept figure: a blood RNA signature predicts the gold-standard multimodal subtype label, accepted only if it agrees with that gold standard on a held-out cohort. (Editable Mermaid source: [figures/concept_figure.md](figures/concept_figure.md).)*

## Background

Parkinson's disease (PD) is a heterogeneous disorder in which patients with identical initial presentations can follow very different disease courses, driven by distinct patterns of nigrostriatal degeneration and alpha-synuclein pathology [1]. Earlier work in `pd-multimodal-subtype-discovery` and `pd-progression-prediction-stratification` established that multimodal data — clinical scales (MDS-UPDRS [2], MoCA), MRI, DaTscan dopamine transporter imaging, CSF analytes, and genomics — integrated across the AMP-PD cohorts (PPMI [3,4], PDBP, BioFIND, LCC) on the AMP-PD platform [5] can define reproducible disease subtypes, and that those subtypes stratify progression and support trial-enrichment strategies. But there is a deployment problem: MRI, DaTscan, and lumbar-puncture CSF collection are expensive, invasive, or scarce. A subtype framework that can only be applied in specialized research centers will never reach routine care, population screening, or pragmatic trial enrollment.

Blood is the obvious alternative: it is cheap, minimally invasive, and already collected in nearly every clinical encounter. The question is whether peripheral blood carries enough molecular signal to recover brain-relevant disease structure. There are reasons for optimism. Large GWAS meta-analyses have implicated immune and lysosomal pathways in PD pathogenesis [6], suggesting that peripheral immune biology is genuinely coupled to the disease, not merely an epiphenomenon. More directly, RNA sequencing of whole blood in PPMI — 4,871 longitudinal samples from 1,570 clinically phenotyped individuals — revealed over 2,000 differentially expressed genes in PD, with an early and persistent increase in neutrophil-associated expression and a concomitant decrease in lymphocyte signatures, validated in an independent PDBP cohort [7]. These results show that blood transcriptomics captures robust, replicable PD signal at scale, including signal related to progression.

What has not been shown is whether blood transcriptomic signal is sufficient to recover **subtypes** — the finer-grained structure within PD — rather than merely distinguishing PD from controls. If the multimodal subtypes correspond to distinct underlying biology, and if that biology leaves a peripheral immune/molecular footprint, then a blood-based classifier should be able to approximate subtype membership, and proxy-assigned subtypes should reproduce the progression stratification demonstrated in `pd-progression-prediction-stratification`. If, conversely, subtypes are purely central-nervous-system constructs with no peripheral correlate, the classifier will fail — an equally informative result that would bound what blood-based stratification can achieve.

## Prior work and gap

Blood transcriptomics in PD has focused on case–control differential expression and diagnostic classification [7]. SuStaIn and related data-driven subtyping methods [8] have been applied mostly to imaging and clinical data, and clinical subtype schemes [9,10] were never linked to peripheral molecular classifiers. The gap: **no study has tested whether blood RNA-seq can recover multimodally defined PD subtypes, whether such a proxy reproduces progression stratification, or which pathways carry the proxy signal.**

## Research questions

1. Can whole-blood RNA-seq classify the `pd-multimodal-subtype-discovery` multimodal subtypes with useful accuracy (well above chance, with calibrated confidence)?
2. Do transcriptomic proxy assignments stratify progression similarly to the full multimodal assignments and the subtype-aware models of `pd-progression-prediction-stratification`?
3. Which genes, gene modules, and pathways (e.g., immune, lysosomal, mitochondrial) drive the proxy signal, and are they consistent with PD genetics [6]?

## Data

| Dataset | Size | Content | Access |
| --- | --- | --- | --- |
| AMP-PD Tier 2 blood RNA-seq (PPMI/PDBP) | large subset of participants [7] | Whole-blood transcriptomics + clinical labels | DUA via Terra |
| `pd-multimodal-subtype-discovery` subtype assignments | all participants | Gold-standard multimodal subtype labels + stages | Internal (`pd-multimodal-subtype-discovery`) |
| `pd-progression-prediction-stratification` progression models/endpoints | participants with follow-up | Progression endpoints + subtype-aware models | Internal (`pd-progression-prediction-stratification`) |
| Genomics (WGS) | overlapping subset | Risk variants, polygenic risk [6] | DUA via Terra |

## Methods

**Subtype classification.** We train supervised classifiers (regularized logistic regression, gradient-boosted trees) mapping RNA-seq expression profiles to gold-standard subtype labels, with cohort-aware batch correction, strict participant-level train/test separation, and external validation across cohorts. Performance is reported with calibrated probabilities, not just accuracy.

**Proxy progression stratification.** Proxy-assigned subtypes are passed through the `pd-progression-prediction-stratification` trajectory and prediction framework; stratification quality (trajectory separation, endpoint discrimination) is benchmarked against the gold-standard multimodal assignments.

**Interpretation.** Differential expression, gene-set enrichment, and co-expression module analysis identify pathways driving the proxy; results are intersected with PD GWAS loci [6] and with the immune-cell signatures reported in PPMI blood [7].

## Expected contributions

1. A blood-based proxy classifier for PD subtyping — potentially lowering deployment cost from imaging/CSF to a routine blood draw.
2. Evidence on whether proxy assignments reproduce multimodal progression stratification, and where they degrade.
3. Interpretable pathway signatures linking subtypes to immune/lysosomal biology, generating hypotheses for subtype-specific mechanisms.

## Scope and boundary

- Proxy development and retrospective validation only; no prospective clinical testing or regulatory claims.
- Contingent on RNA-seq availability and overlap with the gold-standard subtype assignments; cohorts or participants lacking either are excluded.
- The proxy approximates the multimodal subtype label; it is a screening/stratification tool, not a replacement for clinical diagnosis.
- No wet-lab data generation; AMP-PD Tier 2 data under DUA only.

## References

1. Tolosa E, Garrido A, Scholz SW, Poewe W. Challenges in the diagnosis of Parkinson's disease. *Lancet Neurology*. 2021;20(5):385–397. doi:10.1016/S1474-4422(21)00030-2.
2. Goetz CG, Tilley BC, Shaftman SR, et al. Movement Disorder Society-sponsored revision of the Unified Parkinson's Disease Rating Scale (MDS-UPDRS): scale presentation and clinimetric testing results. *Movement Disorders*. 2008;23(15):2129–2170. doi:10.1002/mds.22340.
3. Marek K, Jennings D, Lasch S, et al. The Parkinson Progression Markers Initiative (PPMI). *Progress in Neurobiology*. 2011;95(4):629–635. doi:10.1016/j.pneurobio.2011.09.005.
4. Marek K, Chowdhury S, Siderowf A, et al. The Parkinson's Progression Markers Initiative (PPMI) — establishing a PD biomarker cohort. *Annals of Clinical and Translational Neurology*. 2018;5(12):1460–1477. doi:10.1002/acn3.644.
5. Iwaki H, Leonard HL, Makarious MB, et al.; AMP PD Whole Genome Sequencing Working Group; AMP PD Consortium. Accelerating Medicines Partnership: Parkinson's Disease. Genetic Resource. *Movement Disorders*. 2021;36(8):1795–1804. doi:10.1002/mds.28549. PMID: 33960523.
6. Nalls MA, Blauwendraat C, Vallerga CL, et al. Identification of novel risk loci, causal insights, and heritable risk for Parkinson's disease: a meta-analysis of genome-wide association studies. *Lancet Neurology*. 2019;18(12):1091–1102. doi:10.1016/S1474-4422(19)30320-5. PMID: 31701892.
7. Craig DW, Hutchins E, Violich I, et al. RNA sequencing of whole blood reveals early alterations in immune cells and gene expression in Parkinson's disease. *Nature Aging*. 2021;1(8):734–747. doi:10.1038/s43587-021-00088-6. PMID: 37117765.
8. Young AL, Marinescu RV, Oxtoby NP, et al. Uncovering the heterogeneity and temporal complexity of neurodegenerative diseases with Subtype and Stage Inference. *Nature Communications*. 2018;9:4273. doi:10.1038/s41467-018-05892-0.
9. Fereshtehnejad SM, Romenets SR, Anang JBM, Latreille V, Gagnon JF, Postuma RB. New clinical subtypes of Parkinson disease and their longitudinal progression: a prospective cohort comparison with other phenotypes. *JAMA Neurology*. 2015;72(8):863–873. doi:10.1001/jamaneurol.2015.0703. PMID: 26076039.
10. Fereshtehnejad SM, Zeighami Y, Dagher A, Postuma RB. Clinical criteria for subtyping Parkinson's disease: biomarkers and longitudinal progression. *Brain*. 2017;140(7):1959–1976. doi:10.1093/brain/awx118. PMID: 28549077.
