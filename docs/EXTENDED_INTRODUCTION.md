# Extended Introduction — PD Blood Transcriptomic Proxy

> **Series note:** This is **Paper 3 of 3** in the Parkinson's disease (PD) multimodal subtyping series. **It builds on Paper 1** (`pd-multimodal-subtype-discovery` — harmonization, SuStaIn-style subtyping, consensus clustering, cross-cohort assignment) **and on Paper 2** (`pd-progression-prediction-stratification` — subtype-aware progression prediction and trial enrichment). Paper 3 asks whether a cheap blood test can stand in for the expensive workup that Papers 1 and 2 rely on.

**Audience note:** This page assumes **zero background in medicine, biology, or statistics**. Every technical idea — expression data, batch correction, classification metrics, pathway enrichment — is first worked out on a tiny made-up example you can check with pencil and paper, then given intuition, then named. For the scientific version, see [INTRODUCTION.md](INTRODUCTION.md); citations like [1] refer to that file's verified reference list.

**Concept figure.** Blood RNA-seq is cleaned up (QC, normalization, batch correction), a classifier learns to predict Paper 1's multimodal subtype labels from blood alone, and the proxy is accepted only if it agrees with the gold standard across cohorts *and* reproduces Paper 2's progression stratification — with pathway analysis explaining what biology the blood is seeing (standalone version: [figures/concept_figure.md](figures/concept_figure.md)):

```mermaid
flowchart LR
    A["AMP-PD blood RNA-seq"]
    Q["QC + normalization"]
    B["Batch correction<br/>inside training folds"]
    C["Subtype classifier<br/>trained on Paper 1 labels"]
    V{"Cohort-held-out<br/>validation<br/>κ ≥ 0.6"}
    G["Progression-proxy<br/>validation via Paper 2"]
    P["Pathway enrichment<br/>immune, lysosomal"]
    A --> Q
    Q --> B
    B --> C
    C --> V
    V --> G
    C --> P
```

## The deployment problem

Papers 1 and 2 of this series built something valuable: a way to sort Parkinson's patients into biological subtypes using many kinds of data at once — brain MRI, DaTscan (a scan that images the dopamine system), CSF (cerebrospinal fluid, collected by lumbar puncture: a needle into the lower spine), clinical exams, and genetics — and then to use those subtypes to predict who will decline quickly. There is just one problem: **almost nobody can actually get that workup.**

A DaTscan costs thousands of dollars and exists only in specialized centers. A lumbar puncture is invasive and uncomfortable. Even research-grade MRI requires infrastructure that rural clinics and most of the world do not have. A subtyping framework that only works inside elite research hospitals is a scientific success and a practical failure — it cannot reach routine care, population screening, or pragmatic clinical-trial enrollment.

Now consider the alternative: a standard blood draw. It costs a few dollars, takes five minutes, and happens at nearly every medical encounter on Earth. **The question of Paper 3: can a blood test stand in for the full multimodal workup?**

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

**RNA-seq** (RNA sequencing) is the technology: take a blood sample, extract the RNA, and count transcripts gene by gene. The result is a table: thousands of samples × ~20,000 genes. Paper 3 uses AMP-PD's whole-blood RNA-seq — at scale: in PPMI alone, 4,871 longitudinal blood samples from 1,570 clinically characterized people revealed more than 2,000 genes whose activity differs in PD, with a reproducible pattern of increased neutrophil-related and decreased lymphocyte-related expression, validated in an independent cohort [7]. (Neutrophils and lymphocytes are two major families of white blood cells — the immune system's infantry and special forces.)

Why should blood know anything about a brain disease? Because PD is not purely a brain disease. Large genetic studies repeatedly implicate **immune and lysosomal** (cellular recycling) pathways in PD risk [6]. The peripheral immune system is genuinely coupled to the disease process. Whether that coupling is strong enough to carry *subtype* information — not just "PD vs. healthy" — is the open question this paper answers.

## Batch correction, on a six-sample table

RNA-seq has the same "different microphones" problem as the scanners in the sister projects: samples processed in different labs or sequencing runs come out systematically shifted. Tiny example — one gene's read count for six samples, two processing batches:

| Sample | Batch | True subtype | Raw count |
|---|---|---|---|
| 1 | X | A | 120 |
| 2 | X | B | 150 |
| 3 | X | A | 125 |
| 4 | Y | A | 180 |
| 5 | Y | B | 210 |
| 6 | Y | B | 205 |

Batch Y reads about 67 higher on everything (batch means: X ≈ 132, Y ≈ 198). If you trained a classifier naively, it could "learn the subtype" by learning the batch — samples 2, 5, 6 (subtype B) happen to have higher counts mostly because two of them went through batch Y. The fix is the same arithmetic as scanner harmonization: subtract each batch's shift (here, re-center both batches on the common mean ≈ 165) so samples 1–6 become 153, 183, 158, 147, 177, 172 — and *within* each batch the A-vs-B difference (27.5 points) is preserved. The subtype signal survives; the microphone's accent is gone. That is all "batch correction" / "normalization" means at heart; the production version (ComBat-style) adds shrinkage so small batches borrow strength from large ones.

## The classifier, and the metrics that judge it — computed by hand

Now train a model to predict Paper 1's subtype label from the (corrected) expression table. The model is the same kind of rule as always: a weighted sum of gene counts, thresholded (or a committee of such rules, for gradient-boosted trees). Judging it is where papers go wrong, so let's do it right on six **held-out** patients the training never saw. Gold-standard labels (from the full multimodal workup) vs. proxy assignments:

| Patient | Gold subtype | Proxy says | Proxy confidence |
|---|---|---|---|
| g | A | A | 0.9 |
| h | A | A | 0.8 |
| i | A | B | 0.6 |
| j | B | B | 0.85 |
| k | B | B | 0.7 |
| l | B | A | 0.55 |

**Accuracy** = 4/6. But accuracy alone hides luck: if 5 of 6 patients were subtype A, always guessing "A" scores 5/6 while knowing nothing. **Cohen's kappa** fixes exactly that. Compute it: observed agreement = 4/6 ≈ 0.67. Agreement expected by chance = (gold has three A's and three B's; proxy said three A's and three B's) → (3/6)·(3/6) + (3/6)·(3/6) = 0.5. So $`\kappa = (0.67 - 0.5)/(1 - 0.5) \approx 0.33`$ — "a third of the way from luck to perfection." Kappa against the gold-standard labels is our pre-registered primary metric because it directly asks: *does the proxy put patients in the same boxes, beyond chance?*

**AUROC** (on the confidence scores, per subtype) asks a ranking question instead: pair every true member with every non-member; in what fraction of pairs does the true member get the higher confidence? — the same pairwise counting used in the MDD sister paper. And **calibration** asks whether "0.9 confidence" actually means "right about 90% of the time," which matters if the proxy will ever triage real patients.

## A proxy must agree with the gold standard, not merely correlate

Here is a subtlety that sinks many biomarker papers. Suppose the blood classifier's labels are statistically *associated* with the true labels — significantly above chance. Is that success? **No.** A weatherman who is right 55% of the time is correlated with reality but useless for planning your wedding. With thousands of patients, even a weak, clinically meaningless association is "statistically significant." What matters is per-patient **agreement** (kappa above), and then the downstream reality check: proxy-assigned subtypes are passed through Paper 2's trajectory framework, and they must reproduce the progression stratification — proxy "fast subtype" patients must actually decline faster. If they don't, the proxy fails no matter how pretty its p-values are. A failed proxy is still a publishable, useful answer: it would bound what blood-based stratification can ever achieve.

```mermaid
flowchart TB
    A[Blood RNA-seq sample] --> B[Proxy classifier<br/>trained on Paper 1 labels]
    C[Full multimodal workup] --> D[Gold-standard subtype<br/>Paper 1 assignments]
    B --> E{Agreement with gold standard?<br/>primary: Cohen's kappa<br/>secondary: AUROC, calibration}
    D --> E
    E -->|"κ ≥ pre-registered threshold"| F[Downstream test: do proxy subtypes<br/>reproduce Paper 2 progression stratification?]
    F --> G[Proxy validated as<br/>screening/stratification tool]
    E -->|"κ below threshold"| H[Negative result:<br/>document the ceiling of blood signal]
```

## From a gene list to a biological story: enrichment, by hand

Suppose the classifier works. Its decision is driven by hundreds of genes — a raw list is not understanding. **Pathway analysis** turns the list into a story, and the core calculation fits in a small table. Genes work in teams called pathways or gene sets (e.g., "lysosome function," "innate immune activation"). Say we tested 1,000 genes, 40 passed our cutoff ("hits"), and the lysosome pathway contains 20 genes, of which 6 are hits. Is that surprising? If hits were random, you'd expect 40 × (20/1000) = 0.8 lysosome hits. We saw 6 — nearly 8× expectation. The formal version (a **hypergeometric / one-sided Fisher exact test**) just counts: *how many ways could 6 or more of the 20 lysosome genes land in a random 40-gene hit list?* If that's rare, the pathway is "enriched."

That's **over-representation analysis (ORA)**. Its cousin **gene-set enrichment analysis (GSEA)** skips the cutoff: rank all genes by their association with the proxy signal, and ask whether a pathway's members bunch at the top more than chance allows — like checking whether the tall kids cluster at the front of a line sorted by height. If the proxy signal concentrates in immune and lysosomal pathways, that dovetails with PD genetics [6] and with the immune signatures already seen in PPMI blood [7], and suggests concrete hypotheses about *why* subtypes differ — the difference between reading a phone book and reading a plot summary.

## Series position

```mermaid
flowchart LR
    P1[Paper 1<br/>pd-multimodal-subtype-discovery<br/>harmonization · SuStaIn-style subtyping<br/>consensus clustering · cross-cohort assignment<br/>semi-synthetic validation: 2 subtypes,<br/>transfer ARI 0.95 / 1.0] --> P2[Paper 2<br/>pd-progression-prediction-stratification<br/>subtype trajectories · survival models<br/>trial enrichment]
    P2 --> P3[Paper 3 — THIS REPO<br/>pd-blood-transcriptomic-proxy<br/>blood RNA-seq proxy for subtypes<br/>agreement validation · pathway analysis]
    P1 --> P3
    R[Real AMP-PD data:<br/>awaiting Tier 2 DUA] -.-> P3
```

## What success looks like

Paper 3 succeeds if: (1) the blood classifier assigns subtypes with chance-corrected agreement (kappa) above a threshold pre-registered *before* touching data, with calibrated confidence; (2) proxy assignments reproduce Paper 2's progression stratification on held-out cohorts; and (3) the pathway story is coherent — immune/lysosomal/mitochondrial signals consistent with PD genetics [6] and prior blood transcriptomics [7]. Success would convert a research-only subtyping framework into something a routine blood draw could deliver. Failure — a well-documented ceiling on blood signal — would be nearly as valuable, telling the field where *not* to invest. All real-data analyses await the AMP-PD Tier 2 DUA; the decisions are fixed in advance in `docs/METHODS.md`.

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
