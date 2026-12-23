"""Pure motion maths shared by the scripts. Standard library only."""
from __future__ import annotations

import json
import math
from pathlib import Path

# Peak speed of a minimum-jerk move divided by its average speed (at the midpoint).
MIN_JERK_PEAK_RATIO = 1.875

# MacKenzie and Buxton (CHI 1992), mouse pointing at rectangles, SMALLER-OF width model:
# MT = 230 + 166 * log2(A / min(width, height) + 1) milliseconds.
FITTS_A_MS = 230.0
FITTS_B_MS = 166.0


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def min_jerk(t: float) -> float:
    """Fraction of distance covered at fraction t of the duration (10t^3 - 15t^4 + 6t^5)."""
    t = clamp(t, 0.0, 1.0)
    return t * t * t * (10.0 + t * (-15.0 + 6.0 * t))


def min_jerk_velocity(t: float) -> float:
    """Derivative of min_jerk: 30 t^2 (1 - t)^2."""
    t = clamp(t, 0.0, 1.0)
    return 30.0 * t * t * (1.0 - t) * (1.0 - t)


FLICK_CONTACT = 0.25  # share of a flick's duration during which the finger is on the glass


def flick(t: float, contact: float = FLICK_CONTACT) -> float:
    """Touch scroll: accelerates under the finger, then coasts to rest on a cubic ease-out.

    Position and velocity are continuous at release. With contact = 0.25 the finger covers a
    third of the distance and lets go at 2.67 times the average speed. Editorial model.
    """
    t = clamp(t, 0.0, 1.0)
    a = 1.0 / (contact * contact + 2.0 * contact * (1.0 - contact) / 3.0)
    if t <= contact:
        return a * t * t
    held = a * contact * contact
    return held + (1.0 - held) * (1.0 - ((1.0 - t) / (1.0 - contact)) ** 3)


def index_of_difficulty(distance: float, width: float) -> float:
    if width <= 0:
        raise ValueError("target width must be positive")
    return math.log2(max(distance, 0.0) / width + 1.0)


def fitts_ms(distance: float, width: float, a: float = FITTS_A_MS, b: float = FITTS_B_MS) -> float:
    return a + b * index_of_difficulty(distance, width)


def cubic_bezier(x1: float, y1: float, x2: float, y2: float):
    """Return f(progress) for a CSS-style cubic-bezier curve with P0=(0,0) and P3=(1,1)."""
    if not (0.0 <= x1 <= 1.0 and 0.0 <= x2 <= 1.0):
        raise ValueError("cubic-bezier x values must lie in [0, 1]")

    def axis(p1: float, p2: float, u: float) -> float:
        v = 1.0 - u
        return 3.0 * v * v * u * p1 + 3.0 * v * u * u * p2 + u * u * u

    def ease(t: float) -> float:
        if t <= 0.0:
            return 0.0
        if t >= 1.0:
            return 1.0
        low, high = 0.0, 1.0
        for _ in range(60):  # bisection: x(u) is monotonic when x1, x2 are in [0, 1]
            mid = (low + high) / 2.0
            if axis(x1, x2, mid) < t:
                low = mid
            else:
                high = mid
        return axis(y1, y2, (low + high) / 2.0)

    return ease


def seconds_to_frames(seconds: float, fps: float) -> int:
    """Nearest whole frame, halves rounding up (not Python's round-to-even)."""
    return int(math.floor(seconds * fps + 0.5))


def load_json(path: str | Path) -> dict:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit(f"error: {path} does not exist")
    except json.JSONDecodeError as problem:
        raise SystemExit(f"error: {path} is not valid JSON: {problem}")


def write_json(data: dict, path: str | None) -> None:
    text = json.dumps(data, indent=1) + "\n"
    if path and path != "-":
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="\n")
    else:
        print(text, end="")
