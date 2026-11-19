# Olfactory experiments

## EXP-OLF-001 · Molecular → perceptual baseline (RQ1)

**Status: COMPLETE (baseline).** Results: [`results/exp-olf-001/results.md`](results/exp-olf-001/results.md),
written by the run together with `run_record.json` and `per_target.csv`.

| Item | Specification |
| --- | --- |
| Data | `datasets/manifests/keller2016-psychophysics.yaml` (audited, SHA-256 pinned) |
| Inputs | Morgan fingerprints (r=2, 2048 bits) from PubChem SMILES |
| Targets | 23 population-mean ratings per molecule at its higher test concentration: intensity, pleasantness, familiarity and 20 descriptors. Individual-level targets are not yet run |
| Split | 5-fold `group_kfold` grouped by molecule, groups shuffled with the seed |
| Baselines | `MeanBaseline`; `RidgeDecoder` (RidgeCV, α ∈ {0.1 … 1000}) |
| Primary metric | Mean over targets of the out-of-fold Pearson r; 95% bootstrap CI over molecules (1000 resamples) |
| Noise ceiling | Test–retest r of population means over 40 replicate stimulus pairs |
| Config | [`configs/experiments/olfactory_baseline.yaml`](../../configs/experiments/olfactory_baseline.yaml) (v1 plus amendment A1, fixed before the first run) |
| Run | `python experiments/olfactory/run_exp_olf_001.py` (needs extras `chem` and `data`) |

### Summary of the result

- **Ridge vs baseline.** Ridge on Morgan fingerprints predicts held-out
  molecules better than the training-mean baseline. Mean r across targets is
  about 0.38, and MSE is lower than the baseline's with non-overlapping 95% CIs.
- **Pleasantness and intensity.** Among the scales, pleasantness is the most
  predictable target (r ≈ 0.53). Intensity is the least (r ≈ 0.16).

Exact values and intervals are in the generated results file.

### Limitations and caveats (read before citing)

1. **α at the grid edge.** Every fold chose the largest pre-registered α
   (1000), so the regularisation optimum likely lies outside the grid. A
   wider grid has to be a declared follow-up run (EXP-OLF-001b), not a quiet
   edit to this one.
2. **Intensity target is confounded.** Each molecule's dilutions were chosen
   individually, so "higher concentration" is not a fixed physical level.
   This *may* explain the low intensity accuracy. That is a hypothesis and
   has not been tested.
3. **Noise ceiling is rough.** It rests on 40 replicate pairs pooled across
   both concentrations, while the model targets use only the higher one. For
   several descriptors (e.g. WOOD, FLOWER, SWEATY) model r approaches the
   ceiling estimate. That more likely reflects an unstable ceiling than a
   model at its limit.
4. **Population means only.** Individual-level prediction (RQ3-adjacent) has
   not been attempted.
5. **One input representation only.** No learned or graph molecular
   representation has been tried yet. These results are not comparable to
   published challenge leaderboards: the targets, splits and metrics differ.

## EXP-OLF-001b · Widened regularisation grid

**Status: PLANNED.** Same as EXP-OLF-001, but with α ∈ {10⁰ … 10⁶} (log-spaced)
to address limitation 1. It will be reported as a follow-up and kept separate
from the pre-registered result.
