#!/usr/bin/env python3
"""Plot the path and speed of a planned cursor. Needs matplotlib."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))

from cursor_path import plan_cursor  # noqa: E402


def main() -> int:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("error: this plot needs matplotlib (python -m pip install matplotlib)", file=sys.stderr)
        return 2
    plan = json.loads((HERE / "plan.json").read_text(encoding="utf-8"))
    result = plan_cursor(plan)
    frames, fps = result["frames"], result["fps"]
    speed = [0.0] + [math.dist((a["x"], a["y"]), (b["x"], b["y"])) * fps for a, b in zip(frames, frames[1:])]
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.6, 3.6), dpi=100)
    left.plot([f["x"] for f in frames], [f["y"] for f in frames], ".-", ms=3, color="#3b6cff")
    for step in plan["steps"]:
        t = step["target"]
        left.add_patch(plt.Rectangle((t["x"], t["y"]), t["w"], t["h"], fill=False, color="#555555"))
    left.set(xlim=(0, plan["canvas"]["width"]), ylim=(plan["canvas"]["height"], 0), aspect="equal",
             title="one dot per frame at 60 fps")
    right.plot([i / fps for i in range(len(speed))], speed, color="#3b6cff")
    for event in result["events"]:
        if event["type"] == "down":
            right.axvline(event["frame"] / fps, color="#c0392b", lw=1)
    right.set(title="speed (red: mouse down)", xlabel="seconds", ylabel="px/s")
    figure.tight_layout()
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "out" / "cursor-velocity.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(target)
    for move in result["moves"]:
        print(f"ID {move['id_bits']:.2f} bits, {move['duration_ms']:.0f} ms, "
              f"peak {move['peak_speed_px_s']:.0f} px/s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
