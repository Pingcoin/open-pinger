# SPDX-License-Identifier: CERN-OHL-S-2.0
# Open Pinger 0.1.0-alpha. Copyright 2026 Pingcoin.
# Source location: https://github.com/Pingcoin/open-pinger
"""Jaw gap test: the Open Pinger's own two-ridge pads at a few resting gaps, side by side.
Prints as exported. Run with: python jaw_gap_test.py
The STL and 3MF in files/ also have each gap cut into the top as a label."""
from shapely.geometry import box
from shapely.ops import unary_union
import open_pinger as d

GAPS=(.45,.60,.75)
WALL,ARM,BASE,TOP,PAD_Y=2.6,4.9,7,32,27.5

x=WALL; bars=[box(0,2,WALL,TOP)]; centres=[]
for gap in GAPS:
    centres.append(x+ARM); x+=2*ARM
    bars.append(box(x,2,x+WALL,TOP)); x+=WALL
test=d.solid(d.smooth(unary_union(bars+[box(0,0,x,BASE)]),1.2))
for cx,gap in zip(centres,GAPS):
    pads=d.tip(1,d.LOW,0,d.LOW_ARM,1.8)+d.tip(-1,gap-d.LOW,0,d.UP_ARM,1.8)
    test+=pads.mirror((1,0,0)).translate((cx,PAD_Y,0))

if __name__=='__main__':
    d.export(test,'open-pinger-0.1.0-alpha-jaw-gap-test.stl','jaw-gap-test-check.json')
