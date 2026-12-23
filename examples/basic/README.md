# Basic: one cursor plan and its speed

Demonstrates a two-click cursor performance at 60 fps: a long move to a button, then a move to a small target.

From the repository root:

```bash
python scripts/cursor_path.py examples/basic/plan.json -o examples/basic/out/path.json
python examples/basic/plot.py
```

The plot needs matplotlib.

Expected: 176 frames and 2 presses; moves of 1000 ms (peak 2841 px/s) and 950 ms (peak 1887 px/s); `examples/basic/out/cursor-velocity.png` showing two bowed paths and two symmetric speed humps, each followed by a rest and a press.

Status: Tested with Python 3.13.14 and matplotlib 3.11.2.
