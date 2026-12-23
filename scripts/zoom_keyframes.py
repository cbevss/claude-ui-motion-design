#!/usr/bin/env python3
"""Turn target rectangles into per-frame camera views and CSS transforms.

A view is (cx, cy, w): the centre and width of the canvas region that fills the output.
When one view contains the other (a plain zoom in or out) the move is "anchored": one
point of the canvas stays still on screen. Otherwise it follows van Wijk and Nuij's
zoom-and-pan path (the method behind d3.interpolateZoom). Timing along either path is
minimum-jerk or a cubic-bezier.
"""
from __future__ import annotations

import argparse
import math
import sys

from motion_core import clamp, cubic_bezier, load_json, min_jerk, seconds_to_frames, write_json

# zoom_path() is a Python port of interpolateZoom from d3-interpolate (ISC licence):
#
# Copyright 2010-2026 Mike Bostock
#
# Permission to use, copy, modify, and/or distribute this software for any purpose
# with or without fee is hereby granted, provided that the above copyright notice
# and this permission notice appear in all copies.
#
# THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES WITH
# REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND
# FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR ANY SPECIAL, DIRECT,
# INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM LOSS
# OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER
# TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION WITH THE USE OR PERFORMANCE OF
# THIS SOFTWARE.


def zoom_path(start, end, rho: float = math.sqrt(2)):
    """Return (interpolate(t) -> (cx, cy, w), path length S)."""
    rho = max(1e-3, rho)
    rho2, rho4 = rho * rho, rho ** 4
    (ux0, uy0, w0), (ux1, uy1, w1) = start, end
    if w0 <= 0 or w1 <= 0:
        raise ValueError("view widths must be positive")
    dx, dy = ux1 - ux0, uy1 - uy0
    d2 = dx * dx + dy * dy
    if d2 < 1e-12:
        length = math.log(w1 / w0) / rho

        def pure_zoom(t):
            return (ux0 + t * dx, uy0 + t * dy, w0 * math.exp(rho * t * length))

        return pure_zoom, abs(length)
    d1 = math.sqrt(d2)
    b0 = (w1 * w1 - w0 * w0 + rho4 * d2) / (2 * w0 * rho2 * d1)
    b1 = (w1 * w1 - w0 * w0 - rho4 * d2) / (2 * w1 * rho2 * d1)
    r0 = math.log(math.sqrt(b0 * b0 + 1) - b0)
    r1 = math.log(math.sqrt(b1 * b1 + 1) - b1)
    length = (r1 - r0) / rho

    def interpolate(t):
        s = t * length
        coshr0 = math.cosh(r0)
        u = w0 / (rho2 * d1) * (coshr0 * math.tanh(rho * s + r0) - math.sinh(r0))
        return (ux0 + u * dx, uy0 + u * dy, w0 * coshr0 / math.cosh(rho * s + r0))

    return interpolate, abs(length)


def anchored_path(start, end):
    """Zoom about a fixed point: width changes exponentially, the edges stay proportional.

    Every intermediate view lies between the two end views, so it cannot leave the canvas.
    """
    (ux0, uy0, w0), (ux1, uy1, w1) = start, end
    if w0 <= 0 or w1 <= 0:
        raise ValueError("view widths must be positive")

    def interpolate(t):
        w = w0 * (w1 / w0) ** t
        k = t if abs(w1 - w0) < 1e-9 else (w - w0) / (w1 - w0)
        return (ux0 + (ux1 - ux0) * k, uy0 + (uy1 - uy0) * k, w)

    return interpolate


def contains(outer, inner, aspect: float) -> bool:
    """True when the outer view covers the whole of the inner view."""
    slack = (outer[2] - inner[2]) / 2 + 0.5
    return abs(outer[0] - inner[0]) <= slack and abs(outer[1] - inner[1]) <= slack / aspect


def recommended_ms(length: float, rho: float = math.sqrt(2)) -> float:
    """The duration d3.interpolateZoom suggests for this path."""
    return length * 1000 * rho / math.sqrt(2)


def view_for(target, canvas, output, padding: float = 0.12, max_zoom: float = 3.0):
    """The view that frames `target` (dict or "full") with padding, inside the canvas.

    Zoom 1 is the view that shows the whole canvas width or height, whichever fills the
    output without going outside the canvas.
    """
    aspect = output["width"] / output["height"]
    widest = min(canvas["width"], canvas["height"] * aspect)
    if target == "full":
        return clamp_view((canvas["width"] / 2, canvas["height"] / 2, widest), canvas, aspect)
    x, y, w, h = target["x"], target["y"], target["w"], target["h"]
    if w <= 0 or h <= 0:
        raise ValueError("target needs positive w and h")
    needed = max(w * (1 + 2 * padding), h * (1 + 2 * padding) * aspect)
    width = clamp(needed, widest / max_zoom, widest)
    return clamp_view((x + w / 2, y + h / 2, width), canvas, aspect)


def clamp_view(view, canvas, aspect: float):
    """Shrink and shift a view so it never shows anything outside the canvas."""
    cx, cy, w = view
    w = min(w, canvas["width"], canvas["height"] * aspect)
    h = w / aspect
    return (clamp(cx, w / 2, canvas["width"] - w / 2), clamp(cy, h / 2, canvas["height"] - h / 2), w)


def css_transform(view, output) -> dict:
    """For an element of canvas size with transform-origin 0 0: translate(tx,ty) scale(scale)."""
    cx, cy, w = view
    scale = output["width"] / w
    h = output["height"] / scale
    return {"scale": round(scale, 6), "tx": round(-(cx - w / 2) * scale, 3),
            "ty": round(-(cy - h / 2) * scale, 3)}


def timing(name):
    if name in (None, "min-jerk"):
        return min_jerk
    if name == "linear":
        return lambda t: t
    if isinstance(name, list) and len(name) == 4:
        return cubic_bezier(*name)
    raise ValueError("timing must be 'min-jerk', 'linear' or [x1, y1, x2, y2]")


def plan_zoom(plan: dict) -> dict:
    for key in ("fps", "canvas", "output", "shots"):
        if key not in plan:
            raise ValueError(f"plan needs '{key}'")
    fps, canvas, output = float(plan["fps"]), plan["canvas"], plan["output"]
    aspect = output["width"] / output["height"]
    rho = plan.get("rho", math.sqrt(2))
    view = view_for(plan.get("initial", "full"), canvas, output,
                    plan.get("padding", 0.12), plan.get("max_zoom", 3.0))
    frames, moves = [], []

    def emit(current):
        frames.append({"f": len(frames), "cx": round(current[0], 3), "cy": round(current[1], 3),
                       "w": round(current[2], 3), **css_transform(current, output)})

    emit(view)
    for number, shot in enumerate(plan["shots"]):
        start_frame = seconds_to_frames(shot.get("at_s", len(frames) / fps), fps)
        if start_frame < len(frames) - 1:
            raise ValueError(f"shot {number}: at_s {shot.get('at_s')} overlaps the previous move")
        while len(frames) < start_frame:
            emit(view)
        goal = view_for(shot["target"], canvas, output, shot.get("padding", plan.get("padding", 0.12)),
                        shot.get("max_zoom", plan.get("max_zoom", 3.0)))
        interpolate, length = zoom_path(view, goal, rho)
        kind = shot.get("path", "auto")
        if kind not in ("auto", "anchored", "vanwijk"):
            raise ValueError(f"shot {number}: path must be auto, anchored or vanwijk")
        if kind == "auto":
            nested = contains(view, goal, aspect) or contains(goal, view, aspect)
            kind = "anchored" if nested else "vanwijk"
        if kind == "anchored":
            interpolate = anchored_path(view, goal)
        ms = shot.get("duration_ms")
        if ms is None:
            ms = clamp(recommended_ms(length, rho) * shot.get("pace", plan.get("pace", 1.0)), 400, 1600)
        ease = timing(shot.get("timing"))
        count = max(2, seconds_to_frames(ms / 1000, fps))
        clamped, previous, rate = 0, view, 0.0
        first = len(frames)
        for i in range(1, count + 1):
            raw = goal if i == count else interpolate(ease(i / count))
            current = clamp_view(raw, canvas, aspect)
            if max(abs(a - b) for a, b in zip(raw, current)) > 0.5:
                clamped += 1
            rate = max(rate, abs(math.log2(previous[2] / current[2])) * fps)
            previous = current
            emit(current)
        moves.append({"path": kind, "start_frame": first, "frames": count, "duration_ms": round(count / fps * 1000, 2),
                      "from": [round(v, 3) for v in view], "to": [round(v, 3) for v in goal],
                      "peak_doublings_per_s": round(rate, 3), "clamped_frames": clamped})
        view = goal
    tail = seconds_to_frames(plan.get("tail_s", 0.5), fps)
    for _ in range(tail):
        emit(view)
    widest = min(canvas["width"], canvas["height"] * aspect)
    return {"fps": fps, "canvas": canvas, "output": output, "duration_frames": len(frames),
            "max_zoom_used": round(widest / min(f["w"] for f in frames), 3),
            "max_source_scale": round(max(f["scale"] for f in frames), 3),
            "frames": frames, "moves": moves}


def stage_warnings(camera: dict, cursor: dict, step_limit: float = 0.06, busy: float = 0.01) -> list[str]:
    """Check a cursor_path.py result against this camera, in output pixels.

    Reports pointer jumps over `step_limit` of the output width, presses outside the view, and
    stretches of 3 or more frames in which pointer and camera both move over `busy` per frame.
    """
    if abs(camera["fps"] - cursor["fps"]) > 1e-6:
        raise ValueError(f"camera is {camera['fps']:g} fps but cursor is {cursor['fps']:g} fps")
    out_w, out_h = camera["output"]["width"], camera["output"]["height"]
    views, points = camera["frames"], cursor["frames"]
    touch = cursor.get("pointer") == "touch"

    def screen(i):
        view, point = views[min(i, len(views) - 1)], points[min(i, len(points) - 1)]
        return point["x"] * view["scale"] + view["tx"], point["y"] * view["scale"] + view["ty"]

    warnings, peak, peak_at, both = [], 0.0, 0, []
    for i in range(1, max(len(views), len(points))):
        a, b = views[min(i - 1, len(views) - 1)], views[min(i, len(views) - 1)]
        p, q = points[min(i - 1, len(points) - 1)], points[min(i, len(points) - 1)]
        visible = not touch or (p["down"] and q["down"])
        # Largest distance any corner of the previous view travels on screen in this frame.
        k = b["scale"] / a["scale"]
        corners = max(math.hypot(x * (k - 1) + b["tx"] - a["tx"] * k, y * (k - 1) + b["ty"] - a["ty"] * k)
                      for x in (0, out_w) for y in (0, out_h))
        # Movement over the UI, at on-screen size; being carried along by the camera does not count.
        moved = math.dist((p["x"], p["y"]), (q["x"], q["y"])) * b["scale"] if visible else 0.0
        if moved > peak:
            peak, peak_at = moved, i
        if corners > busy * out_w and moved > busy * out_w:
            both.append(i)
    if peak > step_limit * out_w:
        warnings.append(f"pointer jumps {peak:.0f} output px at frame {peak_at}, over {step_limit:.0%} of the width")
    for event in cursor["events"]:
        if event["type"] == "down":
            x, y = screen(event["frame"])
            if not (0 <= x <= out_w and 0 <= y <= out_h):
                warnings.append(f"press at frame {event['frame']} is outside the view")
    if len(both) >= 3:
        warnings.append(f"pointer and camera both move fast in {len(both)} frames between {both[0]} and {both[-1]}")
    return warnings


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build per-frame zoom/pan keyframes from target rectangles.")
    parser.add_argument("plan", help="plan JSON (see templates/zoom-plan.json)")
    parser.add_argument("-o", "--output", default="-", help="output JSON file (default: stdout)")
    parser.add_argument("--raster", action="store_true",
                        help="the canvas is a bitmap recording: warn when it is enlarged past 100%%")
    parser.add_argument("--cursor", help="cursor_path.py output in the same canvas pixels: warn about on-screen "
                        "pointer jumps, presses outside the view, and pointer and camera moving together")
    args = parser.parse_args(argv)
    plan = load_json(args.plan)
    staging = []
    try:
        result = plan_zoom(plan)
        if args.cursor:
            staging = stage_warnings(result, load_json(args.cursor))
    except (ValueError, KeyError, TypeError) as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 2
    if args.raster and result["max_source_scale"] > 1.001:
        print(f"warning: the bitmap is enlarged to {result['max_source_scale']:.2f}x; record at a higher "
              "pixel density or lower max_zoom", file=sys.stderr)
    for i, move in enumerate(result["moves"]):
        if math.dist(move["from"], move["to"]) < 1:
            staging.append(f"move {i} does not change the view: the target with its padding is as wide or tall as "
                           "the canvas (or max_zoom is 1); frame a smaller part, reduce padding, or drop the move")
    for line in staging:
        print(f"warning: {line}", file=sys.stderr)
    write_json(result, args.output)
    print(f"{result['duration_frames']} frames, {len(result['moves'])} moves, "
          f"max zoom {result['max_zoom_used']}x", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
