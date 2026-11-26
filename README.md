# news-image-20261125 — b6 dense

[![make.fun](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/akbare12/news-25-b6-dense/rank.svg)](https://make.fun/bounty/news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/akbare12/news-25-b6-dense/reward.svg)](https://make.fun/bounty/news-image-20261125)

One image summing up the world's news of Wednesday 25 November 2026:
50 stories across 10 regions, drawn in code.

## What's inside

- **Hero trio:** Trump hits 14 partners with new tariffs (China 20%) ·
  Kospi crashes 6.2% as chip stocks rout · First foreign astronaut
  boards China's Tiangong station (Shenzhou-24).
- **12 cards:** Houthi strikes on Ras Tanura / Riyadh, two tankers hit
  mines in Hormuz, Gaza, the Cairo tanker fire (31 dead), all 76
  Cartagena hostages freed, the Bogor gold mine flood (9 dead, 17
  trapped), the Australia–Solomon Islands treaty, the Iowa blast,
  Abrego Garcia in Madrid, Nvidia on downgrade watch, the Macy's
  parade delayed a first time in 100 years, US Q3 growth at 4.3%.
- **ALSO:** 35 more stories, numbered 16–50, each with a certainty
  letter (C confirmed, R reported, CL claim).
- **Map:** world map with numbered pins for stories 1–15.
- **DATE CHECK:** events from other days that were left out
  (Huawei verdict, Chen Jining probe, PIF Tower strike — all 24 Nov).

## License

MIT. See [LICENSE](LICENSE).

## How it is built

`gen.py` (Pillow) renders `entry.png` deterministically at build
time. `main.py` is standard-library only: it copies `entry.png` to
`MAKEFUN_OUTPUT_DIR/entry.png`, because the grader runs with the
standard library only and no network.

## Run

```sh
python3 gen.py
MAKEFUN_OUTPUT_DIR=out python3 main.py
```
