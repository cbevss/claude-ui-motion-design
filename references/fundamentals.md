# Fundamentals

## Time and frames

A frame at rate `fps` lasts `1000 / fps` ms. Durations are chosen in milliseconds and converted once, rounding halves up (`floor(ms * fps / 1000 + 0.5)`). Under 3 frames a change does not read as motion: 70 ms at 30 fps is 2 frames, which is a cut with a ghost. Either make it a cut or give it 100 ms.

UI timings made for live use are tuned to someone who caused the change and knows where to look. A video viewer did neither. Keep the product's durations for the change itself, and add time **around** it: a rest before the press, a hold on the result.

| Source | Values |
|---|---|
| Carbon duration tokens | 70, 110, 150, 240, 400, 700 ms |
| Material 3 duration tokens | 50 to 1000 ms in 50 or 100 ms steps (short1 to extra-long4) |
| Nielsen Norman Group | about 100 ms for simple feedback, 200 to 300 ms for substantial changes such as modals, exits a little shorter than entrances, 500 ms starts to drag |
| Nielsen response limits | 0.1 s feels instant, 1 s keeps the train of thought, 10 s keeps attention |

Carbon curves (cubic-bezier x1, y1, x2, y2):

| Curve | Productive | Expressive |
|---|---|---|
| Standard | 0.2, 0, 0.38, 0.9 | 0.4, 0.14, 0.3, 1 |
| Entrance | 0, 0, 0.38, 0.9 | 0, 0, 0.3, 1 |
| Exit | 0.2, 0, 1, 0.9 | 0.4, 0.14, 1, 1 |

Entrances decelerate (they arrive), exits accelerate (they leave), moves between two resting places do both.

## Pointer movement

**Duration.** Fitts' law in the Shannon form: `MT = a + b * log2(D / W + 1)`, where `D` is the distance, `W` the target size and the logarithm is the index of difficulty in bits. MacKenzie and Buxton's mouse experiment on rectangular targets gives, with `W` the smaller of width and height, `MT = 230 + 166 ID` ms. It describes a fast, accurate user, which is what a demo wants. The constants depend on device and task; set `fitts_a_ms` and `fitts_b_ms` to change them, or `pace` to stretch every move.

Worked example: 1300 px to a 64 px button is `log2(1300/64 + 1) = 4.41` bits, 962 ms.

**Velocity.** A minimum-jerk reach covers the fraction `10t^3 - 15t^4 + 6t^5` of the distance at fraction `t` of the time. Speed is `30 t^2 (1-t)^2`: zero at both ends, one symmetric peak of 1.875 times the average at the middle. Flash and Hogan showed that unconstrained human point-to-point movements are roughly straight with bell-shaped speed profiles.

What the model leaves out: aimed pointing often has a fast first phase and a slower corrective phase, so real profiles lean late. For video the symmetric profile reads cleanly; do not add jittery corrections to look "human", because viewers read them as hesitation.

**Path.** `cursor_path.py` uses a cubic Bezier bowed sideways by at most 6% of the distance, sampled by arc length, so the speed along the curve is exactly the minimum-jerk speed.

**Landing.** Human endpoints scatter. The planner draws a Gaussian around the target centre (standard deviation 1/8 of each side) and clips it to the central 60%, so presses never look marginal.

**Strobing.** A pointer is small and high-contrast. When it travels more than a few times its own length between frames the eye sees separate pointers. The planner reports `peak_step_px = max distance between frames` and warns above 6% of canvas width (115 px at 1920). That threshold is editorial. A 2x zoom doubles the step on screen, so check the pair with `zoom_keyframes.py --cursor`.

## Camera

A view is `(cx, cy, w)`. Zoom factor is `widest_view / w`. The CSS transform for a canvas-sized layer with `transform-origin: 0 0` is `translate(tx, ty) scale(s)` with `s = output_width / w`, `tx = -(cx - w/2) * s`, `ty = -(cy - h/2) * s`.

**Width must change geometrically.** Equal ratios per frame look like equal speed, so use `w(t) = w0 * (w1/w0)^t`, not a linear blend.

**Anchored zoom.** Let `k = (w(t) - w0) / (w1 - w0)` and interpolate the centre by `k`. All four edges then move linearly in `k`, one canvas point stays fixed on screen, and every intermediate view lies between the two end views. Use this whenever one view contains the other.

**Travelling zoom.** To go from one detail to another, a straight pan at high zoom streaks past faster than it can be read. Van Wijk and Nuij's path zooms out, travels, and zooms in, at constant perceived velocity. The parameter `rho` (default the square root of 2) sets how much it zooms out: smaller is closer to a straight pan. The suggested duration is `|S| * 1000 * rho / sqrt(2)` ms, where `S` is the path length. `zoom_keyframes.py` is a port of d3's `interpolateZoom` and is tested against its output.

The path has non-zero velocity at its ends, so it is re-timed with minimum jerk here.

## Typing

From 136 million keystrokes by 168,960 volunteers (Dhakal et al. 2018):

| Group | Words per minute | Inter-key interval (ms) |
|---|---|---|
| All participants | 51.56 (SD 20.20) | 238.66 (SD 111.60) |
| Fastest 10% | 89.56 | 121.70 |
| Slowest 10% | 20.91 | 481.03 |

The paper reports a lower bound of about 60 ms and a right-skewed distribution. Those standard deviations are **between people**, so they do not say how one typist varies. `typing_schedule.py` therefore uses a lognormal with a coefficient of variation you choose (default 0.35, editorial), and adds pauses after spaces and punctuation (editorial). A word is 5 characters.

On screen, one or two characters per frame at 30 fps is already a blur of text. Keep typed strings short: 10 to 25 characters.

## Loading

| Real wait | Show |
|---|---|
| under 1 s | nothing, or the pressed state only |
| 2 to 10 s | spinner or skeleton |
| over 10 s | determinate progress bar with a way to cancel |

Those are product thresholds (Nielsen Norman Group gives the spinner and progress bar ranges). In a video, compress the wait to 0.5 to 1 s: long enough to show that work happened, short enough not to lose the viewer. A progress bar never moves backwards and should reach 100% before the result appears.
