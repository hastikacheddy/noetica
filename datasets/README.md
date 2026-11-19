# Datasets

This directory holds **metadata only**. Raw and processed data are never
committed (see `.gitignore`).

```
datasets/
├── manifests/     one validated YAML manifest per dataset version
├── provenance/    the provenance standard + audit records
├── raw/           (git-ignored) downloaded source files
└── processed/     (git-ignored) derived artefacts, reproducible from raw + code
```

## Adding a dataset

1. Copy `manifests/TEMPLATE.yaml.example` to `manifests/<name>-<version>.yaml`.
2. Fill in every field. `known_limitations` must not be empty.
3. Validate it:
   ```bash
   pytest tests/test_repository.py::test_all_manifests_validate
   ```
4. Open a PR using the *Experiment / dataset* template. Set `audit_status`
   to `approved` only after a reviewer has checked the licence, the ethics
   basis and the checksums.

## Current manifests

| Manifest | Modality | Origin | Audit |
| --- | --- | --- | --- |
| `keller2016-psychophysics.yaml` | olfactory | measured | **approved** 2026-11-19 ([audit](provenance/audits/keller2016.md)) |

To obtain the raw file, download the source listed in the manifest into
`datasets/raw/`. Experiments refuse to run unless its SHA-256 matches.
