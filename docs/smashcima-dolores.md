# Smashcima vs. Dolores experiments

A follow-up to the [Smashcima experiments](smashcima.md). It asks: **how many pages of authentic handwritten data does one need to annotate to make Smashcima obsolete?**

Think of someone who cannot use Dolores (e.g. because its license is non-commercial) and has to annotate their own handwritten pages instead. Should they synthesize Smashcima data, or annotate more pages, and how many?


## Motivation

Results of the previous experiments (base models, OmniOMR test SER):

- `smc-nosmash` vs. `smc-gboth-s1`: Smashcima helps a little.
- `smc-nosmash-withomni` vs. `smc-gboth-s1-withomni`: Smashcima **hurts**.
- `smcnod-nosmash` vs. `smcnod-gboth-s1`: Smashcima helps (as it did with Dolores).
- `smcnod-nosmash-withomni` vs. `smcnod-gboth-s1-withomni`: Smashcima **still helps** (a little).

Independently of this, training with OmniOMR is overall better than fine-tuning on it, so the `-withomni` setting is the realistic one.

So in the `-withomni` setting, Smashcima helps with no Dolores, but not with full Dolores (724 pages). Somewhere in between, Dolores outcompetes Smashcima. These experiments look for that point by training on progressively more Dolores pages.


## Experiments

Names are `smc-dol-{N}p-{nosmash|gboth-s1}{-withomni}`, where `N` is the number of Dolores train pages used for training:

- `0p` = no Dolores, same as `smcnod-...`
- `100p`, `200p`, `500p` = random subsets of Dolores train pages
- `724p` = full Dolores train split, same as plain `smc-...`

The rest of the name means the same as in [smashcima.md](smashcima.md). That gives 5 x 4 = 20 experiments:

```yaml
smc-dol-0p-nosmash
smc-dol-100p-nosmash
smc-dol-200p-nosmash
smc-dol-500p-nosmash
smc-dol-724p-nosmash

smc-dol-0p-gboth-s1
smc-dol-100p-gboth-s1
smc-dol-200p-gboth-s1
smc-dol-500p-gboth-s1
smc-dol-724p-gboth-s1

smc-dol-0p-nosmash-withomni
smc-dol-100p-nosmash-withomni
smc-dol-200p-nosmash-withomni
smc-dol-500p-nosmash-withomni
smc-dol-724p-nosmash-withomni

smc-dol-0p-gboth-s1-withomni
smc-dol-100p-gboth-s1-withomni
smc-dol-200p-gboth-s1-withomni
smc-dol-500p-gboth-s1-withomni
smc-dol-724p-gboth-s1-withomni
```

The two variant families serve different purposes:

- **Without OmniOMR**, Dolores is the only source of authentic handwritten data. Smashcima is expected to help everywhere. We want to see by how much, and how this shrinks as Dolores grows.
- **With OmniOMR** (`-withomni`) is the realistic setting. Here we want to find the page count at which Dolores outcompetes Smashcima, i.e. where the `gboth-s1-withomni` curve crosses the `nosmash-withomni` curve.

The `0p` and `724p` experiments have exactly the same setup as the already trained `smcnod-...` and `smc-...` models. They are trained again on purpose: the pair of runs gives an idea of the noise in the SER values.

All `smc-dol-...` experiments use `--seed 43`. Every earlier experiment uses the zeus default, 42. The seed controls weight initialization, data shuffling and augmentation. With the same seed, a repeated run would differ only by GPU nondeterminism, which would likely underestimate the run-to-run variance. The whole family shares one seed so it stays consistent.

Two runs per setup is only a rough noise estimate: 8 differences in total, not a proper standard deviation. If the Smashcima advantage near the crossing point is about as small as these differences, run more seeds for those setups.

Everything else is the same as in [smashcima.md](smashcima.md): solo staves, `solo26` architecture, the same augmentation, learning rate, dev and test sets, and the same budget of 7507000 training samples. Base models only, no fine-tuning.


## Dolores page subsets

Dolores has 724 train pages in the MusiCorpus `splits.json`, but only **692** of them have solo-staff samples. The other 32 contain only grandstaves, so they never made it into `datasets/dolores`. The subsets are sampled from these 692 pages, while the `724p` name refers to the full train split (all the useful 692 pages).

The subsets are created by [`scripts/dolores_page_subsets.py`](../scripts/dolores_page_subsets.py) as `samples.train-{N}p.txt` files (see [prepare-datasets.md](prepare-datasets.md)). The pages are chosen at random with a fixed seed. The subsets are nested (100p is in 200p, which is in 500p), so a larger subset only adds pages. This makes the curve smoother than independent random draws.

The same subsets are used for plain Dolores, Dolores Rendered and Dolores Smashcima, so that the musical content stays fixed and Smashcima only adds images, as in `smc`.

Pages are sampled from all of Dolores, so even 100 pages cover many writers. Someone annotating their own collection would probably have fewer writers and more consistent handwriting. We accept this.


## Training slice sizes

Numbers per subset, in samples:

| Subset | Pages | Dolores | Dolores Rendered | Dolores Smashcima (per copy) |
| --- | --- | --- | --- | --- |
| `100p` | 100 | **`910`** | **`866`** | `871`? |
| `200p` | 200 | **`1801`** | **`1731`** | `1723`? |
| `500p` | 500 | **`4602`** | **`4406`** | `4403`? |
| `724p` | 692 | **`6294`** | **`6031`** | **`6022`** (average over copies) |

The bold Dolores and Dolores Rendered numbers are exact: they are the line counts of the subset files and the existing `_rendered.png` images, which give exactly the 6294 and 6031 pickle sizes for the full split. The Dolores Smashcima subset sizes are estimated as `ceil(dolores_samples * 6022 / 6294)`, because the Smashcima datasets exist only on the cluster. Verify them with `scripts/count_pickle_samples.py` once the subsets are pickled. An error of a few samples changes the epoch count by at most 1.

The other datasets are unchanged: OLiMPiC Synthetic **`22036`**, OLiMPiC Smashcima **`21019`**, OmniOMR **`695`**, OmniOMR Rendered **`693`**, OmniOMR Smashcima **`660`** per copy.


## Epoch counts

```
epochs = ceil(7507000 / {samples in one epoch})
```

Order of the terms: OLiMPiC Synthetic, Dolores Rendered, OmniOMR Rendered, Dolores, OmniOMR, OLiMPiC Smashcima, Dolores Smashcima 2x, OmniOMR Smashcima 2x (only those present).

```
EPOCHS: smc-dol-0p-nosmash
samples in epoch: 22036 = 22036
epochs = 341

EPOCHS: smc-dol-100p-nosmash
samples in epoch: 22036+866+910 = 23812
epochs = 316

EPOCHS: smc-dol-200p-nosmash
samples in epoch: 22036+1731+1801 = 25568
epochs = 294

EPOCHS: smc-dol-500p-nosmash
samples in epoch: 22036+4406+4602 = 31044
epochs = 242

EPOCHS: smc-dol-724p-nosmash
samples in epoch: 22036+6031+6294 = 34361
epochs = 219
```

```
EPOCHS: smc-dol-0p-gboth-s1
samples in epoch: 22036+21019 = 43055
epochs = 175

EPOCHS: smc-dol-100p-gboth-s1
samples in epoch: 22036+866+910+21019+1742 = 46573
epochs = 162

EPOCHS: smc-dol-200p-gboth-s1
samples in epoch: 22036+1731+1801+21019+3446 = 50033
epochs = 151

EPOCHS: smc-dol-500p-gboth-s1
samples in epoch: 22036+4406+4602+21019+8806 = 60869
epochs = 124

EPOCHS: smc-dol-724p-gboth-s1
samples in epoch: 22036+6031+6294+21019+12044 = 67424
epochs = 112
```

```
EPOCHS: smc-dol-0p-nosmash-withomni
samples in epoch: 22036+693+695 = 23424
epochs = 321

EPOCHS: smc-dol-100p-nosmash-withomni
samples in epoch: 22036+866+693+910+695 = 25200
epochs = 298

EPOCHS: smc-dol-200p-nosmash-withomni
samples in epoch: 22036+1731+693+1801+695 = 26956
epochs = 279

EPOCHS: smc-dol-500p-nosmash-withomni
samples in epoch: 22036+4406+693+4602+695 = 32432
epochs = 232

EPOCHS: smc-dol-724p-nosmash-withomni
samples in epoch: 22036+6031+693+6294+695 = 35749
epochs = 210
```

```
EPOCHS: smc-dol-0p-gboth-s1-withomni
samples in epoch: 22036+693+695+21019+1320 = 45763
epochs = 165

EPOCHS: smc-dol-100p-gboth-s1-withomni
samples in epoch: 22036+866+693+910+695+21019+1742+1320 = 49281
epochs = 153

EPOCHS: smc-dol-200p-gboth-s1-withomni
samples in epoch: 22036+1731+693+1801+695+21019+3446+1320 = 52741
epochs = 143

EPOCHS: smc-dol-500p-gboth-s1-withomni
samples in epoch: 22036+4406+693+4602+695+21019+8806+1320 = 63577
epochs = 119

EPOCHS: smc-dol-724p-gboth-s1-withomni
samples in epoch: 22036+6031+693+6294+695+21019+12044+1320 = 70132
epochs = 108
```

The `0p` and `724p` epoch counts match the `smcnod-...` and `smc-...` counts in [smashcima.md](smashcima.md).
