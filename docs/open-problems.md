# Open Problems

These are problems we believe are unsolved, ordered from tractable to
fundamental. Each says what progress would look like. Contributions are
welcome as issues using the *Research question* template.

## Tractable now (computational, public data)

1. **Individual vs population prediction.** Why are individual odour ratings
   so much harder to predict than averages
   ([Keller et al., 2017](https://doi.org/10.1126/science.aal2014))? How much
   of the gap is label noise and how much is real perceptual difference?
   *Progress:* noise-ceiling-corrected performance for each subject.
2. **Concentration and mixtures.** Structure→percept models mostly treat a
   molecule as one stimulus. *Progress:* models that take concentration as
   input and are evaluated on held-out molecules.
3. **Calibrated uncertainty on novel chemistry.** *Progress:* predictive
   intervals with nominal coverage on scaffold-split test sets.
4. **Descriptor vocabulary dependence.** Different datasets use different
   odour words. *Progress:* a shared latent space evaluated by cross-dataset
   transfer.

## Requires new or restricted data

5. **Shared olfactory neural representations across people.** Is there an
   olfactory counterpart to visual-cortex hyperalignment
   ([Haxby et al., 2011](https://doi.org/10.1016/j.neuron.2011.08.026))?
6. **Perceptual → neural mapping for chemical senses** at the scale reached
   in vision ([Kay et al., 2008](https://doi.org/10.1038/nature06713)).

## Fundamental

7. **Sufficiency.** Even with a perfect predictive model of neural responses,
   is a representation enough to *reconstruct* the experience? The
   computational tools here cannot answer this (assumption A5).
8. **Cross-modal generality.** Is there a modality-independent "grammar" of
   sensory representation, or are the senses fundamentally different?
9. **Identity and privacy.** If experiences become representable, who owns
   the representation, and how is mental privacy protected
   ([Ienca & Andorno, 2017](https://doi.org/10.1186/s40504-017-0050-1))?
