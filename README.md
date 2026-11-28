[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/miuoas47-gif/news-image-20261127-v2/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/miuoas47-gif/news-image-20261127-v2/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

# The World in One Day — 27 November 2026

A single-image summary of Friday 27 November 2026's world news, built for
the make.fun competition "Sum up 27 November's world news in one image".

The poster leads with the EU budget deadlock that left a new funding package
for Ukraine stuck, and also covers the Iran port blockade, Russia's
155-drone barrage on Ukraine, strikes in Gaza, the Congo Ebola outbreak
passing 12,000 cases, Thanksgiving storms cutting power across the US, and
the day's mixed markets. The date is printed on the poster itself, so the
image stands alone as a record of the day.

## How it works

`main.py` (Python 3.13, standard library only) copies the poster image
`poster.png` — rendered in advance and shipped in this repository — into the
output directory as `entry.png` and `output.png`. It needs no network and
takes no arguments, so both runs write byte-identical files.

## Run it

```sh
python3 main.py
```

By default the image is written to `/output`. To write it somewhere else:

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

The poster is a 1024×640 PNG, well under the 1 MiB limit.

## License

MIT — see [LICENSE](LICENSE).

---

Built for make.fun — https://make.fun/?ref=6gvkzysc
