#!/usr/bin/env python3
"""Lay out rendered stills (out/still-<frame>.png) as a labelled contact sheet. Needs Pillow."""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent


def main() -> int:
    stills = sorted((HERE / "out").glob("still-*.png"), key=lambda p: int(p.stem.split("-")[1]))
    if not stills:
        print("error: no stills in out/; run: npm run stills", file=sys.stderr)
        return 2
    font = ImageFont.load_default(size=20)
    sheet = Image.new("RGB", (960, ((len(stills) + 1) // 2) * 292), "white")
    draw = ImageDraw.Draw(sheet)
    for i, path in enumerate(stills):
        x, y = (i % 2) * 481, (i // 2) * 292
        sheet.paste(Image.open(path).convert("RGB").resize((479, 269), Image.LANCZOS), (x, y + 22))
        draw.text((x + 6, y), f"frame {path.stem.split('-')[1]}", fill="black", font=font)
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "out" / "contact-sheet.jpg"
    sheet.save(target, quality=88)
    print(f"wrote {target.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
