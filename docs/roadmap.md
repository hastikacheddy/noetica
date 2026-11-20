# Roadmap

Status key: ✅ done · 🔄 in progress · ⬜ planned

## Phase 1 — Foundations (current)

- ✅ Repository initialisation, governance and CI
- ✅ Research vision, agenda, scientific foundations
- ✅ Literature review structure with machine-verified citations
- ✅ Data provenance standard and manifest validation
- ✅ Package skeleton: representations, encoders, decoders, alignment, neural models, communication, security, evaluation
- ✅ Unit and integration tests (synthetic data only)
- ⬜ Systematic literature-search protocol (see review gaps)

## Phase 2 — Olfactory data and baselines (in progress)

- 🔄 Audit public olfactory datasets: licence, access, provenance, overlap and duplicate molecules (Keller 2016 ✅ approved; others pending)
- 🔄 Pin approved datasets with checksummed manifests (Keller 2016 ✅)
- 🔄 Molecular representations: Morgan fingerprints ✅; RDKit descriptors ✅ (EXP-OLF-002); graph representations (PyG) where justified ⬜
- ⬜ Perceptual representations: descriptor spaces and population vs individual targets
- 🔄 Baseline experiments (RQ1) with molecule-grouped CV, bootstrap CIs and noise ceilings (EXP-OLF-001 ✅; follow-ups 001b ✅, 001c ✅; EXP-OLF-002 descriptors ✅; EXP-OLF-003 combined ✅; ANA-OLF-001 paired comparison ✅)
- ⬜ MLflow experiment tracking

**Milestone M2:** a reproducible RQ1 baseline report, null results included.

## Phase 3 — Multimodal learning, neural prediction, uncertainty

- ⬜ Multimodal representation learning (structure + perception)
- ⬜ Neural response prediction (RQ2), only if a suitable dataset is found in Phase 2
- ⬜ Cross-subject generalisation (RQ3)
- ⬜ Calibrated uncertainty (RQ4); adversarial robustness (threat T4)

## Phase 4 — Cross-modal and communication simulations

- ⬜ Cross-modal transfer tests: gustatory, somatosensory, thermal (RQ6)
- ⬜ Compression and channel simulations of sensory codes (RQ5, RQ7)
- ⬜ Reproducible manuscripts in `papers/manuscripts/`

## Out of scope at every phase without ethics approval and clinical partners

- Any human neural recording or stimulation
- Any device integration
