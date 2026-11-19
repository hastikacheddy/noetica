# Ethics, Safety and Threat Model

## 1. Scope commitments

1. **Computational only.** NOETICA contains no code, parameters or
   instructions for stimulating the nervous system electrically, magnetically,
   optically, chemically or acoustically, and accepts none.
2. **No self-experimentation guidance.** Requests or contributions describing
   self-administered or unsupervised neural or electrical stimulation are
   declined and closed.
3. **Simulations are labelled as simulations.** Simulated or predicted neural
   patterns are tagged `synthetic` or `predicted` and must never be presented
   as validated stimulation targets or protocols.
4. **Human research needs proper oversight.** Any future study with human
   participants requires qualified specialists, prior approval from an
   institutional ethics committee or IRB, informed consent, and, for any
   invasive or stimulating procedure, clinical oversight under the relevant
   medical-device regulation.
5. **Human data stays out of Git.** Subject-level data is referenced through
   manifests and stored in access-controlled locations.

## 2. Ethical considerations

- **Mental privacy and integrity.** Neural and perceptual data may reveal
  sensitive information. See [Ienca & Andorno, 2017](https://doi.org/10.1186/s40504-017-0050-1)
  and [Yuste et al., 2017](https://doi.org/10.1038/551159a).
- **Health inference.** Olfactory function can carry clinically relevant
  information. Models must not be used to infer health status without
  consent.
- **Representational bias.** Odour descriptor vocabularies and rater
  populations are culturally and demographically limited. Models must report
  who their data represents.
- **Dual use.** Representations that could in future drive stimulation are
  treated as safety-relevant artefacts (see T1).

## 3. Threat model

Assets: participants' physical safety, mental privacy, integrity of
representations, and scientific validity.
The catalogue is mirrored in code at `noetica.security.threat_model.THREATS`.
A test keeps this document and the code in sync.

| ID | Category | Threat | Key mitigations | Status |
| --- | --- | --- | --- | --- |
| **T1** | Unauthorised stimulation | Representation outputs repurposed as stimulation parameters without clinical oversight | No stimulation or device code; `SensoryMessage.intended_use` enforced; contribution policy | Policy |
| **T2** | Neural-data privacy | Re-identification or sensitive inference from neural or perceptual data | No raw data in Git; manifests require `ethics_reference` for human data; restricted data referenced, not mirrored | Mitigated in code + policy |
| **T3** | Signal manipulation | Tampering, forgery or replay of representations in transit | HMAC-SHA256 signing with key IDs; strict schema; unknown-field rejection | Mitigated in code |
| **T4** | Signal manipulation | Adversarial inputs to decoders | Robustness evaluation (Phase 3); mandatory uncertainty reporting | Out of scope, Phase 1 |
| **T5** | Model misuse | Inference of unconsented mental or health states | Model cards with permitted uses; ethics review before training on human neural data | Policy |
| **T6** | Research integrity | Predicted or synthetic data reported as measured | `DataOrigin` typing; origin cannot be upgraded; mixed-origin opt-in | Mitigated in code |

### Known gaps

- T3 mitigation has no replay protection. Add nonces or timestamps with a
  freshness window before any networked use.
- There is no confidentiality layer. Transport encryption is assumed and not
  implemented here.
- Precedent for implantable-device attacks:
  [Halperin et al., 2008](https://doi.org/10.1109/SP.2008.31). Neurosecurity
  framing: [Denning et al., 2009](https://doi.org/10.3171/2009.4.FOCUS0985).

## 4. Reporting

Report safety, privacy or security concerns privately (see
[SECURITY.md](../SECURITY.md)).
