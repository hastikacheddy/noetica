<div align="center">

# NOETICA

**Beyond Information. Towards Experience.**

*A computational research programme on learning shared representations of human sensory experience.*

[![CI](https://github.com/hastikacheddy/noetica/actions/workflows/ci.yml/badge.svg)](.github/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%2B-3b4a5a)
![Status](https://img.shields.io/badge/status-phase%201%20%C2%B7%20foundations-6b7b8c)
![License](https://img.shields.io/badge/license-MIT-8a9aaa)

</div>

---

> **Status and scope.** NOETICA is an *exploratory* research initiative. It is
> **not** a working neural communication technology, it controls no devices,
> and it contains **no stimulation protocols**. No experimental results have
> been produced yet; nothing in this repository should be read as a claim that
> sensory experience can currently be transmitted or reconstructed.

## The question

Can a sensory experience — the smell of cut grass, the taste of salt, the
warmth of a hand — be described by a *computational representation* precise
enough to compare across people, compress, transmit, and eventually map onto
neural activity?

Pieces of this question already have empirical footing. Odour perception can
be partially predicted from molecular structure ([Keller et al., 2017](https://doi.org/10.1126/science.aal2014);
[Lee et al., 2023](https://doi.org/10.1126/science.ade4401)). Neural
representational spaces can be aligned across individuals
([Haxby et al., 2011](https://doi.org/10.1016/j.neuron.2011.08.026)).
Intracortical microstimulation has evoked localised tactile percepts in a
participant with implanted arrays, under clinical-trial oversight ([Flesher et al., 2016](https://doi.org/10.1126/scitranslmed.aaf8083)).
Whether these fragments compose into a general theory of sensory
representation is an open problem — and the subject of this programme.

## Research programme

**Learning Shared Representations of Human Sensory Experiences**, starting with
olfaction:

| Thread | Question |
| --- | --- |
| Molecular → perceptual | How well can perceptual descriptors be predicted from molecular structure, and where does prediction fail? |
| Perceptual → neural | Can perceptual embeddings predict measured neural responses to odours? |
| Cross-subject | What is shared across individuals, and what is idiosyncratic? |
| Uncertainty | How confident should we be in each prediction, per molecule and per person? |
| Compression | What is the minimal representation that preserves perceptual discriminability? |
| Cross-modal | Do representational principles transfer between senses — *tested, never assumed*? |

See [docs/research-agenda.md](docs/research-agenda.md) and
[docs/roadmap.md](docs/roadmap.md).

## Architecture

```mermaid
flowchart LR
    subgraph DATA["Data layer"]
        M["Dataset manifests<br/>+ provenance"]
        O{{"DataOrigin<br/>measured · predicted<br/>synthetic · derived"}}
    end

    subgraph REP["Representation layer"]
        ENC["encoders<br/>molecular · perceptual"]
        R["representations<br/>SensoryRepresentation"]
        AL["alignment<br/>Procrustes · RSA"]
    end

    subgraph MODEL["Modelling layer"]
        DEC["decoders<br/>mean baseline · ridge"]
        NM["neural_models<br/>response + uncertainty"]
    end

    subgraph EVAL["Evaluation layer"]
        SP["grouped splits<br/>leakage checks"]
        MET["metrics<br/>bootstrap CIs"]
        RR["RunRecord<br/>seed · config · env"]
    end

    subgraph EXCH["Exchange layer (simulation only)"]
        COM["communication<br/>SensoryMessage"]
        SEC["security<br/>HMAC integrity · threat model"]
    end

    M --> O --> ENC --> R
    R --> AL --> R
    R --> DEC --> MET
    R --> NM --> MET
    SP --> DEC
    SP --> NM
    MET --> RR
    R --> COM --> SEC
```

Full description: [docs/architecture.md](docs/architecture.md).

## Repository map

```
docs/            vision, agenda, foundations, literature review, ethics, roadmap
research/        per-modality research notes (olfactory, gustatory, somatosensory, ...)
src/noetica/     the Python package
datasets/        manifests and provenance records — never raw data
experiments/     pre-registered experiment specifications and run records
configs/         experiment configurations (YAML)
papers/          verified literature registry, manuscripts, figures
scripts/         maintenance tools (e.g. DOI verification)
tests/           unit and integration tests
```

## Quick start

```bash
git clone https://github.com/hastikacheddy/noetica.git
cd noetica
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest
```

Optional extras: `chem` (RDKit), `deep` (PyTorch), `graph` (PyG),
`neuro` (MNE), `tracking` (MLflow), `hf` (Hugging Face).

```python
import numpy as np
from noetica.provenance import DataOrigin, Modality
from noetica.representations import SensoryRepresentation
from noetica.alignment import ProcrustesAligner

rng = np.random.default_rng(0)
a = SensoryRepresentation(
    rng.normal(size=(50, 8)), modality=Modality.OLFACTORY, origin=DataOrigin.SYNTHETIC
)
```

## Engineering standards

- **Reproducible** — every run records seed, config hash, environment and git commit.
- **Provenanced** — every dataset has a validated manifest; raw data never enters Git.
- **Baselined** — every model is reported against a trivial baseline on the same split.
- **Leak-free** — splits are grouped by molecule / subject / session.
- **Honest about origin** — measured, predicted, synthetic and derived data are typed and kept apart.
- **Verified citations** — every DOI in the literature review is machine-checked against Crossref.

## Ethics and safety

NOETICA is computational. Any future work involving human participants
requires qualified specialists, institutional ethics approval and appropriate
clinical oversight. The repository includes a threat model covering
unauthorised sensory stimulation, neural-data privacy and malicious signal
manipulation: [docs/ethics-and-safety.md](docs/ethics-and-safety.md).

## Contributing and citing

- [CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [SECURITY.md](SECURITY.md)
- Cite via [CITATION.cff](CITATION.cff) (GitHub's *Cite this repository* button).

<div align="center"><sub>NOETICA — from the Greek <i>noētikos</i>, "of the mind".</sub></div>
