# Smashcima experiments

Experiment names are for the base models:

- `smc-gmpp-s1` = smashcima with mpp glyphs
- `smc-gomni-s1` = smashcima with OmniOMR glyphs
- `smc-gboth-s1` = smashcima with both glyph sets
- `smc-nosmash` = smashcima is not used in training

Where `s1`, `s2`, `s3` means how many times the smashcima data is used. And `nosmash` means zero-times, but then the glyph type does not make sense, so it's also omitted.

Then for Elona's models:

- `smcel-...` instead of `smc-...` = smashcima Elona

Then for models with OmniOMR dataset in training (which cannot be cross-validated):

- `smc-...-withomni` = OmniOMR used in training

Then for models without Dolores in training (to see whether Dolores, not Smashcima, is what teaches the model the handwritten look):

- `smcnod-...` instead of `smc-...` = smashcima, no Dolores (plain, rendered and smashcima Dolores are all removed from training; validation and test sets stay the same)

For the fine-tuned models are names:

- Just fine-tuned `-ft-e15` then `-ft-ebest` (best fine-tuning epoch)
- K-cross-validated fine-tuned `-k5i0-ft-ebest` (k = fold count, i = zero-based fold index)

This is a listing of names that actually exist (planned or trained):

```yaml
# compare omniomr
smc-nosmash
smc-nosmash-withomni

smc-gboth-s1
smc-gboth-s2
smc-gboth-s3
smc-gboth-s4

smc-gboth-s1-withomni
smc-gboth-s2-withomni
smc-gboth-s3-withomni
smc-gboth-s4-withomni

# no dolores
smcnod-nosmash
smcnod-gboth-s1
smcnod-gboth-s2

smcnod-nosmash-withomni
smcnod-gboth-s1-withomni
smcnod-gboth-s2-withomni

# dolores page subsets (smc-dol-{0,100,200,500,724}p-...), see smashcima-dolores.md
```

Solo-staff only, `solo26` zeus architecture. Only train portions of datasets for training.

We want Dolores in the training mix because we want to see how Smashcima helps even when we have authentic handwritten data in the training mix. Not including Dolores would likely make Smashcima look better than it is, because Smashcima would then become the only source of the "handwritten look".

The two-step setup derived in ICDAR 2026 is:

1. Train base model
2. Fine-tune base model on OmniOMR

Dataset **training slice** sizes in samples, numbers loaded from pickle and reported by zeus at the start of training are bold:

- OLiMPiC Synthetic `24197` (now **`22036`**)
- Dolores **`6294`**
- Dolores Rendered `6294?` (actually **`6031`** due to rendering issues)
- OmniOMR **`695`**
- OmniOMR Rendered `695?` (actually **`693`** due to rendering issues)
- OLiMPiC Smashcima **`21019`** (average over the 4 copies, which range from 20988 to 21035)
- Dolores Smashcima **`6022`** (average over the 8 copies, which range from 5999 to 6034)
- OmniOMR Smashcima **`660`** (average over the 8 copies, which range from 656 to 663)

> **Note:** After olimpic export was corrected (grandstaff unzipping with key signatures), the number of exported training samples dropped from 24197 to 22036.

For training time, we want to compare data, not get the best model. So we will base our training time off of the old zeus 2024 model, which was trained for 7507000 training samples (this is the same setup `ayce` used for the 200 epochs calculation). So to get our epoch count, simply sum up the number of samples in one epoch and divide:

```
epochs = ceil(7507000 / {samples in one epoch})
```


## Ratios of data in an epoch (or a batch) for base model training

- BD = born digital (MuseScore rendered)
- TS = typeset (printed, then scanned)
- HW = handwritten (scanned)
- SC = smashcima synthetic handwritten

```mermaid
pie showData title ayce (for reference)
    "[BD] OLiMPiC Synthetic (train)" : 24197
    "[BD] Dolores Rendered (train+val)" : 7852
    "[BD] OmniOMR Rendered (train)" : 695
    "[TS] OLiMPiC Scanned (val)" : 2352
    "[HW] Dolores (train+val)" : 7852
    "[HW] OmniOMR (train)" : 695
```

> AYCE sample numbers differ because it's an older export of olimpic, plus the rendered samples are not measured, just estimated.

```mermaid
pie showData title smc-nosmash
    "[BD] OLiMPiC Synthetic (train)" : 22036
    "[BD] Dolores Rendered (train)" : 6031
    "[HW] Dolores (train)" : 6294
```

```
EPOCHS: smc-nosmash
samples in epoch: 22036+6031+6294 = 34361
epochs = ceil(7507000 / 34361)
epochs = 219
```

```mermaid
pie showData title smc-gboth-s1
    "[BD] OLiMPiC Synthetic (train)" : 22036
    "[BD] Dolores Rendered (train)" : 6031
    "[HW] Dolores (train)" : 6294
    "[SC] OLiMPiC Smashcima (train)" : 21019
    "[SC] Dolores Smashcima 2x (train 2x)" : 12044
```

```
EPOCHS: smc-gboth-s1
samples in epoch: 22036+6031+6294+21019+12044 = 67424
epochs = ceil(7507000 / 67424)
epochs = 112
```

```mermaid
pie showData title smc-gboth-s2
    "[BD] OLiMPiC Synthetic (train)" : 22036
    "[BD] Dolores Rendered (train)" : 6031
    "[HW] Dolores (train)" : 6294
    "[SC] OLiMPiC Smashcima 2x (train 2x)" : 42038
    "[SC] Dolores Smashcima 4x (train 4x)" : 24088
```

```
EPOCHS: smc-gboth-s2
samples in epoch: 22036+6031+6294+42038+24088 = 100487
epochs = ceil(7507000 / 100487)
epochs = 75
```

```mermaid
pie showData title smc-gboth-s3
    "[BD] OLiMPiC Synthetic (train)" : 22036
    "[BD] Dolores Rendered (train)" : 6031
    "[HW] Dolores (train)" : 6294
    "[SC] OLiMPiC Smashcima 3x (train 3x)" : 63057
    "[SC] Dolores Smashcima 6x (train 6x)" : 36132
```

```
EPOCHS: smc-gboth-s3
samples in epoch: 22036+6031+6294+63057+36132 = 133550
epochs = ceil(7507000 / 133550)
epochs = 57
```

```mermaid
pie showData title smc-gboth-s4
    "[BD] OLiMPiC Synthetic (train)" : 22036
    "[BD] Dolores Rendered (train)" : 6031
    "[HW] Dolores (train)" : 6294
    "[SC] OLiMPiC Smashcima 4x (train 4x)" : 84076
    "[SC] Dolores Smashcima 8x (train 8x)" : 48176
```

```
EPOCHS: smc-gboth-s4
samples in epoch: 22036+6031+6294+84076+48176 = 166613
epochs = ceil(7507000 / 166613)
epochs = 46
```

```mermaid
pie showData title smc-nosmash-withomni
    "[BD] OLiMPiC Synthetic (train)" : 22036
    "[BD] Dolores Rendered (train)" : 6031
    "[BD] OmniOMR Rendered (train)" : 693
    "[HW] Dolores (train)" : 6294
    "[HW] OmniOMR (train)" : 695
```

```
EPOCHS: smc-nosmash-withomni
samples in epoch: 22036+6031+693+6294+695 = 35749
epochs = ceil(7507000 / 35749)
epochs = 210
```

```mermaid
pie showData title smc-gboth-s1-withomni
    "[BD] OLiMPiC Synthetic (train)" : 22036
    "[BD] Dolores Rendered (train)" : 6031
    "[BD] OmniOMR Rendered (train)" : 693
    "[HW] Dolores (train)" : 6294
    "[HW] OmniOMR (train)" : 695
    "[SC] OLiMPiC Smashcima (train)" : 21019
    "[SC] Dolores Smashcima 2x (train 2x)" : 12044
    "[SC] OmniOMR Smashcima 2x (train 2x)" : 1320
```

```
EPOCHS: smc-gboth-s1-withomni
samples in epoch: 22036+6031+693+6294+695+21019+12044+1320 = 70132
epochs = ceil(7507000 / 70132)
epochs = 108
```

```mermaid
pie showData title smc-gboth-s2-withomni
    "[BD] OLiMPiC Synthetic (train)" : 22036
    "[BD] Dolores Rendered (train)" : 6031
    "[BD] OmniOMR Rendered (train)" : 693
    "[HW] Dolores (train)" : 6294
    "[HW] OmniOMR (train)" : 695
    "[SC] OLiMPiC Smashcima 2x (train 2x)" : 42038
    "[SC] Dolores Smashcima 4x (train 4x)" : 24088
    "[SC] OmniOMR Smashcima 4x (train 4x)" : 2640
```

```
EPOCHS: smc-gboth-s2-withomni
samples in epoch: 22036+6031+693+6294+695+42038+24088+2640 = 104515
epochs = ceil(7507000 / 104515)
epochs = 72
```

```mermaid
pie showData title smc-gboth-s3-withomni
    "[BD] OLiMPiC Synthetic (train)" : 22036
    "[BD] Dolores Rendered (train)" : 6031
    "[BD] OmniOMR Rendered (train)" : 693
    "[HW] Dolores (train)" : 6294
    "[HW] OmniOMR (train)" : 695
    "[SC] OLiMPiC Smashcima 3x (train 3x)" : 63057
    "[SC] Dolores Smashcima 6x (train 6x)" : 36132
    "[SC] OmniOMR Smashcima 6x (train 6x)" : 3960
```

```
EPOCHS: smc-gboth-s3-withomni
samples in epoch: 22036+6031+693+6294+695+63057+36132+3960 = 138898
epochs = ceil(7507000 / 138898)
epochs = 55
```

```mermaid
pie showData title smc-gboth-s4-withomni
    "[BD] OLiMPiC Synthetic (train)" : 22036
    "[BD] Dolores Rendered (train)" : 6031
    "[BD] OmniOMR Rendered (train)" : 693
    "[HW] Dolores (train)" : 6294
    "[HW] OmniOMR (train)" : 695
    "[SC] OLiMPiC Smashcima 4x (train 4x)" : 84076
    "[SC] Dolores Smashcima 8x (train 8x)" : 48176
    "[SC] OmniOMR Smashcima 8x (train 8x)" : 5280
```

```
EPOCHS: smc-gboth-s4-withomni
samples in epoch: 22036+6031+693+6294+695+84076+48176+5280 = 173281
epochs = ceil(7507000 / 173281)
epochs = 44
```

Musical-content-wise the ratios stay fixed:

- 64% for OLiMPiC
- 32% for Dolores
- 4% for OmniOMR

Style-wise the `[BD]` and `[HW]` sample counts are fixed (not ratio) and `[SH]` increases to take up larger and larger share of all samples presented to the model.

This is to control for the language model effect. We want to only measure changes in visual appearance, not musical content.

The `[HW]` samples get also rendered by smashcima to keep the content ratios fixed.


### Without Dolores (`smcnod`)

Same as the `smc` counterparts above, just with all Dolores training data removed (plain, rendered, smashcima). The training time stays at 7507000 samples, so the epoch counts go up.

```mermaid
pie showData title smcnod-nosmash
    "[BD] OLiMPiC Synthetic (train)" : 22036
```

```
EPOCHS: smcnod-nosmash
samples in epoch: 22036 = 22036
epochs = ceil(7507000 / 22036)
epochs = 341
```

```mermaid
pie showData title smcnod-gboth-s1
    "[BD] OLiMPiC Synthetic (train)" : 22036
    "[SC] OLiMPiC Smashcima (train)" : 21019
```

```
EPOCHS: smcnod-gboth-s1
samples in epoch: 22036+21019 = 43055
epochs = ceil(7507000 / 43055)
epochs = 175
```

```mermaid
pie showData title smcnod-gboth-s2
    "[BD] OLiMPiC Synthetic (train)" : 22036
    "[SC] OLiMPiC Smashcima 2x (train 2x)" : 42038
```

```
EPOCHS: smcnod-gboth-s2
samples in epoch: 22036+42038 = 64074
epochs = ceil(7507000 / 64074)
epochs = 118
```

```mermaid
pie showData title smcnod-nosmash-withomni
    "[BD] OLiMPiC Synthetic (train)" : 22036
    "[BD] OmniOMR Rendered (train)" : 693
    "[HW] OmniOMR (train)" : 695
```

```
EPOCHS: smcnod-nosmash-withomni
samples in epoch: 22036+693+695 = 23424
epochs = ceil(7507000 / 23424)
epochs = 321
```

```mermaid
pie showData title smcnod-gboth-s1-withomni
    "[BD] OLiMPiC Synthetic (train)" : 22036
    "[BD] OmniOMR Rendered (train)" : 693
    "[HW] OmniOMR (train)" : 695
    "[SC] OLiMPiC Smashcima (train)" : 21019
    "[SC] OmniOMR Smashcima 2x (train 2x)" : 1320
```

```
EPOCHS: smcnod-gboth-s1-withomni
samples in epoch: 22036+693+695+21019+1320 = 45763
epochs = ceil(7507000 / 45763)
epochs = 165
```

```mermaid
pie showData title smcnod-gboth-s2-withomni
    "[BD] OLiMPiC Synthetic (train)" : 22036
    "[BD] OmniOMR Rendered (train)" : 693
    "[HW] OmniOMR (train)" : 695
    "[SC] OLiMPiC Smashcima 2x (train 2x)" : 42038
    "[SC] OmniOMR Smashcima 4x (train 4x)" : 2640
```

```
EPOCHS: smcnod-gboth-s2-withomni
samples in epoch: 22036+693+695+42038+2640 = 68102
epochs = ceil(7507000 / 68102)
epochs = 111
```

With Dolores gone, the content ratios are no longer the same as for `smc`: OLiMPiC 100% (or ~94% OLiMPiC and ~6% OmniOMR for `-withomni`).


## Fine tuning

On various size ratios of OmniOMR (to see how much fine-tuning data is needed):

- 0% (no-finetuning, just evaluate the base model directly)
- 20%
- 40%
- 60%
- 80%
- 100% (full 100 pages of OmniOMR; or rather 695 train staves; or rather the K-fold portion)

And we want to do K-fold cross validation, where K=5.

> **Question:**
> Folds over staves or pages?
> A: Definitely over pages! Otherwise we leak "visual style" between folds which will make the model seem like it generalizes better than it really does. We do k-fold to know how well the model generalizes to unseen samples.
> **But what about books then?** There 52 books.
> **But what about different books with same style?** Maybe screw books but keep pages clustered together.
> A: Yes, screw books. Let's be book-INconsistent, which is the default split for OmniOMR and will make it comparable to previous results.

> **Question:**
> Where do I get the validation set for the early stopping?
> A: It's another one of the folds. So we have 5 folds, 1 test, 1 val, 3 train. The test rotates, the val can be the one next to the test (since samples are shuffled) and the rest are training (fine-tuning) samples.


### How does fine-tuning behave for one set of train/val/test split?

Train epochs and watch SER on validation set. When it stops decreasing or plateaus, stop the training and pick the snapshot with the lowest SER.

> That's the theory - go cehck actual graphs from ICDA26 to see how SER behaves.

Yes, we need patience - just because it increases does not mean it reached the minimum. It IS jittery.


CHANGE ZEUS CLI THIS WAY:

Fine-tuning will become a training command. Something like `--early-stopping` with a dataset as argument against which to measure SER. Plus `--stopping-patience` number of epochs to train past latest minimum before giving up. Default patience for experiments should be 10 epochs, but it should NOT be a CLI default.

K-fold dataset splitting with sample-folder-based grouping optionally enabled.

The K-fold training itself is done manually. So far. Because small runs can affor serial execution, but big runs need parallel. And implementing parallel in the CLI is not possible as it reaches into slurm. Instead, have a templated slurm script with 5 folds run in sequence there. And have a separate python script that extracts results into one sample.


POZNÁMKY OD HONZY:
- Chci OmniOMR v trénování i když je malej
- Chci mít smashcima-rendered i Dolores, protože language model balance s olympicem     CHCI FIXOVAT OBSAH A PŘIDÁVAT JEN OBRÁZKY - smashcima se chová jako additional renderer k MuseScore
