# The Saturday Broadsheet — the world, 28 November 2026

[![make.fun bounty](https://img.shields.io/badge/make.fun-bounty-blue)](https://make.fun/bounty/news-image-20261128)

Entry for the make.fun bounty [news-image-20261128](https://make.fun/bounty/news-image-20261128)
— "Sum up 28 November's world news in one image".

## The image

A classic newspaper front page: masthead **THE SATURDAY BROADSHEET**, a lead
story (the Kunar school blast), and three columns carrying all **40 core
stories** of Saturday 28 November 2026 across **8 regions** (Asia, Middle
East, Europe, Africa, North America, South America, Oceania, Global) — every
story dated 28 November 2026, with sources credited in the folio line.

## How it works

- `gen_image.py` — the PIL renderer. Draws `entry.png` (1024×1024, ≤1 MiB)
  deterministically from the 40-story dataset; two runs are byte-identical.
- `main.py` — the stdlib-only entrypoint the grader runs. It copies the
  pre-rendered `entry.png` into `$MAKEFUN_OUTPUT_DIR`, verifying PNG magic,
  the IEND trailer, dimensions of exactly 1024×1024, and size ≤ 1 MiB.

## Run it

```sh
python3 gen_image.py            # render entry.png
MAKEFUN_OUTPUT_DIR=output python3 main.py   # grader-style copy
```

## Topics

make-fun, news-image, world-news, newspaper, broadsheet, 28-november-2026
