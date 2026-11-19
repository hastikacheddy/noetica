# Literature Review

> **Living document · Phase 1 scaffold.** This review sets out the evidence
> NOETICA builds on. It is a starting point, not a complete survey.
>
> **Verification.** Every reference below is listed in
> [`papers/literature/registry.yaml`](../papers/literature/registry.yaml).
> `scripts/verify_literature.py` checked its DOI, title and year against Crossref
> (the result is in [`verification.json`](../papers/literature/verification.json)).
> A test (`tests/test_repository.py`) fails if any DOI cited in the docs is
> missing from that verified set.
>
> **What the evidence labels mean.**
> **[E]** experimental: new measured data in animals or humans.
> **[C]** clinical: data from human implant or clinical studies, usually with very few participants.
> **[M]** computational: models or analyses of existing data.
> **[R]** review.
> **[P]** position, ethics or policy.
> In each section, *Demonstrated* covers findings backed by data and
> *Open / proposed* covers hypotheses, extrapolations and gaps. A claim under
> *Demonstrated* holds only for the species, setting and sample size of the
> original study.

---

## 1. Human olfactory neural coding

**Demonstrated**

- Mammals have a large family of odorant receptor (OR) genes, which were
  first identified in rat olfactory epithelium
  [E] ([Buck & Axel, 1991](https://doi.org/10.1016/0092-8674(91)90418-X)).
- Odours are coded *combinatorially*. One receptor responds to several
  odorants, and one odorant activates several receptors (mouse olfactory
  sensory neurons) [E] ([Malnic et al., 1999](https://doi.org/10.1016/S0092-8674(00)80581-4)).
- Odour representations in mouse piriform cortex are distributed and show no
  obvious spatial map [E] ([Stettler & Axel, 2009](https://doi.org/10.1016/j.neuron.2009.09.005)).
- In humans, multivoxel fMRI patterns in posterior piriform cortex carry
  information about odour quality categories [E]
  ([Howard et al., 2009](https://doi.org/10.1038/nn.2324)). For a review of
  central odour-object coding, see [Gottfried, 2010](https://doi.org/10.1038/nrn2883) [R].
- Perceptual similarity between odour mixtures can be predicted from their
  structural make-up [M] ([Snitz et al., 2013](https://doi.org/10.1371/journal.pcbi.1003184)).
  Mixtures with different components but similar computed structure can be
  perceived as alike ("olfactory metamers") [E]
  ([Ravia et al., 2020](https://doi.org/10.1038/s41586-020-2891-7)).
- A psychophysics dataset reports 55 participants rating 480 diverse
  molecules on intensity, pleasantness and semantic descriptors [E]
  ([Keller & Vosshall, 2016](https://doi.org/10.1186/s12868-016-0287-2)).
  The DREAM challenge used it to show that some perceptual attributes can be
  predicted from molecular features. Population-average ratings were much
  easier to predict than individual ratings [M]
  ([Keller et al., 2017](https://doi.org/10.1126/science.aal2014)).
- A graph neural network trained on curated odour labels produced a
  "principal odour map". The authors validated it prospectively against a
  trained human panel [M]
  ([Lee et al., 2023](https://doi.org/10.1126/science.ade4401)).

**Open / proposed**

- How many odours humans can tell apart is **unresolved**. The estimate of
  more than one trillion
  ([Bushdid et al., 2014](https://doi.org/10.1126/science.1249168)) is
  highly sensitive to modelling assumptions
  ([Gerkin & Castro, 2015](https://doi.org/10.7554/eLife.08127)).
- No published model maps molecules to *individual* human neural responses
  across a large odour set. This is NOETICA's perceptual→neural thread.
- Concentration, mixtures, adaptation and individual OR genotype are not
  handled well by current structure→percept models.

## 2. Gustatory neural coding

**Demonstrated**

- Taste receptor cells for the basic qualities are well characterised
  [R] ([Chandrashekar et al., 2006](https://doi.org/10.1038/nature05401);
  [Yarmolinsky et al., 2009](https://doi.org/10.1016/j.cell.2009.10.001)).
- In mouse insular cortex, different taste qualities map to spatially
  segregated "hotspots" [E] ([Chen et al., 2011](https://doi.org/10.1126/science.1204076)).
  Optogenetically activating the sweet or bitter cortical field in awake
  mice drove appetitive or aversive behaviour [E]
  ([Peng et al., 2015](https://doi.org/10.1038/nature15763)).

**Open / proposed**

- These cortical findings come from rodents. Whether a comparable
  gustotopic organisation exists in humans, and how fine it is, has not been
  established in the sources reviewed here.
- Flavour depends heavily on smell and other senses (see §4), so "taste" on
  its own is an incomplete target for representation.

## 3. Somatosensory and thermal representation

**Demonstrated**

- Fingertip mechanoreceptor signals carry the information needed to
  manipulate objects [R] ([Johansson & Flanagan, 2009](https://doi.org/10.1038/nrn2621)).
  Low-threshold mechanoreceptor classes are reviewed in
  [Abraira & Ginty, 2013](https://doi.org/10.1016/j.neuron.2013.07.051) [R].
- Thermal transduction: TRPV1 is activated by capsaicin and noxious heat [E]
  ([Caterina et al., 1997](https://doi.org/10.1038/39807)). TRPM8 is the
  principal detector of environmental cold in mice [E]
  ([Bautista et al., 2007](https://doi.org/10.1038/nature05910)).

**Open / proposed**

- Texture, wetness and affective (pleasant) touch involve several receptor
  classes interacting. There is no compact computational representation of
  them yet.

## 4. Multisensory integration

**Demonstrated**

- When humans combine visual and haptic estimates, they weight each by its
  reliability, close to the statistical optimum [E]
  ([Ernst & Banks, 2002](https://doi.org/10.1038/415429a)).
- Single-neuron multisensory integration is reviewed in
  [Stein & Stanford, 2008](https://doi.org/10.1038/nrn2331) [R], and
  flavour perception as a multisensory construct in
  [Spence, 2015](https://doi.org/10.1016/j.cell.2015.03.007) [R].

**Open / proposed**

- Whether reliability-weighted integration holds for chemical senses as
  precisely as for vision and touch is a testable question for NOETICA's
  cross-modal thread.

## 5. Neural population representations

**Demonstrated**

- In monkey motor cortex, movement direction can be read out from a
  population vector [E] ([Georgopoulos et al., 1986](https://doi.org/10.1126/science.3749885)).
- Noise correlations between neurons can raise or lower the information a
  population carries [R] ([Averbeck et al., 2006](https://doi.org/10.1038/nrn1888)).
- Representational similarity analysis (RSA) compares representational
  geometries across measurement types and across species [M]
  ([Kriegeskorte et al., 2008](https://doi.org/10.3389/neuro.06.004.2008)).
- Population-level analysis as a framework: [Saxena & Cunningham, 2019](https://doi.org/10.1016/j.conb.2019.02.002) [R].

## 6. Brain–computer interfaces

**Demonstrated** (motor and communication *output*, not sensory input)

- Review of BCI foundations: [Wolpaw et al., 2002](https://doi.org/10.1016/S1388-2457(02)00057-3) [R].
- A person with tetraplegia controlled a computer cursor and devices through
  an intracortical array [C] ([Hochberg et al., 2006](https://doi.org/10.1038/nature04970)).
- Attempted handwriting [C] ([Willett et al., 2021](https://doi.org/10.1038/s41586-021-03506-2))
  and attempted speech [C] ([Willett et al., 2023](https://doi.org/10.1038/s41586-023-06377-x))
  were decoded into text at high rates. Each study had one participant.

**Open / proposed**

- High-bandwidth BCIs so far *read* motor intent. *Writing* rich sensory
  content into the brain is far less developed (see §10).

## 7. Neural encoding and decoding

**Demonstrated**

- Natural images were identified from human visual-cortex fMRI using
  encoding models [E] ([Kay et al., 2008](https://doi.org/10.1038/nature06713)).
  The encoding/decoding framework is set out in
  [Naselaris et al., 2011](https://doi.org/10.1016/j.neuroimage.2010.07.073) [R].
- Movies [E] ([Nishimoto et al., 2011](https://doi.org/10.1016/j.cub.2011.08.031))
  and continuous language meaning [E]
  ([Tang et al., 2023](https://doi.org/10.1038/s41593-023-01304-9)) were
  approximately reconstructed from fMRI. Tang et al. also report that their
  decoders needed subject-specific training and the participant's cooperation.
- Task-optimised deep networks are useful models of sensory cortex [R]
  ([Yamins & DiCarlo, 2016](https://doi.org/10.1038/nn.4244)).

**Open / proposed**

- Nearly all of this work is in vision, audition and language. Encoding
  models for olfactory cortex at a comparable scale are a gap.

## 8. Artificial sensory perception

**Demonstrated**

- Model noses built from arrays of broadly tuned sensors date to
  [Persaud & Dodd, 1982](https://doi.org/10.1038/299352a0) [E].
  Electronic-nose applications are reviewed in
  [Wilson & Baietto, 2009](https://doi.org/10.3390/s90705099) [R].

**Open / proposed**

- How electronic-nose sensor responses relate to *human perceptual* space is
  largely unexplored. It is a possible bridge for NOETICA's
  molecular→perceptual thread.

## 9. Cross-subject neural representation alignment

**Demonstrated**

- Hyperalignment maps individual subjects' fMRI responses into a common
  high-dimensional space. In ventral temporal cortex, between-subject
  classification after hyperalignment matched within-subject classification
  [M] ([Haxby et al., 2011](https://doi.org/10.1016/j.neuron.2011.08.026)).
  For a review, see [Haxby et al., 2020](https://doi.org/10.7554/eLife.56601) [R].

**Open / proposed**

- Hyperalignment has not been shown for olfactory or gustatory cortex in the
  sources reviewed here. Whether shared odour representations exist across
  people is a core NOETICA question (see [open-problems.md](open-problems.md)).

## 10. Sensory prosthetics

**Demonstrated**

- Cochlear implants with improved processing strategies substantially
  improved speech recognition [C] ([Wilson et al., 1991](https://doi.org/10.1038/352236a0)).
- Touch: intracortical microstimulation (ICMS) served as artificial touch
  feedback in monkeys [E] ([Tabot et al., 2013](https://doi.org/10.1073/pnas.1221113110)).
  Peripheral-nerve stimulation gave sensory feedback to an amputee
  [C] ([Raspopovic et al., 2014](https://doi.org/10.1126/scitranslmed.3006820)).
  ICMS of human somatosensory cortex evoked localised tactile percepts
  [C] ([Flesher et al., 2016](https://doi.org/10.1126/scitranslmed.aaf8083))
  and improved robotic-arm control [C]
  ([Flesher et al., 2021](https://doi.org/10.1126/science.abd0380)).
- Smell: electrically stimulating the olfactory bulb through the ethmoid
  bone elicited smell percepts in some members of a small clinical cohort
  [C] ([Holbrook et al., 2019](https://doi.org/10.1002/alr.22237)).

**Open / proposed**

- All human sensory-stimulation results above come from a handful of
  participants, under clinical protocols with ethics approval and specialist
  oversight. They do **not** amount to a general method for evoking chosen
  percepts. NOETICA does not reproduce or extend stimulation procedures (see
  [ethics-and-safety.md](ethics-and-safety.md)).

## 11. Digital scent and taste technologies

**Demonstrated**

- Qualitative studies of everyday smell experiences have been used to inform
  technology design [E] ([Obrist et al., 2014](https://doi.org/10.1145/2556288.2557008)).
- The possibilities and pitfalls of "digitising" the chemical senses are
  reviewed in [Spence et al., 2017](https://doi.org/10.1016/j.ijhcs.2017.06.003) [R].

**Open / proposed**

- Today's scent and taste displays reproduce a stimulus by releasing a
  chosen chemical or by stimulating the tongue electrically. None of the
  verified literature shows a general, compact *digital code* from which
  arbitrary smells or tastes can be rebuilt.
- *To add after verification:* primary studies on electrical and thermal
  taste stimulation and on olfactory display hardware.

## 12. Neural interface cybersecurity

**Demonstrated / precedent**

- Wireless attacks on an implantable cardiac defibrillator were demonstrated,
  establishing the threat model for implantable medical devices (IMDs) [E]
  ([Halperin et al., 2008](https://doi.org/10.1109/SP.2008.31)).

**Position / policy**

- "Neurosecurity" was proposed as a field: protecting the confidentiality,
  integrity and availability of neural devices [P]
  ([Denning et al., 2009](https://doi.org/10.3171/2009.4.FOCUS0985)).
- Brain-hacking risks and their ethics are discussed in
  [Ienca & Haselager, 2016](https://doi.org/10.1007/s10676-016-9398-9) [P].
  Proposed neuro-rights include mental privacy and mental integrity [P]
  ([Ienca & Andorno, 2017](https://doi.org/10.1186/s40504-017-0050-1)), and
  ethical priorities for neurotechnology and AI are set out in
  [Yuste et al., 2017](https://doi.org/10.1038/551159a) [P].

**Open / proposed**

- There are no domain-specific security standards for systems that would
  *write* sensory content. NOETICA's threat model
  ([ethics-and-safety.md](ethics-and-safety.md)) is a starting point, not a
  validated standard.

---

## Gaps in this review (tracked)

- [ ] Primary olfactory-display and electrical/thermal taste-stimulation papers.
- [ ] Human intracranial olfactory recordings.
- [ ] Shared-response models (SRM) and other alignment methods besides hyperalignment.
- [ ] Odour datasets with neural recordings suitable for perceptual→neural work.
- [ ] Systematic search protocol (databases, query strings, inclusion criteria).
