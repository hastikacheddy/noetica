# Vision

*Beyond Information. Towards Experience.*

## The long-range question

Digital communication carries *information about* experiences: words, images
and sound waves. NOETICA asks something further out. Could an experience
itself, such as a particular smell, taste, texture or warmth, be represented
precisely enough to compare it across people, compress it, transmit it, and
eventually reconstruct it through a neural interface, with no physical
stimulus present?

We state this aim openly and treat it as a **hypothesis to be tested, not a
capability to be claimed**. Nothing in this repository shows that sensory
experience can currently be transmitted or reconstructed.

## Why it is a scientific question, not science fiction

Each link in the chain has partial empirical support (details in
[literature-review.md](literature-review.md)):

| Link | State of evidence |
| --- | --- |
| Stimulus → percept | Some odour attributes can be predicted from molecular structure, best for population averages. |
| Percept → neural pattern | Encoding models are well developed for vision and language. Chemical senses lag behind. |
| Person A ↔ person B | Neural representational spaces can be aligned across subjects in visual cortex. |
| Neural pattern → percept (writing) | Small clinical studies have evoked touch and rudimentary smell percepts. No general method exists. |

Whether these links **compose**, so that a representation learned at one
link stays meaningful at the next, is unknown. Finding out is NOETICA's work.

## What NOETICA is

- A **computational** research programme on learning shared representations
  of sensory experience, starting with olfaction.
- An **engineering standard** for doing that work reproducibly: provenance,
  baselines, leakage control, uncertainty, verified citations.
- A **forum** for the safety, privacy and security questions this line of
  research raises before the technology exists.

## What NOETICA is not

- Not a neural communication product. Not a medical device.
- Not a source of stimulation protocols. See [ethics-and-safety.md](ethics-and-safety.md).
- Not a repository of results until experiments have actually been run.

## Guiding principles

1. **Evidence before ambition.** Demonstrated findings and proposals are always labelled differently.
2. **Measure what is shared and what is personal.** Individual variation is a finding, not noise.
3. **Never assume transfer.** A method that works for smell is not assumed to work for taste or touch.
4. **Safety by design.** Threat models come before capabilities.
