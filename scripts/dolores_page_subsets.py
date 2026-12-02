"""
Writes page subsets of the Dolores train split, used by the smc-dol
experiments (see docs/smashcima-dolores.md).

For each page count N it writes samples.train-{N}p.txt with all the staves of
N randomly chosen train pages. The subsets are nested (100p is in 200p, which
is in 500p) and deterministic (fixed seed). Pages are sampled from the pages
that have solo-staff samples (692 of the 724 MusiCorpus train pages, the other
32 contain only grandstaves).

The same subset files are written into every given dataset folder, so that
plain, rendered and Smashcima Dolores all contain the same music. Only the
standard library is used, so it runs in any python 3 environment.

Run from the repository root:

    python3 scripts/dolores_page_subsets.py \\
        datasets/dolores \\
        datasets/dolores-smc-gboth

Then pickle the subsets (as for the full train split), e.g.:

    zeus pickle datasets/dolores/samples.train-100p.txt
    zeus pickle --image-suffix '_rendered' --benevolent datasets/dolores/samples.train-100p.txt
    zeus pickle --image-suffix '_copy1' --benevolent datasets/dolores-smc-gboth/samples.train-100p.txt
"""

import argparse
import random
from pathlib import Path

PAGE_COUNTS = [100, 200, 500]
SEED = 42


def read_samples(path: Path) -> list[str]:
    return [line.strip() for line in path.read_text().splitlines() if line.strip()]


def page_of(sample: str) -> str:
    # samples/<page>/Staves_N
    return sample.split("/")[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "datasets", nargs="+", type=Path,
        help="Dataset folders, the first one defines the train samples"
    )
    args = parser.parse_args()

    train_samples = read_samples(args.datasets[0] / "samples.train.txt")
    pages = sorted(set(page_of(s) for s in train_samples))
    random.Random(SEED).shuffle(pages)
    print(f"{len(pages)} train pages, {len(train_samples)} train samples")

    for dataset in args.datasets:
        dataset_samples = read_samples(dataset / "samples.train.txt")
        if dataset_samples != train_samples:
            raise Exception(f"{dataset} train split differs from {args.datasets[0]}")

    for count in PAGE_COUNTS:
        chosen_pages = set(pages[:count])
        subset = [s for s in train_samples if page_of(s) in chosen_pages]
        for dataset in args.datasets:
            path = dataset / f"samples.train-{count}p.txt"
            path.write_text("".join(s + "\n" for s in subset))
        print(f"{count}p: {len(subset)} samples")


if __name__ == "__main__":
    main()
