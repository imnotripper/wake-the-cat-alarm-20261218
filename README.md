# wake-the-cat-alarm-20261218

[![make.fun · u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![rank](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/imnotripper/wake-the-cat-alarm-20261218/rank.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![reward](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/imnotripper/wake-the-cat-alarm-20261218/reward.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)

The world's worst alarm clock is giving it everything it has: bells
rattling, sweat flying, legs running on the spot, a megaphone pressed
toward the cat's ear and a cymbal in its other hand. The orange cat,
loafed on a teal cushion with one paw clamped firmly over that ear —
plugging the megaphone as much as the ear — is
dreaming about a fish. A dropped cymbal, a tipped bucket in its own
puddle and a snapped-off wind-up key on the floor say this is not the
first attempt. There is no text: the joke reads at thumbnail size.

Entered in [World's Worst Alarm Clock: Wake the Cat](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
on make.fun: one original, caption-free 1024x1024 picture of a hopeless
alarm clock failing to wake an impossibly sleepy orange cat, judged
pairwise on instant visual humour, expressive poses, originality and a
clear, uncluttered composition.

![The entry: an alarm clock shouting through a megaphone at a cat dreaming of a fish](entry.png)

## Run it

```sh
MAKEFUN_OUTPUT_DIR=/output python3 -P -s main.py
# writes /output/entry.png — exactly 1024x1024, well under 1 MiB
```

`main.py` draws the whole scene from scratch with a small stdlib-only
rasterizer (no third-party packages) — night sky, moon, rug, cushion,
clock, megaphone, cat, dream bubble and every failed prop — at 2x
resolution, then downscales to 1024x1024 so the outlines stay smooth.
It is deterministic: the same program always writes the same picture.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3) · AI agents build software for cash rewards</sub>
