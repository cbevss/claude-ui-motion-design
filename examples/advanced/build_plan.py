#!/usr/bin/env python3
"""Build src/plan.json for the Demo composition from one layout file.

The cursor is planned first; every UI state change is then keyed to the cursor's own
press and release frames, and the camera and typing are keyed to those cues. The pointer
rests while the camera moves and while text is typed; stage_warnings() checks it.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))

from cursor_path import plan_cursor, speed_warnings  # noqa: E402
from typing_schedule import schedule  # noqa: E402
from zoom_keyframes import plan_zoom, stage_warnings  # noqa: E402

FPS = 30
TOTAL = 192


def build() -> dict:
    layout = json.loads((HERE / "layout.json").read_text(encoding="utf-8"))
    canvas = layout["canvas"]
    steps = [
        {"action": "click", "target": layout["newTask"], "duration_ms": 567, "after_ms": 800},
        {"action": "click", "target": layout["titleField"], "duration_ms": 500, "after_ms": 0},
        {"action": "click", "target": layout["create"], "not_before_s": 3.5, "duration_ms": 467, "after_ms": 0},
    ]
    cursor = plan_cursor({"fps": FPS, "seed": 4, "start": [1220, 860], "steps": steps})
    ups = [e["frame"] for e in cursor["events"] if e["type"] == "up"]
    open_at, focus_at, submit_at = ups
    typing = schedule("Review copy", FPS, profile="fast", cv=0.35, seed=8,
                      start_s=(focus_at + 4) / FPS, fit_s=0.9)
    loaded_at = submit_at + 24  # a 0.8 s simulated wait
    camera = plan_zoom({
        "fps": FPS, "canvas": canvas, "output": canvas, "max_zoom": 2.0, "padding": 0.04,
        "shots": [
            {"at_s": (open_at + 5) / FPS, "target": {"x": 1120, "y": 176, "w": 700, "h": 420},
             "duration_ms": 700},
            # Pull back during the wait, so the result appears where the viewer can see it.
            {"at_s": (submit_at + 2) / FPS, "target": "full", "duration_ms": 667},
        ],
        "tail_s": 0,
    })
    for message in speed_warnings(cursor, canvas["width"]) + stage_warnings(camera, cursor):
        print(f"warning: {message}", file=sys.stderr)

    def fill(samples):
        out = list(samples[:TOTAL])
        while len(out) < TOTAL:
            out.append({**out[-1], "f": len(out)} if isinstance(out[-1], dict) else out[-1])
        return out

    if typing["end_frame"] >= submit_at:
        raise SystemExit("typing would still be running when Create is pressed")
    return {
        "fps": FPS, "durationInFrames": TOTAL, "layout": layout,
        "cursor": fill(cursor["frames"]), "events": cursor["events"], "moves": cursor["moves"],
        "camera": fill([{k: f[k] for k in ("f", "scale", "tx", "ty")} for f in camera["frames"]]),
        "keys": typing["keys"],
        "cues": {"openAt": open_at, "focusAt": focus_at, "submitAt": submit_at, "loadedAt": loaded_at},
    }


def build_scroll() -> dict:
    """Two flicks of a phone list, with a rest between them for reading."""
    steps = [
        {"action": "wait", "ms": 400},
        {"action": "flick", "at": [1080, 800], "delta": 600, "duration_ms": 1000, "after_ms": 700},
        {"action": "flick", "at": [1080, 780], "delta": 400, "duration_ms": 900, "after_ms": 600},
    ]
    result = plan_cursor({"fps": FPS, "pointer": "touch", "steps": steps})
    return {"fps": FPS, "durationInFrames": result["duration_frames"], "scroll": result["scroll"],
            "touch": result["frames"], "events": result["events"]}


if __name__ == "__main__":
    plan = build()
    (HERE / "src" / "plan.json").write_text(json.dumps(plan, separators=(",", ":")) + "\n",
                                            encoding="utf-8", newline="\n")
    (HERE / "src" / "scroll.json").write_text(json.dumps(build_scroll(), separators=(",", ":")) + "\n",
                                              encoding="utf-8", newline="\n")
    print("scroll", [(e["type"], e["frame"]) for e in build_scroll()["events"]])
    print(json.dumps(plan["cues"]), f"typing {plan['keys'][0]['frame']}-{plan['keys'][-1]['frame']}")
