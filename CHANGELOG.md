# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/).

## [1.0.0] - 2026-12-22

### Added

- Skill instructions for animating product interfaces for video, with reference files on timing, pointer movement, camera maths, typing, workflows, troubleshooting and quality control.
- `cursor_path.py`: seeded per-frame cursor planner with Fitts' law timing, minimum-jerk speed, scroll, drag and double-click, plus touch plans with taps and flicks.
- `zoom_keyframes.py`: anchored and van Wijk zoom-and-pan keyframes from target rectangles, with CSS transforms and a check of the pointer against the camera.
- `typing_schedule.py`: per-grapheme typing schedule.
- `motion_tokens.py` and a token file with Carbon, Material 3 and video starting values.
- Remotion components: camera, cursor, click ripple, touch point, typed text, device frame, spinner, skeleton, progress bar, scroll area.
- Three tiers of examples, including a six second Remotion composition, and a test suite.
