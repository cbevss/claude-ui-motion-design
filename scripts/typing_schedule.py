#!/usr/bin/env python3
"""Schedule typed text frame by frame with uneven, seeded, human-like key intervals.

Mean inter-key intervals come from Dhakal et al., "Observations on Typing from 136
Million Keystrokes" (CHI 2018). The jitter within one typist and the pauses after words
and sentences are editorial choices, exposed as flags.
"""
from __future__ import annotations

import argparse
import math
import random
import sys
import unicodedata

from motion_core import seconds_to_frames, write_json

# Mean inter-key interval in ms: all participants 238.66, fastest 10% 121.70, slowest 10% 481.03.
PROFILES = {"average": 238.66, "fast": 121.70, "slow": 481.03}
FLOOR_MS = 60.0  # the paper reports a lower bound of about 60 ms
EXTRA_MS = {" ": 40.0, ",": 160.0, ";": 160.0, ":": 160.0, ".": 320.0, "!": 320.0, "?": 320.0, "\n": 400.0}


def graphemes(text: str) -> list[str]:
    """Group combining marks, variation selectors, skin tones, ZWJ sequences and flag pairs.

    A practical subset of Unicode UAX #29, enough to avoid showing half an emoji.
    """
    clusters: list[str] = []
    for char in text:
        code = ord(char)
        joins = bool(clusters) and (
            unicodedata.category(char) in ("Mn", "Mc", "Me")
            or code in (0x200D,) or 0xFE00 <= code <= 0xFE0F
            or 0x1F3FB <= code <= 0x1F3FF or 0xE0020 <= code <= 0xE007F
            or clusters[-1].endswith("\u200d")
            or (char == "\n" and clusters[-1] == "\r")
            or (0x1F1E6 <= code <= 0x1F1FF and len(clusters[-1]) == 1 and 0x1F1E6 <= ord(clusters[-1]) <= 0x1F1FF)
        )
        if joins:
            clusters[-1] += char
        else:
            clusters.append(char)
    return clusters


def schedule(text: str, fps: float, profile: str = "fast", cv: float = 0.35, seed: int = 0,
             start_s: float = 0.0, fit_s: float | None = None, pauses: float = 1.0) -> dict:
    if profile not in PROFILES:
        raise ValueError(f"profile must be one of {', '.join(PROFILES)}")
    if fps <= 0 or cv < 0 or pauses < 0:
        raise ValueError("fps must be positive; cv and pauses must not be negative")
    clusters = graphemes(text)
    rng = random.Random(seed)
    mean = PROFILES[profile]
    # Lognormal with the requested mean and coefficient of variation: right-skewed, never negative.
    sigma = math.sqrt(math.log(1 + cv * cv))
    mu = math.log(mean) - sigma * sigma / 2
    times = [0.0]
    for previous in clusters[:-1]:
        gap = max(FLOOR_MS, math.exp(rng.gauss(mu, sigma))) + EXTRA_MS.get(previous, 0.0) * pauses
        times.append(times[-1] + gap)
    if fit_s is not None:
        if fit_s <= 0:
            raise ValueError("fit must be positive")
        if times[-1] > 0:
            times = [t * fit_s * 1000 / times[-1] for t in times]
    keys = [{"frame": seconds_to_frames(start_s + t / 1000, fps), "char": c} for t, c in zip(times, clusters)]
    span = times[-1] / 1000
    return {
        "fps": fps, "profile": profile, "seed": seed, "text": text, "keys": keys,
        "start_frame": keys[0]["frame"] if keys else 0,
        "end_frame": keys[-1]["frame"] if keys else 0,
        "wpm": round((len(clusters) - 1) / 5 / (span / 60), 1) if span > 0 else 0.0,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Write a per-keystroke frame schedule for a line of text.")
    parser.add_argument("text", help="the text to type")
    parser.add_argument("--fps", type=float, default=30)
    parser.add_argument("--profile", choices=sorted(PROFILES), default="fast")
    parser.add_argument("--cv", type=float, default=0.35, help="interval standard deviation / mean")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--start", type=float, default=0.0, help="time of the first character, seconds")
    parser.add_argument("--fit", type=float, help="stretch or compress so typing lasts this many seconds")
    parser.add_argument("--pauses", type=float, default=1.0, help="scale the word and punctuation pauses")
    parser.add_argument("-o", "--output", default="-")
    args = parser.parse_args(argv)
    if not args.text:
        print("error: text is empty", file=sys.stderr)
        return 2
    try:
        result = schedule(args.text, args.fps, args.profile, args.cv, args.seed, args.start, args.fit, args.pauses)
    except ValueError as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 2
    if result["wpm"] > 140:
        print(f"warning: {result['wpm']} WPM reads as a paste; allow more time or shorten the text", file=sys.stderr)
    write_json(result, args.output)
    print(f"{len(result['keys'])} keys, frames {result['start_frame']}-{result['end_frame']}, "
          f"{result['wpm']} WPM", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
