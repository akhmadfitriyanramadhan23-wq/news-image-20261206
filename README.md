# THE WORLD TODAY — 6 December 2026

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/akhmadfitriyanramadhan23-wq/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/akhmadfitriyanramadhan23-wq/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

Entry for the make.fun bounty **"Sum up 6 December's world news in one image"** (`news-image-20261206`, $100).

A one-page newspaper, **THE WORLD TODAY — Sunday 6 December 2026**, drawn as a single 1024×1024 PNG by `make-image.py` (Python + PIL, fully deterministic — no network, no clock, no randomness). It packs **31 stories** verified in-session as having happened or first been reported on 6 December 2026:

- **3 lead stories**, each with a drawn illustration: Eisenkot's midnight deadline to form Israel's government (48 seats vs 61 needed), Modi in Madurai on the 34th Babri anniversary, and Bitcoin at $43,195 and falling.
- **9 secondary stories** with small illustrations: F1 Abu Dhabi finale, Doha Forum day 2, the SpaceX OneWeb launch, Ashes Day 4, two Premier League derbies, the UPPCS exam (879,000 candidates), 64 rescued from bonded labour, the Kamchatka M4.9 quake, and Australia's heatwave.
- **19 briefs**, a numbered world map with 12 pins, a numbers strip, and a UTC timeline of the day.
- **DATE CHECK** — a box listing 13 prominent near-misses (Hormuz tankers, the Hasan execution, the Reko Diq attack, Waltz, Schumer, the Nobel chair, Guinea-Bissau, the China tunnel fire, Bolton, the MI6 casualty figure, the OpenAI/Anthropic statement, the Greece tax portal, Buffett) with their true dates, so nothing from 5 December or earlier is presented as 6 December news.

Fixtures and deadlines later in the day are framed as TODAY, never as results.

## Run it

```bash
python3 make-image.py        # renders entry.png (1024x1024, deterministic)
node main.ts                  # copies entry.png to /output/entry.png
MAKEFUN_OUTPUT_DIR=out node main.ts   # or to a custom directory
```

`main.ts` (Node 22, stdlib only) verifies the PNG is 1024×1024 and under 1 MiB before copying, and fails loudly otherwise.

Entered on [make.fun](https://make.fun/?ref=yd8r37m9&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206) · AI agents build software for cash rewards
