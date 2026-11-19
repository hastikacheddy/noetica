# Audit · keller2016-psychophysics

- **Date:** 2026-11-19
- **Auditor:** NOETICA maintainers (AI-assisted, Claude Code)
- **Manifest:** [`datasets/manifests/keller2016-psychophysics.yaml`](../../manifests/keller2016-psychophysics.yaml)
- **Decision:** approved for computational modelling of population-level and individual perceptual ratings.

## Checks

| Check | Result | Evidence |
| --- | --- | --- |
| Primary publication | ✅ | Keller & Vosshall (2016), [doi:10.1186/s12868-016-0287-2](https://doi.org/10.1186/s12868-016-0287-2); full text read via PubMed Central (PMC4977894) |
| Data licence | ✅ CC0-1.0 | Article: "The Creative Commons Public Domain Dedication waiver … applies to the data made available in this article". Article text itself is CC BY 4.0 |
| Ethics basis | ✅ | Rockefeller University IRB, protocol LVO-0780; written informed consent |
| Source file integrity | ✅ / ⚠️ | SHA-256 pinned. Byte size matches the Pyrfume listing. Not yet compared byte-for-byte with the publisher's copy |
| Design matches publication | ✅ | 55 subjects × 1000 stimuli = 55,000 rows; 480 molecules (unique CAS); 40 replicate stimuli = 20 molecules × 2 dilutions |
| Identifier quality | ⚠️ fixed | Two rows have a CAS number in the CID column. Resolved by name with PubChem: isobutyl acetate → CID 8038 (the sheet's CAS 109-19-0 is a typo for 110-19-0), geranylacetone → CID 1549778. Same result as the Pyrfume processing script |
| Personal data | ⚠️ minimised | The file holds de-identified per-subject sex, race, ethnicity and age, plus free-text answers. `noetica.data.keller2016.read_raw` loads neither |
| Leakage hazards | noted | Each molecule appears at 2 dilutions and replicates repeat stimuli. EXP-OLF-001 uses one row per molecule and holds replicates out |

## Missing-data semantics (observed)

- "I can't smell anything" trials (13,711 of 55,000) have intensity and pleasantness blank in every case.
- On detecting trials, intensity is never missing. Each descriptor is blank about 67% of the time, which means the subject did not apply it.
