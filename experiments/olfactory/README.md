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

1. **α at the grid edge — resolved by EXP-OLF-001b.** Every fold chose the
   largest pre-registered α (1000). The declared follow-up below widened the
   grid to 10⁶. α = 1000 was again chosen in every fold, now as an interior
   point, so the original result was not an artefact of the grid edge.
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

**Status: COMPLETE (post-hoc follow-up).** Results: [`results/exp-olf-001b/results.md`](results/exp-olf-001b/results.md).
Config: [`configs/experiments/olfactory_baseline_wide_alpha.yaml`](../../configs/experiments/olfactory_baseline_wide_alpha.yaml),
declared in commit `138420b` before the run.

- **Change:** the only difference from EXP-OLF-001 is the ridge α grid,
  widened from {0.1 … 1000} (5 values) to 10⁰ … 10⁶ (13 half-decade steps).
- **Outcome:** every fold again chose α = 1000. That value is now bracketed
  by 316 and 3,162 rather than sitting at the edge. Because the same α was
  chosen, every metric is identical to EXP-OLF-001: mean r 0.380
  [0.338, 0.416], MSE 35.2 [32.7, 37.9].
- **Conclusion:** EXP-OLF-001 stands as reported. The ridge baseline was not
  under-regularised by the grid choice.
- **Remaining caveats:**
  - The optimum is only resolved to half-decade precision.
  - `RidgeCV` selects one α shared by all 23 targets. Per-target α
    (`alpha_per_target=True`) has not been tried, and some targets may
    prefer different regularisation.

## EXP-OLF-001c · Per-target regularisation

**Status: COMPLETE (post-hoc follow-up).** Results: [`results/exp-olf-001c/results.md`](results/exp-olf-001c/results.md).
Config: [`configs/experiments/olfactory_baseline_per_target_alpha.yaml`](../../configs/experiments/olfactory_baseline_per_target_alpha.yaml),
declared in commit `d0e6f97` before the run, with reporting rules fixed in advance.

- **Change:** the only difference from EXP-OLF-001b is that each target gets
  its own α (`alpha_per_target=True`). The α is chosen by leave-one-out
  inside the training folds only.
- **Outcome:** mean r is 0.371 [0.330, 0.407], against 0.380 [0.338, 0.416]
  for a shared α. MSE is 35.1 [32.6, 37.8] against 35.2 [32.7, 37.9].
- **Verdict, under the pre-stated rule:** no detectable difference, because
  the confidence intervals overlap.
- **Chosen α:** values range from 316 to 3,162 across targets, and no target
  chose a value at either end of the grid. The noisier or less predictable
  targets (INTENSITY, COLD, WARM) leaned towards stronger regularisation.
- **Per-target accuracy:** no target's r improved. Several fell slightly, for
  example GARLIC (0.502 → 0.468) and DECAYED (0.371 → 0.323). A plausible
  reason, not tested: α is selected to minimise squared error rather than
  correlation, and choosing 23 values from about 380 training molecules adds
  selection noise.
- **Conclusion:** the shared-α ridge from EXP-OLF-001 remains the reference
  baseline.
- **Caveat:** CI overlap is a conservative test. A paired bootstrap of the
  difference on the same molecules would be more sensitive. It was not part
  of the declared rule, so it has not been computed here.
