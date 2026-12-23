# Open Pinger

A coin pinger you can 3D print in one piece. It holds a coin by its centre and taps the rim, so it can ring.

![The Open Pinger in carbon black, holding a 1 oz Silver Eagle](images/carbon.webp)

**This is version 0.1.0-alpha.** It has been checked by calculation, but not yet printed or tried with real coins. Try an ordinary coin first, and look for marks before you use a valuable one.

## Print it

| File | Use |
|---|---|
| [open-pinger-0.1.0-alpha.3mf](files/open-pinger-0.1.0-alpha.3mf) | Printing, with the settings below |
| [open-pinger-0.1.0-alpha.stl](files/open-pinger-0.1.0-alpha.stl) | Any slicer |
| [open-pinger-0.1.0-alpha.step](files/open-pinger-0.1.0-alpha.step) | CAD |
| [open-pinger-0.1.0-alpha-jaw-gap-test.3mf](files/open-pinger-0.1.0-alpha-jaw-gap-test.3mf) | A small test to print first ([STL](files/open-pinger-0.1.0-alpha-jaw-gap-test.stl)) |

| Setting | Value |
|---|---|
| Material | Plain PETG, not carbon fibre filled |
| Layer height | 0.2 mm |
| Walls | 4 |
| Infill | 25% |
| Supports | None |
| Position | On its side, small tab facing up |

Print the jaw gap test first. The pinger's two pads rest 0.45 mm apart, and the test shows whether your printer keeps them apart at 0.45, 0.60 and 0.75 mm. If only a wider gap comes out clean, change `GAP` in `open_pinger.py` and build it again.

## Use it

| 1 | 2 | 3 | 4 |
|---|---|---|---|
| ![Squeezing the grips](images/step-1.webp) | ![The jaws holding a coin](images/step-2.webp) | ![The thumb on the tab](images/step-3.webp) | ![The striker at the rim](images/step-4.webp) |
| Squeeze to open the jaws. | Add a coin and let go. | Slide your thumb down to push the tab to its stop. | Slip off. The striker flicks up and taps the rim. |

It is designed for coins from 1/10 oz to 2 oz, 16 to 51 mm across. Some coins may get a second, lighter tap.

The thin sections bend with every use. Stop if you see white marks or cracks. A good ping is one check, not proof, so weigh and measure the coin too.

## Change it

The whole shape comes from one Python file. All sizes are in millimetres.

```sh
pip install -r requirements.txt
python open_pinger.py    # writes the STL
python jaw_gap_test.py   # writes the jaw gap test
```

| In `open_pinger.py` | Changes |
|---|---|
| `GAP` | How far apart the pads rest |
| `LEFT_HANDED` | Moves the thumb tab to the other side |
| `LEAF` | How thick the striker's spring is |
| `WEB` | How thick the section that opens the jaws is |

Changing `LEAF` or `WEB` changes how hard the plastic works, so test the new part before you rely on it.

## Licence

The design files are under [CERN-OHL-S 2.0](LICENSE). You can make, change and sell the pinger. If you share a changed version, share its source under the same licence.

This text and the pictures are under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), except the coins shown.
