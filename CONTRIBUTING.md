# Contributing to NOETICA

Thank you for considering a contribution. NOETICA is a research programme
first and a codebase second, so contributions are judged on scientific rigour
as much as on code quality.

## Ground rules

1. **No fabrication.** Never commit invented results, citations, datasets or
   figures. Placeholders must be visibly labelled as such (`TODO`, `PLANNED`,
   `NOT YET RUN`).
2. **Provenance or it didn't happen.** Every dataset needs a manifest in
   `datasets/manifests/` that passes validation (see
   [datasets/provenance/README.md](datasets/provenance/README.md)).
3. **Label data origin.** Every array that enters a model is tagged
   `measured`, `predicted`, `synthetic` or `derived`
   (`noetica.provenance.DataOrigin`). Mixing origins requires an explicit
   opt-in.
4. **Baselines first.** A new model is not merged without a baseline evaluated
   on the identical split.
5. **No leakage.** Splits are grouped by the unit of generalisation (molecule,
   subject, session). Use `noetica.evaluation.splits`.
6. **Seeds and configs recorded.** Every experiment run emits a
   `noetica.reproducibility.RunRecord`.
7. **Computational scope only.** No stimulation protocols, device firmware or
   instructions for applying energy to the nervous system. See
   [docs/ethics-and-safety.md](docs/ethics-and-safety.md).
8. **No human-subject data in Git.** Ever. Use access-controlled storage and
   reference it from a manifest.

## Citations

Add new references to [`papers/literature/registry.yaml`](papers/literature/registry.yaml)
with a DOI, then run:

```bash
python scripts/verify_literature.py
```

The script checks every DOI, title and year against Crossref. Only references
that verify may be cited in `docs/`. Classify each one by `evidence`
(`experimental`, `clinical`, `computational`, `review`, `position`) so
that the docs can tell demonstrated findings apart from proposals.

## Development setup

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"            # add ,chem for RDKit features
pre-commit install
```

Before pushing:

```bash
ruff check . && ruff format --check .
mypy
pytest
```

## Workflow

1. Open an issue first (research question, experiment proposal or bug) using
   the templates.
2. Branch from `main`: `feat/…`, `fix/…`, `exp/…`, `docs/…`.
3. Keep PRs focused; fill in the PR template's scientific checklist.
4. At least one maintainer review is required. Experiment PRs additionally
   need a reviewer to re-run the config from a clean checkout.

## Experiments

An experiment directory (`experiments/<domain>/<name>/`) contains:

- `README.md` — hypothesis, pre-registered metrics, baselines, status;
- a config in `configs/`;
- results **only** as produced by a run, alongside the `RunRecord` JSON.

Negative and null results are welcome and should be reported as such.

## Style

- Python ≥ 3.11, full type hints, `mypy --strict` clean.
- NumPy-style docstrings stating shapes, units and assumptions.
- Heavy dependencies (PyTorch, RDKit, MNE, MLflow) are imported lazily inside
  the function that needs them.
