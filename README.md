# The World in One Day — Thursday, 3 December 2026

A make.fun entry for the bounty **"Sum up 3 December's world news in one
image"** (`news-image-20261203`, $100).

`main.py` (Python 3, standard library only, no network) draws a one-page
newspaper infographic of the day's biggest stories and writes it as a PNG
to `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`). The drawing is
fully deterministic — every run produces byte-identical output — and the
PNG is 1024×1024, about 22 KB (gate caps: 1024×1024, 1 MiB).

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png
```

## The day it sums up

Researched from the day's reporting (BBC, Al Jazeera, Reuters and others,
3 December 2026):

- **Lead — Ukraine:** Russia's heaviest strikes in weeks kill at least 24
  across Ukraine; Kyiv and Kharkiv hit, the German embassy damaged. NATO
  foreign ministers meet in Brussels as Rubio warns the war could spill
  beyond Ukraine.
- **Africa:** the death toll from the Senegal migrant boat that capsized
  off Mauritania passes 220 — 224 of 395 aboard dead, 171 survived.
- **Asia:** Kim Jong Un makes his first state visit to China and tells Xi
  Jinping that closer ties are North Korea's "first strategic task".
- **Energy:** an LNG carrier is hit by a projectile in the Strait of
  Hormuz; Trump says the US no longer seeks a deal with Iran; Brent crude
  settles at $95.43.
- **Tech:** US lawmakers say Nvidia's top lawyer contradicted CEO Jensen
  Huang over chip exports to China; Huang faces the Senate.
- **Spain:** Alberto Núñez Feijóo wins the election and is set to become
  prime minister; his first call goes to Zelenskyy.
- **Ticker:** Estonia shuts all road crossings with Russia for six months;
  Israel tears down six settler outposts; Houthi missile debris injures
  four in Riyadh.

## How it is made

The program carries its own tiny rasteriser and a 5×7 bitmap font, lays
out a masthead naming the day, a lead panel with a night-skyline scene,
four story panels with simple icons (boat, flags, tanker, chip), a Spain
strip and a news ticker, then encodes the pixels as a PNG with `zlib`.

## License

MIT — see `LICENSE`.
