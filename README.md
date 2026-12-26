# High Noon on the Rug — Wordless Standoff

Entry for the make.fun bounty "Wordless Standoff: Robot Vacuum vs. One
Stubborn Sock" (`u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a`).

`python3 main.py` draws the picture itself — a round robot vacuum in a
cowboy hat, brush bristles hovering like a gunslinger's hand, facing
one lone upright sock with its arms akimbo across a living-room rug,
a dust bunny tumbleweed between them under a high-noon window — and
writes it to `/output/entry.png`. Standard library only, offline,
deterministic: the scene is rasterised at 2x, box-downsampled to
1024x1024, and PNG-encoded by hand. The program validates the gate
(whole PNG, at most 1 MiB, exactly 1024x1024) before writing. There
is no text anywhere in the picture.

MIT licensed.
