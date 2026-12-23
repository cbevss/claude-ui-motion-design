---
name: ui-motion-design
description: "Animates product interfaces for video: cursor paths, click feedback, typing, panel and loading states, scroll and zoom-to-feature moves, frame-exact in Remotion and React. Use for product UI demo shots, a robotic or jumpy cursor, soft or shaky zooms, or flickering renders. Not for whole demo videos (software-demo-production), general motion graphics (motion-graphics) or easing maths (advanced-animation-easing)."
license: MIT
compatibility: "Planner scripts need Python 3.10+ (standard library). Components and examples need Node.js 22+, Remotion 4 and React; FFmpeg and Pillow are optional for the bitmap example."
metadata:
  author: cbevss
  version: "1.0.0"
  collection: cinematic-production-skills
  category: ui-motion
---

# UI Motion Design

Make a software interface perform on screen: a pointer that moves like a hand, states that change for a visible reason, and a camera that shows the viewer the thing that matters. The core principle: **every pixel is a pure function of the frame number, and every change on screen is caused by something the viewer can see.** Plan the performance as data first, then render that data.

## Settle first

Inspect the project: is there a real UI codebase (React, CSS tokens, component library), only screenshots or recordings, or nothing yet? Which renderer, frame rate, resolution and aspect ratios? Are there brand motion tokens?

Ask only what changes the result: the one feature each shot must land, the shot length, where it will be watched (a phone feed needs tighter framing and fewer words than a landing page), and whether the UI may be rebuilt or must be recorded.

## Choose the approach

| Need | Use | Avoid |
|---|---|---|
| Crisp zooms past 1x, reorderable edits, localisation | Rebuild the screen as React components in Remotion | Enlarging a 1080p recording |
| Fast turnaround on an existing app | Record at 2x pixel density or larger, zoom by cropping (`examples/intermediate/`) | Rounding crop boxes to whole pixels (shake) |
| Existing CSS transitions or keyframes | Recompute from the frame with `interpolate()` or `spring()`; for a complex `@keyframes`, pause it and drive `animation-delay` from the frame (`references/workflows.md`, section F) | Leaving `transition` or `@keyframes` running during a render |
| Existing GSAP timeline | `useGsapTimeline()` from `@remotion/gsap` | Free-running `gsap.to()` calls |
| Existing Motion (Framer Motion) animation | Port values to Remotion, or sample Motion's pure `spring()` and `cubicBezier()` | Mounting `motion.*` components with `animate` props in a render |
| Long end-to-end demo from a live app | `software-demo-production` | Hand-keying dozens of clicks |

## Workflow

1. **Write the beat list.** One action and one visible result per beat, with a time for each. Budget a 5 s shot at 2 to 3 actions plus a payoff. *Check: each beat names its cause (press, keystroke, arrival of data).*
2. **Lay out one source of truth.** Put the rectangles of every target in one file (`examples/advanced/layout.json`) used by both the UI and the planners. *Check: no coordinate is typed twice.*
3. **Plan the cursor** with `cursor_path.py`, or the finger with `"pointer": "touch"` for phone UI. Fields: `references/workflows.md`, section G. *Check: every press is inside its target; no strobe warning.*
4. **Key UI states to the events**, not to guessed times: the panel opens on mouse **up**, the pressed style lasts while the button is down, loading starts on release. *Check: move one click later and everything follows.*
5. **Schedule typing** with `typing_schedule.py`. *Check: it finishes before the next click.*
6. **Plan the camera** with `zoom_keyframes.py`, after the states. Zoom in before the detail happens; be back out before the result appears. Pass `--cursor cursor.json`. *Check: no warning about on-screen pointer jumps, presses outside the view, or pointer and camera moving together; no change that matters happens during a camera move.*
7. **Render stills at every cue**, look at them, then render the clip. *Check: contact sheet reviewed; the same frame rendered twice is identical.*
8. **Watch it once at delivery size** (on a phone width if that is the target). *Check: the acceptance criteria below.*

## Numbers to start from

| Item | Start | Basis |
|---|---|---|
| Cursor move time | 230 + 166 log2(distance / smaller target side + 1) ms, clamped 250 to 1200 | Fitts' law fit for a mouse (MacKenzie and Buxton 1992) |
| Speed profile | minimum jerk; peak = 1.875 x average, mid-move | Flash and Hogan 1985 |
| Rest before press / button held / rest after | 120 / 100 / 250 ms or more | editorial |
| Press feedback | visible on the first frame of the press | under 100 ms reads as instant (Nielsen) |
| Small state change (toggle, fade) | 100 to 150 ms; below 3 frames make it a cut | Carbon tokens (70 to 150 ms live) |
| Menu or popover in | 200 ms; out slightly faster | editorial, low end of NN/g's 200 to 300 ms |
| Panel or modal in / out | 300 / 200 ms | NN/g |
| Camera move | 400 to 1600 ms, longer for farther | path length (van Wijk and Nuij), clamp editorial |
| Zoom depth | 1.5 to 2.5x for a feature | editorial |
| Result hold before the next action | 0.8 s or more, longer if there is text to read | editorial |
| Typing | fast profile, 122 ms per key mean | Dhakal et al. 2018 |

`templates/motion-tokens.json` holds these as design tokens with the Carbon and Material 3 sets.

## Rules and reasons

- **Drive everything from `useCurrentFrame()`.** Remotion renders frames out of order in parallel tabs; CSS transitions, timers and `Math.random()` flicker or differ.
- **Seed every random choice** (aim point, bow, key rhythm), so a re-render and a revision keep the same performance.
- **End moves on exact frames.** Round the duration to whole frames first, then sample, so the pointer lands exactly and then rests.
- **Never click a moving target.** Let panels settle before the pointer arrives.
- **Move the cursor or the camera, not both fast at once.** The viewer can track one thing. Keep the pointer still while text is typed, too.
- **Zoom about a fixed point** for plain zoom in and out; use the van Wijk path only to travel between two separate details. A naive linear blend of centre and scale drifts.
- **Put the cursor inside the camera layer** so it stays registered with the UI, and counter-scale it partly so it does not become huge.
- **Raster rule:** source pixels per output pixel must stay at or above 1. A 3840 px recording supports 2x into 1920 px and 4x into 960 px.
- **Fake data must be plausible and fictional.** No filler text, no real customers, no real company names.
- **Do not fake capability.** Shorten waits if you like, but do not show speed or features the product lacks; in advertising that misleads.
- **Flashing:** no more than three flashes in any second (WCAG 2.3.1), including full-screen theme switches.

## Failure, cause, fix

| Failure | Cause | Fix |
|---|---|---|
| Pointer looks robotic | linear or ease-in-out tween, dead-straight, lands dead centre | `cursor_path.py`: minimum jerk, small bow, varied aim |
| Pointer strobes across the frame | too many pixels per frame | longer move, 60 fps, or motion blur |
| Click feels disconnected | state changes on a timer | key it to the up event; add pressed style and ripple |
| Flicker in the render | CSS animation, timer, unseeded random, font or image not loaded | compute from frame; use Remotion media and font loading |
| Text soft when zoomed | bitmap enlarged | rebuild as components or record larger |
| Slow zoom shakes | crop box snapped to integers | fractional crop (`Image.resize(box=...)`) or CSS transform |
| Zoom does nothing | target plus padding fills the canvas width, common in 9:16 | frame part of the row, cut the padding, or leave the camera still |
| Tap lands on the wrong list row | target measured before the scroll | `"scrolled": true` on the step |
| Zoom swings past the edge | unclamped van Wijk path | keep `clamp_view`; prefer anchored zooms |
| Typing looks like a machine | fixed interval | lognormal jitter plus word and sentence pauses |

## Acceptance criteria

- Every mouse-down falls inside its target; UI responds within 2 frames (at 30 fps).
- No pointer jump above 6% of frame width between frames, measured on screen after the zoom (or motion blur is applied).
- No view shows anything outside the canvas; bitmap enlargement at most 1.00x.
- No text the viewer must read is moving; it rests at least 1 s for up to three words, longer for more.
- Every state change has a visible cause; nothing important happens off screen.
- Rendering a frame twice, or in any order, gives the same image.
- Checklists with the rest of the thresholds: `references/quality-control.md`.

## Scripts

All read and write JSON, are seeded, and use only the standard library.

```bash
python "${CLAUDE_SKILL_DIR}/scripts/cursor_path.py" plan.json -o cursor.json
python "${CLAUDE_SKILL_DIR}/scripts/zoom_keyframes.py" zoom.json -o camera.json --cursor cursor.json
python "${CLAUDE_SKILL_DIR}/scripts/typing_schedule.py" "Quarterly report" --fps 30 --seed 4 --fit 1.5 -o keys.json
python "${CLAUDE_SKILL_DIR}/scripts/motion_tokens.py" "${CLAUDE_SKILL_DIR}/templates/motion-tokens.json" --format ts --fps 30
```

- `scripts/cursor_path.py`: per-frame position and button state, down/up events, scroll track, per-move peak speed. Actions: move, click, double-click, drag, scroll, wait; `"pointer": "touch"` plans taps, drags and flicks. Start from `templates/cursor-plan.json`.
- `scripts/zoom_keyframes.py`: target rectangles to per-frame views and CSS `translate/scale`. `--cursor` checks the pointer against the camera; `--raster` warns when a bitmap recording would be enlarged. A move that cannot zoom is reported. Start from `templates/zoom-plan.json`.
- `scripts/typing_schedule.py`: frame for every grapheme; `--profile average|fast|slow`, `--fit` seconds.
- `scripts/motion_tokens.py`: DTCG tokens to a frame table, CSS variables or TypeScript.
- `scripts/motion_core.py`: the shared maths, imported by the others.

Components to copy into a Remotion project from `templates/remotion/`: `Camera`, `Cursor`, `ClickRipple`, `Touch`, `TypedText`, `DeviceFrame`, `Spinner`, `Skeleton`, `ProgressBar`, `ScrollArea`.

Remotion is free for individuals, for-profit organisations with up to 3 employees and non-profits; larger companies need a paid Company License. Tell the user before building on it, and check `references/compatibility.md`.

## Read when

| File | Read when |
|---|---|
| `references/fundamentals.md` | choosing durations, velocity profiles, zoom maths or typing rhythm |
| `references/workflows.md` | writing a cursor or zoom plan (field list), building a shot from components, a recording, or existing GSAP, Motion or CSS animation |
| `references/advanced-techniques.md` | directing attention, staging states, vertical cuts, motion blur, scroll choreography |
| `references/troubleshooting.md` | a render flickers, shakes, blurs or fails |
| `references/quality-control.md` | before sign-off |
| `references/compatibility.md` | versions, licences, what was tested |
| `references/sources.md` | checking where a number comes from |
| `templates/shot-brief.md` | agreeing a shot before planning it |
| `examples/basic/README.md` | one cursor plan and its speed plot |
| `examples/intermediate/README.md` | zooming a flat recording without upscaling |
| `examples/advanced/README.md` | a complete Remotion shot keyed to cursor events |

## Related skills

`software-demo-production` (capture and the whole demo film), `motion-graphics` (titles, callouts, data graphics), `advanced-animation-easing` (spring and curve maths), `kinetic-typography` (animated copy), `premium-product-commercials` (structure of the advert around these shots). If one is not installed, say that the task crosses into it and carry on with the basics here.
