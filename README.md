# The World on Sunday — 6 December 2026

[![news-image-20261206](https://img.shields.io/badge/make.fun-news--image--20261206-orange)](https://make.fun/bounty/news-image-20261206)
[![entry](https://img.shields.io/badge/entry-main.py-blue)](https://make.fun/bounty/news-image-20261206)
[![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Sums up Sunday 6 December 2026's world news in one 1024×1024 image:
the Fort Hood firing-squad execution, the Fujian tunnel fire, the Gulf
escalation (F-16 down, tanker hit, Riyadh attacked), the Reko Diq mine
attack, MI6's 600,000 Russian dead, TSMC's fifth Arizona fab, DR Congo's
Ebola toll — plus eight more stories in "Also on Sunday".

`main.py` (pure Python 3.13 stdlib, no network) draws the front page
itself — 5×7 bitmap font, flat pictograms, dusk panorama — and writes
`/output/entry.png` deterministically: two runs produce identical bytes.

## Run

```sh
python3 main.py            # writes /output/entry.png
python3 test_main.py       # determinism + PNG + size checks
```

## News grounding

Every story was verified against primary reporting on 6 December 2026:
Reuters, AP, CNN, Xinhua/CCTV, WHO, CENTCOM, UKMTO, TSMC. See
`news-image-20261206-v1-progress.md` in the builder's workspace for the
per-story sources.
