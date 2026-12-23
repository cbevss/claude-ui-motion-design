# Intermediate: zoom into a flat recording

A 3840 x 2160 bitmap of a fictional dashboard is delivered at 960 x 540: push in on a chart, pull out, click Export. The crop uses fractional boxes, the pointer is drawn after the crop, and no source pixel is ever enlarged.

From the repository root (needs Pillow; `--video` also needs FFmpeg on PATH):

```bash
python examples/intermediate/zoom_recording.py --video
```

Expected: `139 frames; largest enlargement of source pixels 0.52x`, `out/zoom-sheet.jpg` with four labelled frames, and `out/zoom.mp4` (960 x 540, 30 fps, 139 frames).

To use a real recording, replace `dashboard()` with your frame source and give the planner your target rectangles in the recording's pixels.

Status: Tested with Python 3.13.14, Pillow 13.0.0 and FFmpeg 9.1.
