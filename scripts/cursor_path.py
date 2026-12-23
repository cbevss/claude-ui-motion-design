#!/usr/bin/env python3
"""Plan a believable cursor performance and write one sample per video frame.

Input is a JSON plan (see templates/cursor-plan.json). Output is JSON with per-frame
position and button state, the events (down, up), a scroll track, and one summary per
movement. Movement time follows Fitts' law, speed follows a minimum-jerk profile, the
path bows slightly, and the landing point varies inside the target. Seeded and repeatable.
With "pointer": "touch" there is no travel between targets: x and y are the contact point.
"""
from __future__ import annotations

import argparse
import math
import random
import sys

from motion_core import (FITTS_A_MS, FITTS_B_MS, FLICK_CONTACT, clamp, fitts_ms, flick,
                         index_of_difficulty, load_json, min_jerk, seconds_to_frames, write_json)

ACTIONS = ("move", "click", "double-click", "drag", "scroll", "flick", "wait")
DEFAULTS = {
    "pace": 1.0,            # multiplies the Fitts movement time
    "min_move_ms": 250.0,
    "max_move_ms": 1200.0,
    "settle_ms": 120.0,     # rest on the target before pressing
    "press_ms": 100.0,      # button held down
    "after_ms": 250.0,      # rest after the action
    "bow": 0.06,            # largest sideways bow as a fraction of the distance
    "aim_spread": 0.6,      # landing point stays within this central fraction of the target
}


def bezier(p0, p1, p2, p3, u):
    v = 1.0 - u
    return tuple(v ** 3 * a + 3 * v * v * u * b + 3 * v * u * u * c + u ** 3 * d
                 for a, b, c, d in zip(p0, p1, p2, p3))


class Path2D:
    """A cubic Bezier sampled by arc length, so that progress maps to distance travelled."""

    def __init__(self, start, end, bow: float, samples: int = 512):
        dx, dy = end[0] - start[0], end[1] - start[1]
        nx, ny = -dy, dx  # perpendicular with the same length as the chord
        self.control = (
            start,
            (start[0] + dx / 3 + nx * bow, start[1] + dy / 3 + ny * bow),
            (start[0] + 2 * dx / 3 + nx * bow * 0.6, start[1] + 2 * dy / 3 + ny * bow * 0.6),
            end,
        )
        self.points = [bezier(*self.control, i / samples) for i in range(samples + 1)]
        self.lengths = [0.0]
        for a, b in zip(self.points, self.points[1:]):
            self.lengths.append(self.lengths[-1] + math.dist(a, b))
        self.length = self.lengths[-1]

    def at(self, fraction: float):
        if fraction <= 0.0 or self.length == 0.0:
            return self.points[0]
        if fraction >= 1.0:
            return self.points[-1]
        wanted = fraction * self.length
        low, high = 0, len(self.lengths) - 1
        while high - low > 1:
            mid = (low + high) // 2
            if self.lengths[mid] <= wanted:
                low = mid
            else:
                high = mid
        span = self.lengths[high] - self.lengths[low]
        k = (wanted - self.lengths[low]) / span if span else 0.0
        a, b = self.points[low], self.points[high]
        return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)


def aim_point(rect: dict, spread: float, rng: random.Random):
    """Gaussian scatter around the centre, clipped to the central `spread` of the target."""
    out = []
    for origin, size in ((rect["x"], rect["w"]), (rect["y"], rect["h"])):
        centre, half = origin + size / 2, size * spread / 2
        out.append(clamp(rng.gauss(centre, size / 8), centre - half, centre + half))
    return (out[0], out[1])


def check_plan(plan: dict) -> None:
    if plan.get("pointer", "mouse") not in ("mouse", "touch"):
        raise ValueError("pointer must be 'mouse' or 'touch'")
    touch = plan.get("pointer") == "touch"
    for key in ("fps", "steps") if touch else ("fps", "start", "steps"):
        if key not in plan:
            raise ValueError(f"plan needs '{key}'")
    if not plan["fps"] > 0:
        raise ValueError("fps must be positive")
    for number, step in enumerate(plan["steps"]):
        action = step.get("action")
        if action not in ACTIONS:
            raise ValueError(f"step {number}: action must be one of {', '.join(ACTIONS)}")
        if action in ("move", "click", "double-click", "drag"):
            for name in ("target", "to") if action == "drag" else ("target",):
                rect = step.get(name)
                if not rect or not all(k in rect for k in "xywh") or rect["w"] <= 0 or rect["h"] <= 0:
                    raise ValueError(f"step {number}: {name} needs x, y and positive w, h")
        if action in ("scroll", "flick") and "delta" not in step:
            raise ValueError(f"step {number}: {action} needs 'delta' in pixels")
        if action == "flick" and (not touch or len(step.get("at", ())) != 2):
            raise ValueError(f"step {number}: flick needs a plan with pointer 'touch' and 'at': [x, y]")
        if action == "move" and touch:
            raise ValueError(f"step {number}: a finger is not visible between taps; use wait")


def plan_cursor(plan: dict) -> dict:
    check_plan(plan)
    fps = float(plan["fps"])
    opts = {**DEFAULTS, **plan.get("defaults", {})}
    a_ms, b_ms = opts.get("fitts_a_ms", FITTS_A_MS), opts.get("fitts_b_ms", FITTS_B_MS)
    rng = random.Random(plan.get("seed", 0))
    touch = plan.get("pointer") == "touch"
    start = plan.get("start", (0, 0))
    position = (float(start[0]), float(start[1]))
    frames, events, moves, scroll = [], [], [], []
    scroll_offset = 0.0
    down = False

    def emit(point):
        frames.append({"f": len(frames), "x": round(point[0], 3), "y": round(point[1], 3), "down": down})
        scroll.append(round(scroll_offset, 3))

    def rest(ms):
        for _ in range(seconds_to_frames(ms / 1000, fps)):
            emit(position)

    def button(state):
        nonlocal down
        down = state
        events.append({"type": "down" if state else "up", "frame": len(frames),
                       "x": round(position[0], 3), "y": round(position[1], 3)})

    def press(ms):
        button(True)
        for _ in range(max(1, seconds_to_frames(ms / 1000, fps))):
            emit(position)
        button(False)
        emit(position)

    def travel(rect, step):
        nonlocal position
        end = aim_point(rect, step.get("aim_spread", opts["aim_spread"]), rng)
        width = min(rect["w"], rect["h"])
        distance = math.dist(position, end)
        wanted = step.get("duration_ms")
        if wanted is None:
            wanted = clamp(fitts_ms(distance, width, a_ms, b_ms) * step.get("pace", opts["pace"]),
                           opts["min_move_ms"], opts["max_move_ms"])
        count = max(2, seconds_to_frames(wanted / 1000, fps))
        bow = step.get("bow")
        if bow is None:
            bow = rng.uniform(0.35, 1.0) * opts["bow"] * rng.choice((-1.0, 1.0))
        path = Path2D(position, end, bow)
        first = len(frames)
        previous, peak_step = position, 0.0
        for i in range(1, count + 1):
            point = path.at(min_jerk(i / count))
            peak_step = max(peak_step, math.dist(previous, point))
            previous = point
            emit(point)
        duration = count / fps
        moves.append({
            "from": [round(v, 3) for v in position], "to": [round(v, 3) for v in end],
            "start_frame": first, "frames": count, "duration_ms": round(duration * 1000, 2),
            "length_px": round(path.length, 2), "id_bits": round(index_of_difficulty(distance, width), 3),
            "peak_speed_px_s": round(1.875 * path.length / duration, 1),
            "peak_step_px": round(peak_step, 2),
        })
        position = end

    def approach(rect, step):
        """Mouse: travel and rest. Touch: the finger simply lands on the aim point."""
        nonlocal position
        if touch:
            position = aim_point(rect, step.get("aim_spread", opts["aim_spread"]), rng)
        else:
            travel(rect, step)

    emit(position)
    for step in plan["steps"]:
        action = step["action"]
        if step.get("scrolled"):  # rectangles were measured with the page unscrolled
            step = {**step, **{k: {**step[k], "y": step[k]["y"] - scroll_offset} for k in ("target", "to") if k in step}}
        if "not_before_s" in step:
            while len(frames) < seconds_to_frames(step["not_before_s"], fps):
                emit(position)
        if action == "wait":
            rest(step.get("ms", 500))
            continue
        if action == "scroll":
            count = max(2, seconds_to_frames(step.get("duration_ms", 700) / 1000, fps))
            origin = scroll_offset
            for i in range(1, count + 1):
                scroll_offset = origin + step["delta"] * min_jerk(i / count)
                emit(position)
        elif action == "flick":
            count = max(4, seconds_to_frames(step.get("duration_ms", 900) / 1000, fps))
            origin, at = scroll_offset, (float(step["at"][0]), float(step["at"][1]))
            position = at
            button(True)
            for i in range(1, count + 1):
                if down and (i - 1) / count >= FLICK_CONTACT:
                    button(False)
                scroll_offset = origin + step["delta"] * flick(i / count)
                if down:  # the content follows the finger
                    position = (at[0], at[1] - (scroll_offset - origin))
                emit(position)
        elif action == "drag":
            approach(step["target"], step)
            rest(0 if touch else step.get("settle_ms", opts["settle_ms"]))
            button(True)
            rest(step.get("grab_ms", 150))
            travel(step["to"], {"duration_ms": step.get("drag_ms"), "bow": step.get("drag_bow", 0.02),
                                "pace": step.get("pace", opts["pace"]) * 1.3})
            rest(step.get("release_ms", 100))
            button(False)
            emit(position)
        else:
            approach(step["target"], step)
            if action != "move":
                rest(0 if touch else step.get("settle_ms", opts["settle_ms"]))
                press(step.get("press_ms", opts["press_ms"]))
                if action == "double-click":
                    rest(step.get("gap_ms", 80))
                    press(step.get("press_ms", opts["press_ms"]))
        rest(step.get("after_ms", opts["after_ms"]))

    return {"fps": fps, "seed": plan.get("seed", 0), "pointer": plan.get("pointer", "mouse"), "duration_frames": len(frames),
            "frames": frames, "events": events, "scroll": scroll, "moves": moves}


def speed_warnings(result: dict, canvas_width: float, limit: float = 0.06) -> list[str]:
    """Flag moves whose largest jump between frames exceeds `limit` of the canvas width."""
    return [f"move {i}: {m['peak_step_px']:.0f} px between frames is over {limit:.0%} of the width; "
            "lengthen it (pace or duration_ms), add motion blur, or render at a higher frame rate"
            for i, m in enumerate(result["moves"]) if m["peak_step_px"] > canvas_width * limit]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Plan a per-frame cursor path from a JSON plan.")
    parser.add_argument("plan", help="plan JSON (see templates/cursor-plan.json)")
    parser.add_argument("-o", "--output", default="-", help="output JSON file (default: stdout)")
    parser.add_argument("--seed", type=int, help="override the plan's seed")
    parser.add_argument("--fps", type=float, help="override the plan's frame rate")
    parser.add_argument("--canvas-width", type=float, help="warn about strobing relative to this width")
    args = parser.parse_args(argv)
    plan = load_json(args.plan)
    if args.seed is not None:
        plan["seed"] = args.seed
    if args.fps is not None:
        plan["fps"] = args.fps
    try:
        result = plan_cursor(plan)
    except (ValueError, KeyError, TypeError) as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 2
    width = args.canvas_width or plan.get("canvas", {}).get("width")
    if width:
        for line in speed_warnings(result, width):
            print(f"warning: {line}", file=sys.stderr)
    write_json(result, args.output)
    print(f"{result['duration_frames']} frames, {len(result['moves'])} moves, "
          f"{sum(e['type'] == 'down' for e in result['events'])} presses", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
