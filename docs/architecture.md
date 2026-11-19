# Software Architecture

## Layered design

```mermaid
flowchart TB
    subgraph L0["Foundations"]
        PROV["noetica.provenance<br/>DataOrigin · Modality · DatasetManifest"]
        REPRO["noetica.reproducibility<br/>set_global_seed · config_hash · RunRecord"]
    end
    subgraph L1["Representations"]
        REP["representations<br/>SensoryRepresentation (immutable, origin-tagged)"]
    end
    subgraph L2["Transformations"]
        ENC["encoders<br/>Encoder ABC · MorganFingerprintEncoder (RDKit, lazy)"]
        DEC["decoders<br/>Decoder ABC · MeanBaseline · RidgeDecoder"]
        ALN["alignment<br/>ProcrustesAligner · RSA"]
        NM["neural_models<br/>ResponseModel ABC · BayesianLinearResponseModel"]
    end
    subgraph L3["Evaluation"]
        EV["evaluation<br/>grouped splits · leakage checks · bootstrap CIs"]
    end
    subgraph L4["Exchange (simulation only)"]
        COM["communication<br/>SensoryMessage"]
        SEC["security<br/>HMAC integrity · threat catalogue"]
    end
    PROV --> REP
    REP --> ENC & DEC & ALN & NM
    ENC --> DEC
    DEC --> EV
    NM --> EV
    ALN --> EV
    REPRO --> EV
    REP --> COM --> SEC
```

## Design decisions

| Decision | Rationale |
| --- | --- |
| `SensoryRepresentation` is immutable and carries `origin`, `modality`, `space` and `sample_ids` | Representations from different spaces cannot be silently compared. Rows stay aligned by ID, not position, which supports leakage-safe splits and cross-subject alignment. |
| Model outputs are always `PREDICTED`; origin can never be upgraded | Enforces the rule against reporting predictions as observations. |
| Every `Decoder` has a baseline sibling | Required by the engineering standards. |
| `ResponseModel.predict` returns `(mean, std)` | Uncertainty is part of the interface, not an optional extra. |
| Core dependencies limited to NumPy, SciPy, pandas, scikit-learn and PyYAML | PyTorch, PyG, RDKit, MNE, MLflow and HF are optional extras imported lazily, which keeps CI fast and installation light. |
| Messages carry `intended_use="computational-research-only"` and reject unknown fields | Threat T1/T3 mitigations (see [ethics-and-safety.md](ethics-and-safety.md)). |
| Citations are machine-verified | `scripts/verify_literature.py` plus `tests/test_repository.py` stop unverified DOIs from entering the docs. |

## Data flow for a typical experiment

1. Load a dataset listed in `datasets/manifests/*.yaml`, validated and
   checksum-verified.
2. Build `SensoryRepresentation`s for stimuli and targets, tagged `measured`
   or `derived`.
3. Split with `evaluation.group_train_test_split` or `group_kfold` by the
   unit of generalisation.
4. Fit the baseline and the candidate model on the training rows only.
5. Evaluate with bootstrap CIs and record a `RunRecord`, optionally logged to
   MLflow (`tracking` extra).

## Extension points

- New encoders: subclass `encoders.Encoder`.
- New decoders: subclass `decoders.Decoder` (`_fit`, `_predict`).
- New neural models: subclass `neural_models.ResponseModel`. PyTorch models
  belong in `neural_models/torch_*.py` with lazy imports.
- New modalities: add to `provenance.Modality`. Do not reuse olfactory
  components without a transfer evaluation.
