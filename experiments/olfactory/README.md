# Olfactory experiments

## EXP-OLF-001 · Molecular → perceptual baseline (RQ1)

**Status: PLANNED — not run. No results exist.**

| Item | Specification |
| --- | --- |
| Data | `datasets/manifests/keller2016-psychophysics.yaml` (after audit approval) |
| Inputs | Morgan fingerprints (r=2, 2048 bits), `noetica.encoders.MorganFingerprintEncoder` |
| Targets | (a) population-mean ratings per descriptor; (b) individual ratings, reported separately |
| Split | 5-fold `group_kfold` grouped by **molecule**, so a molecule's concentrations never straddle folds |
| Baselines | `MeanBaseline`; `RidgeDecoder` |
| Primary metric | Mean column-wise Pearson r on held-out molecules, with a bootstrap 95% CI resampled over molecules |
| Secondary | MSE vs baseline; noise ceiling from test–retest replicates where available |
| Config | `configs/experiments/olfactory_baseline.yaml` |
| Output | `RunRecord` JSON + metrics, written by the run |

Hypotheses and success criteria are fixed before the first run. Any later
change is recorded here, with its date.
