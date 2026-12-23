#!/usr/bin/env python3
"""Zoom into a flat screen recording without upscaling it.

The "recording" here is a 3840x2160 still of a fictional dashboard drawn with Pillow. The
camera plan is cropped out of it with fractional crop boxes, and a cursor is composited
after the crop so that its edges stay sharp. Needs Pillow; FFmpeg is optional (for MP4).
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))

from cursor_path import plan_cursor  # noqa: E402
from zoom_keyframes import plan_zoom  # noqa: E402

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("error: this example needs Pillow (python -m pip install pillow)")

CANVAS = {"width": 3840, "height": 2160}
OUTPUT = {"width": 960, "height": 540}
CHART = {"x": 1960, "y": 420, "w": 1640, "h": 920}
EXPORT = {"x": 3260, "y": 140, "w": 340, "h": 128}


def dashboard() -> Image.Image:
    image = Image.new("RGB", (CANVAS["width"], CANVAS["height"]), "#f4f6fa")
    draw = ImageDraw.Draw(image)
    big, mid, small = (ImageFont.load_default(size=s) for s in (92, 56, 40))
    draw.rectangle((0, 0, 560, 2160), fill="#16213a")
    draw.text((90, 100), "Ledgerline", font=mid, fill="white")
    for i, name in enumerate(("Overview", "Invoices", "Forecast", "Settings")):
        draw.text((90, 320 + i * 130), name, font=small, fill="#d7def0")
    draw.text((720, 150), "Quarterly overview", font=big, fill="#1b2234")
    for i, (label, value) in enumerate((("Open invoices", "18"), ("Paid this month", "64"), ("Overdue", "3"))):
        top = 420 + i * 320
        draw.rounded_rectangle((720, top, 1820, top + 280), radius=32, fill="white")
        draw.text((780, top + 40), label, font=small, fill="#5b6272")
        draw.text((780, top + 120), value, font=big, fill="#1b2234")
    x, y, w, h = CHART["x"], CHART["y"], CHART["w"], CHART["h"]
    draw.rounded_rectangle((x, y, x + w, y + h), radius=32, fill="white")
    draw.text((x + 60, y + 50), "Invoices paid per week (sample data)", font=small, fill="#5b6272")
    for i, value in enumerate((9, 12, 11, 15, 14, 18, 17, 21)):
        left = x + 100 + i * 190
        draw.rounded_rectangle((left, y + h - 120 - value * 30, left + 110, y + h - 120), radius=14, fill="#3b6cff")
        draw.text((left + 24, y + h - 90), f"W{i + 1}", font=small, fill="#5b6272")
    e = EXPORT
    draw.rounded_rectangle((e["x"], e["y"], e["x"] + e["w"], e["y"] + e["h"]), radius=28, fill="#3b6cff")
    draw.text((e["x"] + 90, e["y"] + 34), "Export", font=mid, fill="white")
    return image


def plans(fps: int = 30):
    camera = plan_zoom({"fps": fps, "canvas": CANVAS, "output": OUTPUT, "max_zoom": 4.0, "padding": 0.06,
                        "shots": [{"at_s": 0.3, "target": CHART},
                                  {"at_s": 2.0, "target": "full"}], "tail_s": 1.4})
    cursor = plan_cursor({"fps": fps, "seed": 5, "start": [2500, 1700],
                          "steps": [{"action": "click", "target": EXPORT, "not_before_s": 3.0,
                                     "after_ms": 500}]})
    return camera, cursor


def pointer(draw: ImageDraw.ImageDraw, x: float, y: float, size: float) -> None:
    shape = ((0, 0), (0, 22), (5.4, 17.4), (9, 26), (13.2, 24.2), (9.6, 15.8), (17, 15.2))
    draw.polygon([(x + px * size, y + py * size) for px, py in shape], fill="#111418", outline="white")


def render(base: Image.Image, view: dict, sample: dict) -> Image.Image:
    width = view["w"]
    height = width * OUTPUT["height"] / OUTPUT["width"]
    box = (max(0.0, view["cx"] - width / 2), max(0.0, view["cy"] - height / 2),
           min(float(base.width), view["cx"] + width / 2), min(float(base.height), view["cy"] + height / 2))
    # A fractional box keeps slow zooms smooth; rounding it to whole pixels makes them shake.
    frame = base.resize((OUTPUT["width"], OUTPUT["height"]), Image.Resampling.LANCZOS, box=box)
    k = 3  # draw the pointer larger, then shrink it, for antialiasing
    layer = Image.new("RGBA", (OUTPUT["width"] * k, OUTPUT["height"] * k))
    scale = OUTPUT["width"] / width
    pointer(ImageDraw.Draw(layer), (sample["x"] - box[0]) * scale * k, (sample["y"] - box[1]) * scale * k,
            (0.85 if sample["down"] else 1.0) * k)
    small = layer.resize(frame.size, Image.Resampling.LANCZOS)
    frame.paste(small, (0, 0), small)
    return frame


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Render a zoom over a bitmap recording.")
    parser.add_argument("--sheet", type=Path, default=HERE / "out" / "zoom-sheet.jpg")
    parser.add_argument("--video", action="store_true", help="also encode out/zoom.mp4 with ffmpeg")
    args = parser.parse_args(argv)
    camera, cursor = plans()
    total = max(camera["duration_frames"], cursor["duration_frames"])

    def at(samples, i):
        return samples[min(i, len(samples) - 1)]

    base = dashboard()
    picks = [0, camera["moves"][0]["start_frame"] + camera["moves"][0]["frames"] // 2,
             camera["moves"][0]["start_frame"] + camera["moves"][0]["frames"],
             next(e["frame"] for e in cursor["events"] if e["type"] == "down")]
    sheet = Image.new("RGB", (960, 2 * 292), "white")
    draw = ImageDraw.Draw(sheet)
    for n, i in enumerate(picks):
        x, y = (n % 2) * 481, (n // 2) * 292
        view = at(camera["frames"], i)
        sheet.paste(render(base, view, at(cursor["frames"], i)).resize((479, 269), Image.Resampling.LANCZOS),
                    (x, y + 22))
        draw.text((x + 6, y), f"frame {i}, zoom {CANVAS['width'] / view['w']:.2f}x, "
                  f"source pixels used {view['scale']:.2f}x", fill="black", font=ImageFont.load_default(size=18))
    args.sheet.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.sheet, quality=90)
    print(f"{total} frames; largest enlargement of source pixels {camera['max_source_scale']:.2f}x "
          "(1.00 or less means never upscaled)")

    if args.video:
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            print("error: ffmpeg is not on PATH", file=sys.stderr)
            return 2
        out = HERE / "out" / "zoom.mp4"
        out.parent.mkdir(parents=True, exist_ok=True)
        command = [ffmpeg, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                   f"{OUTPUT['width']}x{OUTPUT['height']}", "-r", "30", "-i", "-", "-c:v", "libx264",
                   "-crf", "18", "-pix_fmt", "yuv420p", str(out)]
        process = subprocess.Popen(command, stdin=subprocess.PIPE)
        for i in range(total):
            process.stdin.write(render(base, at(camera["frames"], i), at(cursor["frames"], i)).tobytes())
        process.stdin.close()
        if process.wait():
            return 1
        print(f"wrote out/{out.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
