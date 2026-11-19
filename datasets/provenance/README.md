# Data Provenance Standard (v0.1)

Every dataset used in NOETICA must be fully traceable: where it came from,
under what licence and ethical basis, exactly which bytes were used, and what
is known to be wrong with it.

## Manifest fields

The `noetica.provenance.DatasetManifest` class enforces this schema.

| Field | Required | Rule |
| --- | --- | --- |
| `name`, `version` | yes | `version` is the upstream version or retrieval date |
| `modality` | yes | one of `noetica.provenance.Modality` |
| `origin` | yes | `measured` · `derived` · `predicted` · `synthetic` |
| `description` | yes | what was measured, in whom, how |
| `source_url` | yes | canonical landing page or DOI URL |
| `citation_doi` | if `measured` | DOI of the primary publication |
| `license` | yes | SPDX identifier, or `UNVERIFIED …` while the audit is pending |
| `access` | yes | `public` · `registered` · `restricted` |
| `contains_human_data` | yes | `true` if derived from human participants |
| `ethics_reference` | if human data | approval ID, or the ethics statement of the source publication |
| `retrieved_at` | when downloaded | ISO-8601 date |
| `audit_status` | yes | `pending` → `in_progress` → `approved` / `rejected` |
| `files` | if `approved` | list of `{path, sha256, description}` relative to `datasets/raw/` |
| `known_limitations` | yes (≥1) | biases, noise, sample composition, missingness |

## Rules

1. **Raw is immutable.** Files in `datasets/raw/` are never edited. Every
   transformation is code under `src/` or `experiments/`.
2. **Checksums pin data.** `noetica.provenance.verify_files` must pass before
   any experiment runs.
3. **Origin is never upgraded.** Predicted or synthetic data cannot become
   measured or derived (`OriginTag.derive` enforces this).
4. **Human data.** Restricted-access data is referenced, never mirrored.
   Re-identification attempts are prohibited (threat T2).
5. **Audit trail.** For each approved dataset, add an `audits/<name>.md`
   recording who reviewed it, when, and what was checked: licence, ethics,
   duplicates, overlap with other datasets (for leakage).
