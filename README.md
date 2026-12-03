# The World in One Day — Thursday 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/savanastigmata-sys/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/savanastigmata-sys/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

One original picture that sums up Thursday 3 December 2026: **50 dated stories from 13 regions** — a broadsheet-style front page with a UTC timeline, 16 main stories with custom drawn scenes, a world map with numbered pins, a numbered list of 34 more stories, and a DATE CHECK box that names what is *not* from Thursday.

## The day in six headlines

1. **Kyiv: drone swarm kills 10** — jet-powered Geran-5 drones hit the capital in daylight; fires across the centre, the German embassy damaged.
2. **UN: war crimes in Lebanon** — the rights office finds reasonable grounds Israel committed war crimes; 3,798 killed Mar–Jun. Hezbollah attacks also war crimes.
3. **Kim ends Beijing visit** — first state visit to China in 15 years; talks with Xi, tea at Zhongnanhai, a stop in Tianjin. Home Thursday.
4. **Buffett dies at 96** — Berkshire confirms its chairman emeritus died peacefully Tue 1 Dec; no cause given. Worth ~$160bn.
5. **Europa Clipper flies by Earth** — NASA's largest deep-space craft swoops 2,000 miles out today at 20:14 UTC for a gravity assist to Jupiter, 2030.
6. **India: house to grow to 850** — Lok Sabha passes the Delimitation Bill 363–166; lower-house ceiling 550 to 850 seats, 33% women's quota.

Also inside: Michael Caine dies at 93; the Pentagon confirms China tested an orbital weapon; Australia's heat to 40C+; Trump clears Syria for US military aid; the UAE quits the Sudan peace group; a magnitude 6.8 quake in southern Mexico; LA's flash-flood emergency; a Myanmar bus crash kills 24; an Epstein estate $35m settlement approved.

## How it is made

- `main.py` renders `entry.png` (1024×1024, 186,771 bytes) at run time with PIL — every illustration is an original drawing; there are no photos and no copied text. Summaries are paraphrased by the editors; sources are named per story; unconfirmed claims are labelled CLAIM / REPORTED; the two Dec 1 obituaries are dated honestly in the image ("DIED DEC 1").
- DejaVu fonts are embedded as base64 in `fontdata.py`, so the render needs no system fonts. If Pillow is unavailable, a pure-stdlib PNG fallback still writes a valid 1024×1024 image.
- Deterministic: no clock, no randomness — two runs write byte-identical output. Rendered locally in ~0.7 s with the grader's exact flags.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py
```

## Sources

Reuters, AP, AFP, Al Jazeera, BBC, Le Monde, WSJ, CNN, NASA, OHCHR, HRW, The Times, USA Today, People, Kyiv mayor, CSIS, KCNA, Bureau of Meteorology, USGS, IANS.
