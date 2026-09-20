# Extended Introduction — PD Blood Transcriptomic Proxy

> **Series note:** This is **Paper 3 of 3** in the Parkinson's disease (PD) multimodal subtyping series. **It builds on Paper 1** (`pd-multimodal-subtype-discovery` — which produced the multimodal subtype labels via harmonization, SuStaIn-style EM subtyping, consensus clustering, and cross-cohort assignment) **and on Paper 2** (`pd-progression-prediction-stratification` — which tests whether those subtypes predict progression and enable trial enrichment). Paper 3 asks whether a cheap blood test can stand in for the expensive workup that Papers 1 and 2 rely on.
>
> **Audience note:** This introduction assumes **zero medical or biology background**. Every technical term is explained when first used.

## The deployment problem

Papers 1 and 2 of this series built something valuable: a way to sort Parkinson's patients into biological subtypes using many kinds of data at once — brain MRI, DaTscan (a scan that images the dopamine system), CSF (cerebrospinal fluid, collected by lumbar puncture: a needle into the lower spine), clinical exams, and genetics — and then to use those subtypes to predict who will decline quickly. There is just one problem: **almost nobody can actually get that workup.**

A DaTscan costs thousands of dollars and exists only in specialized centers. A lumbar puncture is invasive, uncomfortable, and carries small but real risks. Even research-grade MRI requires infrastructure that rural clinics and most of the world do not have. A subtyping framework that only works inside elite research hospitals is a scientific success and a practical failure — it cannot reach routine care, population screening, or pragmatic clinical-trial enrollment.

Now consider the alternative: a standard blood draw. It costs a few dollars, takes five minutes, and happens at nearly every medical encounter on Earth. **The question of Paper 3: can a blood test stand in for the full multimodal workup?** Specifically: can a molecular signature measured in blood reproduce the Paper 1 subtype labels well enough that the proxy assignments still stratify progression the way Paper 2 showed the real ones do?

```mermaid
flowchart LR
    subgraph Expensive workup (Paper 1)
    A[MRI] --> D[Multimodal subtype]
    B[DaTscan] --> D
    C[CSF lumbar puncture] --> D
    E[Clinical exams + genetics] --> D
    end
    F[Blood draw<br/>cheap, anywhere] --> G{RNA signature<br/>good enough?}
    G -->|Yes| H[Proxy subtype ≈ D<br/>deployable everywhere]
    G -->|No| I[Informative negative result:<br/>bounds what blood can do]
```

## What transcriptomics is

Your DNA is the same in every cell — a complete instruction manual of ~20,000 genes. What makes a blood cell different from a brain cell is not the manual but **which pages are being read**. When a gene is "on" (expressed), the cell makes many copies of its RNA transcript — a working photocopy of that page — and uses it to build proteins. **Transcriptomics** measures, for every gene at once, how many RNA copies are present: a 20,000-number fingerprint of which genes are currently "on."

**RNA-seq** (RNA sequencing) is the technology that does this: take a blood sample, extract the RNA, and count transcripts gene by gene. The result is a table: thousands of samples × ~20,000 genes. Paper 3 uses AMP-PD's whole-blood RNA-seq — at scale: in PPMI alone, 4,871 longitudinal blood samples from 1,570 clinically characterized people revealed more than 2,000 genes whose activity differs in PD, with a reproducible pattern of increased neutrophil-related and decreased lymphocyte-related expression, validated in an independent cohort [7]. (Neutrophils and lymphocytes are two major families of white blood cells — the immune system's infantry and special forces.)

Why should blood know anything about a brain disease? Because PD is not purely a brain disease. Large genetic studies — scanning the genomes of tens of thousands of patients — repeatedly implicate **immune and lysosomal** (cellular recycling) pathways in PD risk [6]. The peripheral immune system is genuinely coupled to the disease process. Whether that coupling is strong enough to carry *subtype* information — not just "PD vs. healthy" — is the open question this paper answers.

## A proxy must agree with the gold standard, not merely correlate

Here is a subtlety that sinks many biomarker papers. Suppose the blood classifier's subtype labels are statistically *associated* with the true multimodal labels — significantly above chance. Is that success? **No.** A weatherman who is right 55% of the time is correlated with reality but useless for planning your wedding. What matters is **agreement**: for each individual patient, does the proxy assign the *same* subtype the gold standard would?

This distinction has teeth because of a quirk of correlation: with thousands of patients, even a weak, clinically meaningless association is "statistically significant." So Paper 2's downstream test is the real bar: proxy-assigned subtypes must reproduce the progression stratification — the trajectory separation and trial-enrichment value — that the true subtypes delivered. If proxy "subtype C" patients don't actually decline faster, the proxy fails no matter how pretty its p-values are. A failed proxy is still a publishable, useful answer: it would bound what blood-based stratification can ever achieve.

**Key formula — AUROC vs. Cohen's kappa:** AUROC (area under the receiver-operating-characteristic curve) measures ranking: *pick one true-positive and one negative case; how often does the model score the true one higher?* Cohen's kappa measures **agreement corrected for chance**: *κ = (observed agreement − agreement expected by chance) / (1 − agreement expected by chance)*. In one sentence each: *AUROC asks "does the model order patients correctly?"; kappa asks "does it put them in the same boxes as the gold standard, beyond what luck would produce?"* A proxy needs both, but kappa against the gold-standard labels is the pre-registered primary metric. (Intuition: [StatQuest — ROC and AUC](https://www.youtube.com/results?search_query=statquest+roc+auc), [Seeing Theory](https://seeing-theory.brown.edu/).)

```mermaid
flowchart TB
    A[Blood RNA-seq sample] --> B[Proxy classifier<br/>trained on Paper 1 labels]
    C[Full multimodal workup] --> D[Gold-standard subtype<br/>Paper 1 assignments]
    B --> E{Agreement with gold standard?<br/>primary: Cohen's kappa<br/>secondary: AUROC, calibration}
    D --> E
    E -->|κ ≥ pre-registered threshold| F[Downstream test: do proxy subtypes<br/>reproduce Paper 2 progression stratification?]
    F --> G[Proxy validated as<br/>screening/stratification tool]
    E -->|κ below threshold| H[Negative result:<br/>document the ceiling of blood signal]
```

## From a gene list to a biological story: pathway analysis

Suppose the classifier works. Its decision is driven by hundreds of genes — a raw list like "*GBA* up, *LRRK2*-associated module down, neutrophil signature up." A list of gene names is not understanding. **Pathway analysis** turns the list into a story by asking: do the implicated genes cluster into known biological processes?

Genes work in teams called pathways or gene sets — curated groups like "lysosome function," "innate immune activation," or "mitochondrial respiration." If the proxy signal is concentrated in immune and lysosomal pathways, that dovetails with PD genetics [6] and with the immune signatures already seen in PPMI blood [7], and suggests concrete hypotheses about *why* subtypes differ. **Gene-set enrichment analysis (GSEA)** asks whether a pathway's genes are bunched at the top of the ranked gene list more than chance allows; **over-representation analysis (ORA)** asks whether the genes passing some significance cutoff contain more members of a pathway than expected. Both convert "gene soup" into a shortlist of biological mechanisms — the difference between reading a phone book and reading a plot summary.

**Key formula — enrichment:** in its simplest (ORA) form, enrichment is a one-sided Fisher exact / hypergeometric test: *given K hits out of N genes tested, and a pathway of size M, what is the probability of seeing k or more pathway genes among the hits by chance?* In one sentence: *is the pathway over-represented in my hit list compared to drawing genes at random?* (Explainer: [StatQuest — Gene Enrichment Analysis](https://www.youtube.com/results?search_query=statquest+gene+enrichment), and for geometric intuition about high-dimensional data generally, [3Blue1Brown — Neural networks / linear algebra series](https://www.3blue1brown.com/).)

## Series position

```mermaid
flowchart LR
    P1[Paper 1<br/>pd-multimodal-subtype-discovery<br/>harmonization · SuStaIn-style EM subtyping<br/>consensus clustering · cross-cohort assignment<br/>semi-synthetic validation: 2 subtypes,<br/>transfer ARI 0.95 / 1.0] --> P2[Paper 2<br/>pd-progression-prediction-stratification<br/>subtype trajectories · survival models<br/>trial enrichment]
    P2 --> P3[Paper 3 — THIS REPO<br/>pd-blood-transcriptomic-proxy<br/>blood RNA-seq proxy for subtypes<br/>agreement validation · pathway analysis]
    P1 --> P3
    R[Real AMP-PD data:<br/>awaiting Tier 2 DUA] -.-> P3
```

## What success looks like

Paper 3 succeeds if: (1) the blood classifier assigns subtypes with chance-corrected agreement (kappa) above a threshold pre-registered *before* touching data, with calibrated confidence; (2) proxy assignments reproduce Paper 2's progression stratification on held-out cohorts; and (3) the pathway story is coherent — immune/lysosomal/mitochondrial signals consistent with PD genetics [6] and prior blood transcriptomics [7]. Success would convert a research-only subtyping framework into something a routine blood draw could deliver. Failure — a well-documented ceiling on blood signal — would be nearly as valuable, telling the field where *not* to invest. All real-data analyses await the AMP-PD Tier 2 DUA; the decisions are fixed in advance in `docs/METHODS.md`.

## References

References are shared with `docs/INTRODUCTION.md` (verified list; no citations beyond it):

1. Tolosa E, Garrido A, Scholz SW, Poewe W. Challenges in the diagnosis of Parkinson's disease. *Lancet Neurology*. 2021;20(5):385–397. doi:10.1016/S1474-4422(21)00030-2.
2. Goetz CG, Tilley BC, Shaftman SR, et al. Movement Disorder Society-sponsored revision of the Unified Parkinson's Disease Rating Scale (MDS-UPDRS). *Movement Disorders*. 2008;23(15):2129–2170. doi:10.1002/mds.22340.
3. Marek K, Jennings D, Lasch S, et al. The Parkinson Progression Markers Initiative (PPMI). *Progress in Neurobiology*. 2011;95(4):629–635. doi:10.1016/j.pneurobio.2011.09.005.
4. Marek K, Chowdhury S, Siderowf A, et al. The Parkinson's Progression Markers Initiative (PPMI) — establishing a PD biomarker cohort. *Annals of Clinical and Translational Neurology*. 2018;5(12):1460–1477. doi:10.1002/acn3.644.
5. Iwaki H, et al. Accelerating Medicines Partnership: Parkinson's Disease. Genetic Resource. *Movement Disorders*. 2021;36(8):1795–1804. doi:10.1002/mds.28549.
6. Nalls MA, et al. Identification of novel risk loci, causal insights, and heritable risk for Parkinson's disease. *Lancet Neurology*. 2019;18(12):1091–1102. doi:10.1016/S1474-4422(19)30320-5.
7. Craig DW, et al. RNA sequencing of whole blood reveals early alterations in immune cells and gene expression in Parkinson's disease. *Nature Aging*. 2021;1(8):734–747. doi:10.1038/s43587-021-00088-6.
8. Young AL, et al. Uncovering the heterogeneity and temporal complexity of neurodegenerative diseases with Subtype and Stage Inference. *Nature Communications*. 2018;9:4273. doi:10.1038/s41467-018-05892-0.
9. Fereshtehnejad SM, et al. New clinical subtypes of Parkinson disease and their longitudinal progression. *JAMA Neurology*. 2015;72(8):863–873. doi:10.1001/jamaneurol.2015.0703.
10. Fereshtehnejad SM, Zeighami Y, Dagher A, Postuma RB. Clinical criteria for subtyping Parkinson's disease: biomarkers and longitudinal progression. *Brain*. 2017;140(7):1959–1976. doi:10.1093/brain/awx118.
