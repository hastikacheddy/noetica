## Summary

<!-- What does this PR change, and why? Link the issue. -->

Closes #

## Type

- [ ] Code (package / tooling)
- [ ] Experiment
- [ ] Dataset manifest
- [ ] Documentation / literature

## Engineering checklist

- [ ] `ruff check .`, `ruff format --check .` and `mypy` pass
- [ ] `pytest` passes; new code has tests
- [ ] Heavy dependencies are imported lazily and declared as optional extras

## Scientific checklist

- [ ] No fabricated results, citations or data. Placeholders are clearly marked.
- [ ] New citations are in `papers/literature/registry.yaml` and pass `scripts/verify_literature.py`
- [ ] Data origin (`measured`, `derived`, `predicted`, `synthetic`) is labelled correctly
- [ ] Splits are grouped by the unit of generalisation; no leakage
- [ ] Baseline evaluated on the identical split
- [ ] Seeds and config recorded (`RunRecord`)
- [ ] Uncertainty reported (CIs or predictive intervals)
- [ ] Limitations documented

## Safety checklist

- [ ] No stimulation protocols, device control or self-experimentation guidance
- [ ] No human-subject data committed
