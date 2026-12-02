# Language model experiments

A side experiment to the [Smashcima experiments](smashcima.md). It tests how much the *musical content* of the training data (the "language model" the decoder learns) matters, independent of visual appearance.

Experiment names:

- `lm-dolores` = trained only on Dolores Rendered
- `lm-olimpic` = trained only on OLiMPiC Synthetic


## Hypothesis

Both models are trained on born-digital (MuseScore rendered) images only, so the visual style of the training data is the same. The only thing that differs is the music itself:

- Dolores contains simple monophonic music.
- OLiMPiC contains complex piano music (chords, multiple voices, dense beaming, ...).

We expect:

- `lm-olimpic` to be better overall.
- `lm-dolores` to be fine on Dolores Rendered, but to struggle on OLiMPiC Synthetic, because it never saw music this complex.

The main comparison is the 2x2 table of both models evaluated on the Dolores Rendered and OLiMPiC Synthetic test sets. Both are born-digital, so this isolates the content effect. The other evaluation datasets (OmniOMR, Dolores scanned, OLiMPiC Scanned) are evaluated too, for completeness and comparability with `smc`.

> **Note:** `lm-olimpic` has exactly the same training setup as `smcnod-nosmash` (same data, same epoch count). It is kept as a separate experiment name so this family is self-contained, but the two runs should come out about the same, up to training noise.


## Setup

Solo-staff only, `solo26` zeus architecture, `--input-subdivisions Staves`. Only train portions of datasets for training. Same augmentation, batch size, learning rate and schedule as `smc`. The validation and test datasets are the same as for `smc`. No fine-tuning on OmniOMR, these are base models only.

Training time is the same as for `smc`: 7507000 training samples (see [smashcima.md](smashcima.md)), so:

```
epochs = ceil(7507000 / {samples in one epoch})
```

Training slice sizes (from [smashcima.md](smashcima.md)):

- OLiMPiC Synthetic **`22036`**
- Dolores Rendered **`6031`**

```mermaid
pie showData title lm-dolores
    "[BD] Dolores Rendered (train)" : 6031
```

```
EPOCHS: lm-dolores
samples in epoch: 6031 = 6031
epochs = ceil(7507000 / 6031)
epochs = 1245
```

```mermaid
pie showData title lm-olimpic
    "[BD] OLiMPiC Synthetic (train)" : 22036
```

```
EPOCHS: lm-olimpic
samples in epoch: 22036 = 22036
epochs = ceil(7507000 / 22036)
epochs = 341
```

Evaluation frequency: `smc` evaluates every 10 epochs, which is every ~220k to ~340k training samples. `lm-olimpic` keeps 10 epochs (~220k samples). For `lm-dolores` the epochs are much shorter, so it evaluates every 40 epochs (~241k samples) to keep a comparable number of evaluations (31 instead of 124).


## Caveats

- **Dataset size differs.** Dolores Rendered has ~3.7x fewer unique training samples than OLiMPiC Synthetic. Both models see the same total number of samples, but `lm-dolores` sees each one ~3.7x more often, so it may also overfit more. A worse `lm-dolores` is therefore not purely a content effect. If this matters, a control is to subsample OLiMPiC Synthetic to 6031 samples.
  - We still keep the full training time for `lm-dolores` (it is not shortened to account for the smaller dataset). Overfitting can be checked directly: the dev sets are evaluated every 40 epochs, so overfitting would show up as Dolores Rendered validation SER rising late in training. Also, overfitting would hurt `lm-dolores` on Dolores Rendered too, so if it does well on Dolores Rendered test, overfitting does not explain its poor OLiMPiC score.
- **Rendering differs slightly.** Both are MuseScore renders, but they were produced by different pipelines (OLiMPiC Synthetic comes from the MusiCorpus export, Dolores Rendered was rendered by us), so layout, scale and staff width may still differ somewhat.
