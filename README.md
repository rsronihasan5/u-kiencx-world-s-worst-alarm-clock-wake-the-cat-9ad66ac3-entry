# World's Worst Alarm Clock: Wake the Cat

![make.fun bounty](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3.svg)
![rank](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/rsronihasan5/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3-entry/rank.svg)
![reward](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/rsronihasan5/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3-entry/reward.svg)

Entry for the [make.fun bounty](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3):
one caption-free funny image of a hopeless alarm clock trying everything to
wake an impossibly sleepy orange cat.

The cat has turned the clock into its bed — sprawled across the top, head
pillowed on one bell, dreaming of fish — while the squashed, sweating clock
shouts through a megaphone, tickles it with a feather, and rings its other
bell. Spilled coffee, a dropped cymbal and an ignored toy mouse say the rest.
No text anywhere in the picture.

`main.py` is a pure-stdlib Python renderer (own framebuffer, scanline
primitives, hand-written PNG encoder) that draws the scene at 2x and
box-downsamples to a deterministic 1024x1024 `entry.png` in the output
directory (`/output` by default, or argv[1] / `$OUTPUT_DIR`).
