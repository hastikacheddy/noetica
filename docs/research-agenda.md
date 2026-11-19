# Research Agenda

## Programme: Learning Shared Representations of Human Sensory Experiences

**First experimental domain: olfaction.** Olfaction has public
structure–percept datasets
([Keller & Vosshall, 2016](https://doi.org/10.1186/s12868-016-0287-2);
[Keller et al., 2017](https://doi.org/10.1126/science.aal2014)), a
well-defined chemical stimulus space, and a recent strong computational
baseline ([Lee et al., 2023](https://doi.org/10.1126/science.ade4401)).

Each thread below sets out a question, a falsifiable hypothesis, the baseline
it must beat, and the main confounds. Every thread is `PLANNED`. No results
exist yet.

### RQ1 · Molecular → perceptual prediction
- **Question.** How much of human odour perception can be predicted from
  molecular structure alone?
- **Hypothesis.** Learned molecular representations beat fixed fingerprints
  on held-out *molecules*. Most of the remaining error comes from individual
  variability rather than structural ambiguity.
- **Baselines.** Training-mean predictor. Morgan fingerprints with ridge
  regression (`noetica.decoders`).
- **Confounds.** Molecule leakage across concentrations; descriptor
  vocabulary effects; label noise.

### RQ2 · Perceptual → neural prediction
- **Question.** Do perceptual embeddings predict measured neural responses to
  odours better than structural embeddings do?
- **Prerequisite.** A suitable odour dataset with neural recordings. Finding
  one is part of the Phase 2 audit. If none is available, RQ2 waits.
  Synthetic neural data is **not** a substitute for testing this question.

### RQ3 · Cross-subject generalisation
- **Question.** What proportion of perceptual or neural odour representation
  is shared across individuals?
- **Method.** Leave-one-subject-out evaluation; Procrustes or hyperalignment
  versus no alignment; RSA between subjects.
- **Baseline.** Predicting each subject from the population mean.

### RQ4 · Uncertainty
- **Question.** Can models tell us *when* they do not know: novel chemistry,
  idiosyncratic perceivers?
- **Metrics.** Calibration (coverage of predictive intervals), selective
  prediction curves.

### RQ5 · Representation compression
- **Question.** What is the lowest-dimensional representation that keeps
  perceptual discriminability, measured as held-out RSA with human similarity
  judgements?

### RQ6 · Cross-modal representation
- **Question.** Do the representational principles from RQ1–5 transfer to
  taste, touch or temperature?
- **Rule.** Transfer is *tested* for each modality and never assumed.
  Results that do not transfer are reported.

### RQ7 · Digital sensory encoding and decoding (simulation)
- **Question.** If representations are sent through noisy or compressed
  channels, how does perceptual fidelity degrade?
- **Scope.** Pure simulation over learned representations, using
  `noetica.communication`. No device or stimulation component.

## Cross-cutting standards

Every thread follows [CONTRIBUTING.md](../CONTRIBUTING.md): pre-registered
metrics, baselines on identical splits, grouped splits, bootstrap confidence
intervals, a recorded `RunRecord`, and documented limitations.
