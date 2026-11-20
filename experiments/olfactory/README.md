# Olfactory experiments

> Commit hashes cited below and in the run records predate a metadata-only
> history rewrite on 2026-11-20. See [docs/commit-hash-map.md](../../docs/commit-hash-map.md)
> for the current equivalents. The trees are byte-identical.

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

## EXP-OLF-002 · RDKit descriptors as input

**Status: COMPLETE.** Results: [`results/exp-olf-002/results.md`](results/exp-olf-002/results.md).
Config: [`configs/experiments/olfactory_descriptors.yaml`](../../configs/experiments/olfactory_descriptors.yaml),
declared in commit `753d6bb` before the run, with reporting rules fixed in advance.

- **Change:** the input is 209 RDKit 2-D descriptors instead of 2048 Morgan
  bits. Eight BCUT2D descriptors were dropped because they are non-finite for
  some molecules, and a signed log1p was applied to every descriptor. The α
  grid is 10⁻² … 10⁶ (shared α). Data, split, seed and evaluation are
  unchanged.
- **Outcome:** mean r is 0.390 [0.355, 0.422], against 0.380 [0.338, 0.416]
  for fingerprints. MSE is 33.6 [31.3, 36.1] against 35.2 [32.7, 37.9]. The
  chosen α is 316 in every fold, inside the grid.
- **Verdict, under the pre-stated rule:** no detectable difference overall,
  because the confidence intervals overlap.

### Per-target observations (exploratory: 23 comparisons, no correction)

- **Different targets favour different inputs.** Descriptors give the higher
  r on 15 of 23 targets.
- **Intensity** is the only target where the two 95% CIs do not overlap:
  r rises from 0.163 [0.077, 0.246] with fingerprints to 0.358
  [0.276, 0.437] with descriptors. Intensity may depend on physical
  properties that descriptors encode directly. That is a hypothesis and has
  not been tested here.
- **GARLIC, FISH and DECAYED** have higher point estimates with descriptors,
  but their CIs overlap. The source study reported that the number of sulfur
  atoms correlates with these three descriptors
  ([Keller & Vosshall, 2016](https://doi.org/10.1186/s12868-016-0287-2)),
  which descriptors capture explicitly.
- **EDIBLE, GRASS, BAKERY, SWEET and FRUIT** have higher point estimates with
  fingerprints, again with overlapping CIs.
- **WARM, WOOD, SWEATY and FLOWER** reach model r above their test–retest
  estimates. This is further evidence that the 40-pair noise ceiling is
  unreliable (limitation 3 of EXP-OLF-001).
- **Possible follow-up:** the two inputs look complementary. A combined
  fingerprint + descriptor input would be a natural next run, which would
  need a new declaration.

## EXP-OLF-003 · Combined fingerprints + descriptors

**Status: COMPLETE.** Results: [`results/exp-olf-003/results.md`](results/exp-olf-003/results.md).
Config: [`configs/experiments/olfactory_combined.yaml`](../../configs/experiments/olfactory_combined.yaml),
declared in commit `a7a3ba6` before the run, with reporting rules fixed in advance.

- **Change:** the 2048 Morgan bits and the 209 RDKit descriptors are joined
  column-wise (2257 features), standardised jointly inside training folds,
  with one shared α on the grid 10⁻² … 10⁶. Data, split, seed and evaluation
  are unchanged.
- **Outcome:**

  | Input | Mean Pearson r [95% CI] | MSE [95% CI] | α |
  | --- | --- | --- | --- |
  | Fingerprints (001) | 0.380 [0.338, 0.416] | 35.2 [32.7, 37.9] | 1000 |
  | Descriptors (002) | 0.390 [0.355, 0.422] | 33.6 [31.3, 36.1] | 316 |
  | Combined (003) | 0.411 [0.373, 0.445] | 33.8 [31.4, 36.2] | 1000 |

- **Verdict, under the pre-stated rule:** no detectable difference against
  either fingerprints or descriptors, because the mean-r CIs overlap both.
  The combined input has the highest point estimate. The chosen α is inside
  the grid.

### Per-target observations (exploratory)

- **No separated targets.** No target's CI separates from either single
  input.
- **Where combined wins.** The combined input has the highest r on 11 of 23
  targets: pleasantness, familiarity, sweet, fruit, spices, burnt, acid,
  musky, ammonia/urinous, grass and chemical.
- **Fingerprint-favoured targets.** On targets that favoured fingerprints
  (edible, bakery, grass), the combined input roughly matches the
  fingerprints.
- **Descriptor-favoured targets.** On targets that favoured descriptors, it
  lands in between: intensity 0.273 (fingerprints 0.163, descriptors 0.358),
  and likewise garlic, fish, decayed and wood. This fits the fingerprint
  columns dominating the shared penalty, the limitation accepted in advance.
  That reading is a hypothesis and has not been tested.

### Note on the comparison method

Every comparison in this series uses CI overlap, which is conservative. Point
estimates rose from 0.380 to 0.390 to 0.411 without any of them meeting that
bar. A paired bootstrap of the difference on the same molecules would be more
sensitive. It would need its own declaration, and out-of-fold predictions
would have to be saved, which the runner does not yet do.

## ANA-OLF-001 · Paired bootstrap comparison of the inputs

**Status: COMPLETE (post-hoc analysis).** Results: [`results/ana-olf-001/results.md`](results/ana-olf-001/results.md).
Config: [`configs/analyses/ana_olf_001_paired.yaml`](../../configs/analyses/ana_olf_001_paired.yaml).
Declared in commit `0c1bd52` before the run, after the 001–003 results had
been seen. Script: [`analysis_paired.py`](analysis_paired.py).

### Method

- **Source of predictions.** The analysis recomputes the out-of-fold ridge
  predictions of EXP-OLF-001 (fingerprints), -002 (descriptors) and -003
  (combined) from their committed configs. It refuses to continue unless the
  recomputed metrics exactly equal each committed `run_record.json`, and all
  three passed.
- **Bootstrap.** A paired percentile bootstrap over molecules (5000
  replicates) scores both inputs on the same resampled molecules.
- **Decision rule.** Three comparisons, so a difference counts as detected
  only if the Bonferroni-adjusted 98.33% CI excludes 0.

### Result (primary metric: mean Pearson r across 23 targets)

| Comparison | Δ mean r | 98.33% CI (adjusted) | Verdict |
| --- | --- | --- | --- |
| descriptors − fingerprints | +0.011 | [−0.021, +0.045] | not detected |
| combined − fingerprints | +0.031 | [+0.020, +0.042] | **combined better** |
| combined − descriptors | +0.020 | [−0.006, +0.044] | not detected |

MSE, the secondary metric, gives the same verdicts. For combined −
fingerprints, Δ MSE is −1.42 [−2.12, −0.74].

### Interpretation

- **Fingerprints vs combined.** Adding descriptors to fingerprints gives a
  small but consistent gain (about +0.03 in mean r). In none of the 5000
  replicates did the combined input fail to beat fingerprints alone. The
  CI-overlap check used in EXP-OLF-003 could not detect this gain.
- **Descriptors vs combined.** The combined input cannot be distinguished
  from descriptors alone.
- **Descriptors vs fingerprints.** Descriptors alone cannot be distinguished
  from fingerprints on average. Per target they differ in both directions,
  and the differences largely cancel.
- **Earlier verdicts.** The CI-overlap verdicts reported for EXP-OLF-002 and
  -003 stand as declared. This analysis adds a more sensitive, post-hoc
  comparison. It does not replace them.

### Exploratory per-target pattern

These are 95% CIs with no correction across 69 comparisons, so about 3 would
be expected to exclude 0 by chance.

- **Descriptors vs fingerprints.** Descriptors are better for intensity,
  fish, garlic, warm, decayed and wood. Fingerprints are better for edible,
  bakery, sweet and grass.
- **Combined vs fingerprints.** The combined input never does detectably
  worse than fingerprints on any target, and is better on 14 of 23.
- **Combined vs descriptors.** The combined input is worse than descriptors
  for intensity and better for edible, bakery, sweet, fruit, spices, acid and
  grass.

### Limitations

1. **Post-hoc design.** EXP-OLF-003 was itself motivated by EXP-OLF-002's
   per-target pattern.
2. **Fixed predictions.** The bootstrap treats the out-of-fold predictions as
   fixed. It captures uncertainty from which molecules are sampled, not from
   refitting with other fold assignments or training sets, so the CIs are
   conditional on this dataset and these folds.
3. **One dataset.** All results come from one dataset (Keller & Vosshall,
   2016), with population-mean targets only.
4. **Run history.**
   - The first run, from the declaration commit, wrote all outputs and then
     crashed while echoing the report to the Windows console.
   - That was fixed without changing the method, and the analysis was re-run.
     The committed history was then reworded (commit messages only, identical
     trees), and the analysis was run once more from `e622188`.
   - All three runs produced identical numbers. The committed outputs come
     from the run at `e622188`.
