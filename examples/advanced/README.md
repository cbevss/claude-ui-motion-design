# Advanced: a six second product shot in Remotion

A fictional task app. The pointer presses "New task", a panel slides in, the camera pushes in, the title is typed, "Create" is pressed, the camera pulls back during the wait and the new row and toast arrive in full view. Every UI change is keyed to the pointer's own press and release frames. The pointer rests while the camera moves and while text is typed. A second composition, `PhoneScroll`, shows two touch flicks with rests inside a phone frame.

| File | Role |
|---|---|
| `layout.json` | the rectangles shared by UI and planners |
| `build_plan.py` | writes `src/plan.json` and `src/scroll.json` |
| `src/Demo.tsx` | the composition, including a GSAP toast |
| `render.mjs` | headless render with Remotion |
| `contact_sheet.py` | lays stills out on one sheet (Pillow) |
| `seek-check.mjs` | GSAP and Motion sampled in any order give equal values |

In this folder (Node.js 22+, Python 3.10+; the repository must be intact because the components are imported from `../../templates/remotion`):

```bash
npm install
npm run plan
npm run typecheck
npm run seek-check
npm run stills
npm run render
node render.mjs --composition PhoneScroll --stills 0,17,30,105
python contact_sheet.py
```

Remotion downloads Chrome Headless Shell on first render. To use an installed Chrome, set `REMOTION_BROWSER` to its executable first.

Expected: cues `openAt 25, focusAt 72, submitAt 126, loadedAt 150`, typing on frames 76 to 103, no planner warnings, and `out/demo.mp4` at 960 x 540, 30 fps, 192 frames. The toast is still for the last second.

Remotion's licence: free for individuals, for-profit organisations with up to 3 employees and non-profits; others need a Company License.

Status: Tested with Remotion 4.0.551, React 19.3.1, GSAP 3.15.1, Motion 15.0.3, TypeScript 5.9.3, Node.js 26.15.1 and Chrome 159 (via `REMOTION_BROWSER`). The automatic browser download was not exercised.

The committed `assets/previews/phone-scroll.jpg` is the four phone stills cropped to the handset and joined with FFmpeg:

```bash
ffmpeg -i out/PhoneScroll-still-0.png -i out/PhoneScroll-still-17.png -i out/PhoneScroll-still-30.png -i out/PhoneScroll-still-105.png -filter_complex "[0]crop=320:540:320:0[a];[1]crop=320:540:320:0[b];[2]crop=320:540:320:0[c];[3]crop=320:540:320:0[d];[a][b][c][d]hstack=4,scale=960:-1" -q:v 3 ../../assets/previews/phone-scroll.jpg
```

The committed `assets/previews/demo.gif` was made from a clip rendered in two parts and joined without re-encoding, which gives the same 192 frames:

```bash
node render.mjs --frames 0-95
node render.mjs --frames 96-191
printf "file 'demo-0-95.mp4'\nfile 'demo-96-191.mp4'\n" > out/parts.txt
ffmpeg -f concat -safe 0 -i out/parts.txt -c copy out/demo.mp4
```

It was then reduced to 480 px at 15 fps:

```bash
ffmpeg -i out/demo.mp4 -vf "fps=15,scale=480:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=bayer:bayer_scale=4" -loop 0 ../../assets/previews/demo.gif
```
