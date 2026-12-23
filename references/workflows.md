# Production workflows

## A. Shot from rebuilt components (preferred)

1. **Inventory the real UI.** Take exact colours, radii, type sizes and spacing from the product's tokens or stylesheet. Note which fonts are licensed for video use.
2. **Rebuild only what is in frame,** at the design resolution of the composition (1920 x 1080), and render at `--scale=0.5` for previews or `2` for 4K. Vector UI stays sharp at any zoom.
   - Reusing production components is possible only if they take all state as props. Components that fetch, use timers, or animate with CSS transitions must be replaced by presentational copies.
3. **Write `layout.json`:** every clickable or framed rectangle.
4. **Plan** cursor, then UI cues from its events, then typing, then camera. `examples/advanced/build_plan.py` shows the order.
5. **Map cues to state** with pure expressions: `const opened = progress(frame, cues.openAt, 9)`. No `useState` or `useEffect` for anything animated.
6. **Load fonts before rendering** (`@remotion/google-fonts`, or `@remotion/fonts` with `staticFile()`); use `<Img>` for images so the frame waits for them.
7. **Stills at every cue, then the clip.**

Decision points:

- Result appears outside the zoomed view: pull back during the wait, or push the camera to the result before it lands. Never let it arrive unseen.
- A button is under 2% of the frame height at delivery size: frame tighter rather than enlarging the component.
- Vertical 9:16 cut: do not scale the landscape shot. Re-run the planners with a 1080 x 1920 output and tighter targets, or rebuild with the mobile layout.

## B. Shot from a recording

1. Record at twice the delivery size or more (2x device pixel ratio). Capture method belongs to `software-demo-production`.
2. Record with the system pointer hidden if the tool allows, and composite a planned pointer. A recorded pointer cannot be re-timed or re-scaled.
3. Plan the camera with `zoom_keyframes.py --raster` and keep the reported enlargement at or below 1.00.
4. Crop with sub-pixel boxes (Pillow `Image.resize(..., box=...)` in `examples/intermediate/`, or a CSS transform in Remotion over the video). Draw the pointer after cropping.

## C. Existing GSAP timeline

Use `useGsapTimeline()` from `@remotion/gsap`. It owns a paused timeline and seeks it to the current frame.

- The builder must be synchronous: no `onComplete`, `timeline.call()`, seeking or playback inside it.
- Tween DOM or SVG elements, not plain objects (compute numbers with `interpolate()`).
- Attach everything to the provided timeline; loose `gsap.to()` is rejected.
- No `"random(...)"` strings or random stagger.

Outside Remotion (a custom frame capture), the same idea: `timeline = gsap.timeline({paused: true})`, then `timeline.seek(frame / fps)` before each screenshot.

## D. Existing Motion (Framer Motion) animation

Remotion's third-party page lists Framer Motion as unsupported. Options, in order:

1. Port the targets to Remotion: a spring with `stiffness`, `damping`, `mass` maps to `spring({frame, fps, config: {stiffness, damping, mass}})`. Check overshoot by eye; settle thresholds differ.
2. Sample Motion's pure functions. `spring({keyframes: [0, 100], stiffness, damping, mass}).next(ms).value` and `cubicBezier(x1, y1, x2, y2)(t)` are deterministic in any order (`examples/advanced/seek-check.mjs`). `next()` returns one reused object: read `.value` immediately.

A duration-based Motion spring (`duration` and `bounce`) is overridden as soon as `stiffness`, `damping` or `mass` is set.

Tested against each other at 30 fps with three stiffness, damping and mass sets, the Remotion and Motion springs stay within 0.5% of the travel.

## E. Scroll choreography

1. Decide the two or three resting positions that show what matters.
2. One eased scroll per move (`{"action": "scroll", "delta": 520, "duration_ms": 800}`), then rest at least 0.6 s.
3. Keep a fixed header so the viewer keeps their place.
4. On a phone use `flick`, not `scroll`: the content follows the finger, then coasts. Do not flick past the end of the list; the planner does not know its height.
5. Translate the content (`ScrollArea`); never set `scrollTop` in a render.
6. Avoid parallax on text. Text scrolling faster than about a third of the viewport per second cannot be read, which is fine only if it is not meant to be.

## F. Existing CSS keyframes

Porting to `interpolate()` is the default and what Remotion's troubleshooting page asks for. When a `@keyframes` block is too intricate to port, freeze it and choose its time yourself; Remotion's third-party page names these two properties:

```tsx
const frame = useCurrentFrame();
const {fps} = useVideoConfig();
<div style={{animation: 'slide 1s linear both paused', animationDelay: `${-frame / fps}s`}} />
```

Keep `both`, so the end states hold. Subtract the start frame for a later cue. This does not work for `transition`, which needs a state change in live time.

## G. Plan fields

Coordinates are canvas pixels at zoom 1. A rectangle is `{"x", "y", "w", "h"}`.

**Cursor plan** (`cursor_path.py`)

| Level | Field | Meaning (default) |
|---|---|---|
| plan | `fps`, `start`, `steps` | required; `start` is `[x, y]`, optional for touch |
| plan | `seed` (0), `canvas.width` | repeatability; width for the strobe warning |
| plan | `pointer` | `mouse` (default) or `touch`: no travel, `x, y` are the contact point |
| `defaults` | `pace` (1), `min_move_ms` (250), `max_move_ms` (1200) | scale and clamp the Fitts time |
| `defaults` | `settle_ms` (120), `press_ms` (100), `after_ms` (250) | rests and button hold |
| `defaults` | `bow` (0.06), `aim_spread` (0.6), `fitts_a_ms` (230), `fitts_b_ms` (166) | path, landing and timing model |
| any step | `not_before_s` | hold until this time, then start the step |
| any step | `after_ms`; for `wait`, `ms` (500) | rest after the step |
| `move`, `click`, `double-click` | `target`; `duration_ms`, `pace`, `bow`, `aim_spread` | explicit `duration_ms` skips Fitts and the clamps |
| `click`, `double-click` | `settle_ms`, `press_ms`, `gap_ms` (80) | per-step override |
| `drag` | `target`, `to`; `grab_ms` (150), `drag_ms`, `release_ms` (100) | pick up, travel, drop |
| `scroll` | `delta`, `duration_ms` (700) | pixels, positive moves down the page |
| `flick` (touch) | `at` `[x, y]`, `delta`, `duration_ms` (900) | finger down for the first quarter and a third of the distance, then coasting |
| target steps | `scrolled: true` | the rectangle was measured with the page unscrolled; the current offset is subtracted |

Output: `frames` (x, y, down), `events` (down, up with frame and position), `scroll` offsets, `moves`.

**Zoom plan** (`zoom_keyframes.py`)

| Level | Field | Meaning (default) |
|---|---|---|
| plan | `fps`, `canvas`, `output`, `shots` | required |
| plan | `initial` (`"full"`), `tail_s` (0.5), `rho` (1.414), `pace` (1) | first view, final hold, how far travelling zooms pull out |
| plan or shot | `padding` (0.12), `max_zoom` (3) | margin as a fraction of the target; zoom limit |
| shot | `target` | rectangle or `"full"` |
| shot | `at_s` (end of the last move), `duration_ms` (from path length, 400 to 1600) | |
| shot | `path` | `auto`, `anchored` or `vanwijk` |
| shot | `timing` | `min-jerk`, `linear` or `[x1, y1, x2, y2]` |

For a 9:16 canvas most rows span the width, so a zoom has nowhere to go. Frame the part that matters (an icon and its label), or leave the camera still and let the content move.
