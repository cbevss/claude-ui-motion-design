# Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Elements flicker or jump between frames | animation running on the browser's clock: CSS `transition` or `@keyframes`, `setTimeout`, `requestAnimationFrame` | compute the style from `useCurrentFrame()` |
| Different result on each render | `Math.random()` or current date | Remotion's `random(seed)`, or precompute in the planner; pass dates as props |
| Font changes partway through | frame captured before the web font loaded | `@remotion/fonts` or `@remotion/google-fonts` `loadFont()` |
| Image missing in some frames | plain `<img>` or CSS background image not awaited | `<Img>` from Remotion; avoid `background-image` |
| `useCurrentFrame()` is offset inside a `Sequence` | it returns the frame relative to the sequence | pass the global frame as a prop, or make cues relative |
| `interpolate` values run past the end | default extrapolation is `extend` | `extrapolateLeft: 'clamp', extrapolateRight: 'clamp'` |
| `Module not found: remotion` when importing components from outside the project | bundler resolves from the file's folder | copy the components into `src/`, or set `resolve.modules` in `webpackOverride` as `examples/advanced/render.mjs` does |
| Remotion tries to download a browser, or the download fails | default is Chrome Headless Shell | `npx remotion browser ensure` with network access, or set `browserExecutable` (in the example: `REMOTION_BROWSER`) |
| Ripple or pointer lands beside the button | UI coordinates and plan coordinates differ (frame offsets, padding, scroll) | one layout file in canvas coordinates; put pointer and UI in the same camera layer |
| Scrolled content does not match the click | the target rectangle was measured before scrolling | add `"scrolled": true` to the step, or subtract the offset yourself |
| `move N does not change the view` | the target with padding already fills the canvas width or height, usual in 9:16 | frame a smaller part, cut `padding`, or drop the move |
| `pointer and camera both move fast` | a pointer move overlaps a zoom | raise `after_ms` or `not_before_s`, or move the shot's `at_s` |
| Zoom "breathes" or drifts | centre and scale eased independently | use `zoom_keyframes.py` (anchored path) |
| `shot N: at_s ... overlaps the previous move` | a shot starts before the last one ends | later `at_s`, shorter `duration_ms`, or omit `at_s` to start immediately |
| Panel slides in over the browser chrome or beyond the device | not clipped | wrap it in an `overflow: hidden` box the size of the page area |
| GIF preview is banded or large | 256-colour limit | `palettegen`/`paletteuse`, 12 to 15 fps, 480 px wide; deliver MP4 |
