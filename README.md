<p align="center">
  <img src="assets/banner.svg" alt="UI Motion Design: Make software look as good in motion as it does in use" width="100%">
</p>

# UI Motion Design

> With this skill installed, Claude can animate a product interface for video: the pointer, the clicks, the typing, the state changes and the camera, frame-exact and repeatable.

[![Validate](https://github.com/cbevss/claude-ui-motion-design/actions/workflows/validate.yml/badge.svg)](https://github.com/cbevss/claude-ui-motion-design/actions/workflows/validate.yml)
[![Release](https://img.shields.io/github/v/release/cbevss/claude-ui-motion-design?sort=semver)](https://github.com/cbevss/claude-ui-motion-design/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-informational)](https://agentskills.io)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-skill-8A63D2)](https://code.claude.com/docs/en/skills)

A screen recording shows what software does. A directed UI shot shows what the viewer should notice. This skill gives Claude a method for the second: plan the performance as data (where the pointer goes and when it presses, when keys land, where the camera looks), key every interface change to those events, and render it as React components or over a recording.

The planners are small Python scripts with no dependencies. The components are for Remotion, which has its own licence terms (see Compatibility).

<p align="center">
  <img src="assets/previews/demo.gif" alt="A fictional task app: the pointer opens a form, the camera pushes in, a title is typed and the new task appears" width="480">
</p>

*The six second shot from `examples/advanced/`, rendered with Remotion 4.0.551 (`render.mjs`) and reduced to GIF with FFmpeg 9.1. The product is fictional.*

## What it does

- Plans cursor movement: duration from Fitts' law, minimum-jerk speed, a slight bow, a seeded landing point, clicks, double-clicks, drags and scrolls, one sample per frame. Touch plans cover taps, drags and flicks.
- Turns target rectangles into zoom and pan keyframes: fixed-point zooms, or van Wijk and Nuij travel between distant details, with CSS transforms.
- Checks the pointer against the camera: jumps measured on screen, presses outside the view, both moving at once.
- Schedules typing from published inter-key intervals.
- Provides Remotion components for pointer, click ring, fingertip, typed text, browser and phone frames, spinner, skeleton, progress bar and scrolling.
- Holds motion duration and easing tokens and converts them to frames, CSS or TypeScript.
- Gives Claude rules and acceptance criteria for staging, timing, readability and honesty in product footage.

## Use cases

- A 15 second feature shot for a launch advert, built from the product's components.
- A landing page loop showing one task from click to result.
- Replacing a shaky or soft zoom over a screen recording.
- Repairing a Remotion render that flickers because it uses CSS or Framer Motion animation.
- Adapting an existing GSAP interaction to frame-exact rendering.

## Install

Requires [Claude Code](https://code.claude.com/docs/en/setup). The commands use the [`skills` CLI](https://github.com/vercel-labs/skills), which needs Node.js 22.20 or newer.

Every project on this machine:

```bash
npx skills add cbevss/claude-ui-motion-design --agent claude-code --global --yes
```

One project (run in the project root):

```bash
npx skills add cbevss/claude-ui-motion-design --agent claude-code --yes
```

Without Node.js, clone the repository into your skills folder under the skill's name:

```bash
git clone https://github.com/cbevss/claude-ui-motion-design.git ~/.claude/skills/ui-motion-design
```

On Windows PowerShell use `git clone https://github.com/cbevss/claude-ui-motion-design.git "$HOME\.claude\skills\ui-motion-design"`. For a single project, clone into `.claude/skills/ui-motion-design` inside it.

Start a new Claude Code session, or run `/reload-skills`, then type `/ui-motion-design`.

To update: `npx skills update ui-motion-design --global`. To remove: `npx skills remove ui-motion-design --global --agent claude-code`.

To install the whole collection, see [Cinematic Production Director](https://github.com/cbevss/claude-cinematic-production-director).

## Use

Claude loads the skill when a request matches its description, or you can call it directly with `/ui-motion-design` followed by the task.

```text
/ui-motion-design make an 8 second shot of creating an invoice in our React app
The cursor in our demo video looks robotic. Replace it with a believable one.
Zoom into the export panel in this 4K recording without making it blurry or shaky.
Rebuild this settings screen as Remotion components and animate turning on dark mode.
My Remotion render flickers where the Framer Motion drawer opens. Fix it.
Animate a search field being typed into, then results loading, for a 9:16 cut.
Turn our design system's motion tokens into frame counts for 30 and 60 fps.
```

## Example output

`python examples/basic/plot.py` plans two clicks at 60 fps and plots them:

![Two bowed pointer paths and their symmetric speed curves](assets/previews/cursor-velocity.png)

*Produced by `examples/basic/plot.py` with matplotlib 3.11.2.*

`examples/advanced/` keys a whole interface to the pointer's events. Stills at its cues:

![Eight labelled frames of the task app shot](assets/previews/contact-sheet.jpg)

*Produced by `examples/advanced/render.mjs` (Remotion 4.0.551) and `contact_sheet.py`.*

![Four stages of a list scrolling inside a phone frame](assets/previews/phone-scroll.jpg)

*The `PhoneScroll` composition: two touch flicks, stills from `render.mjs`, joined with FFmpeg.*

`examples/intermediate/` zooms a flat 3840 px recording without enlarging any source pixel:

![Four frames of a push in on a bar chart and a pull out](assets/previews/zoom-recording.jpg)

*Produced by `examples/intermediate/zoom_recording.py` with Pillow 13.0.0. The dashboard and its figures are made up.*

## Compatibility

| Component | Status |
|---|---|
| Planner scripts, Python 3.13.14 | Tested |
| Remotion 4.0.551, React 19.3.1, Node.js 26.15.1, TypeScript 5.9.3 | Tested |
| `@remotion/gsap` 4.0.551 with GSAP 3.15.1 | Tested |
| Motion 15.0.3 pure functions | Tested |
| Rendering with installed Chrome 159 | Tested |
| Remotion's automatic Chrome Headless Shell download | Documented, not tested |
| Linux and macOS | Documented, not tested |
| Importing the JSON tracks into Blender or After Effects | Conceptual |

**Remotion licence:** free for individuals, for-profit organisations with up to 3 employees, non-profit organisations and evaluation; other organisations need a paid Company License. See the [licence text](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md) and [FAQ](https://www.remotion.dev/docs/license/faq). GSAP is free under its own standard licence; Motion is MIT. Details: `references/compatibility.md`.

## Requirements

To use the guidance: Claude Code.

To run the scripts and examples:

- Planner scripts: Python 3.10 or newer, standard library only.
- Components and the advanced example: Node.js 22 or newer, Remotion 4, React, and a Chrome build (downloaded by Remotion or your own).
- Intermediate example: Pillow; FFmpeg for video output.
- Basic plot: matplotlib.

## Repository structure

```text
SKILL.md                 instructions Claude follows
references/              timing and maths, workflows, techniques, troubleshooting, checks, sources
scripts/                 cursor_path, zoom_keyframes, typing_schedule, motion_tokens, motion_core
templates/               motion tokens, cursor and zoom plans, shot brief
templates/remotion/      React components for Remotion
examples/basic/          one cursor plan and its speed plot
examples/intermediate/   zoom over a bitmap recording
examples/advanced/       Remotion compositions keyed to cursor events
tests/                   pytest suite and d3 reference vectors
assets/previews/         output of the examples
```

## Testing and validation

```bash
python -m pip install -r tests/requirements.txt
python scripts/validate.py
python -m pytest tests -q
```

The tests check the minimum-jerk and Fitts maths against known values, that pointer moves end exactly on their destination and peak at the middle at 1.875 times average speed, the zoom path against values from `d3-interpolate` 3.0.2, that fixed-point zooms keep one point still, that a flick is continuous at release, that the pointer and camera checks fire, the typing mean against the published figure, the token file, that the committed composition data matches its generator has no staging warnings and that each press lands on its target, and that each script's `--help` runs.

Local result on Windows 11, Python 3.13.14, Node.js 26.15.1: 38 passed. The GSAP and Motion check is skipped where Node.js or `examples/advanced/node_modules` is absent, as in CI, which runs the validator and tests on Ubuntu.

Run by hand and not in CI: the TypeScript check, the Remotion renders (one frame was rendered twice with identical bytes) and the FFmpeg encodes. Not tested: macOS, Linux rendering, 4K output, the automatic browser download.

## Troubleshooting

| Problem | Fix |
|---|---|
| Render flickers | remove CSS transitions and timers; compute from the frame |
| `Module not found` for `remotion` when rendering the example | run `npm install` inside `examples/advanced` and use its `render.mjs` |
| Browser download fails | set `REMOTION_BROWSER` to an installed Chrome |
| `npm run plan` cannot find `python` | run `python3 build_plan.py` |
| Zoomed text is soft | rebuild as components, or record at higher density |

More in `references/troubleshooting.md`.

## FAQ

**Do I need Remotion?** No. The planners write plain JSON and the bitmap example uses Pillow. The components need it.

**Why not use a real mouse recording?** It cannot be re-timed when the edit changes, and it carries hesitations. A planned pointer is regenerated from the targets.

**Are the movements statistically human?** They follow two well-known models and add a little variation. They are designed to read well on screen, not to imitate a particular person or to defeat bot detection.

**Can it use our design tokens?** Yes, if they are in the Design Tokens Community Group format for durations and cubic-beziers, or converted to it.

## Known limitations

- The pointer model is symmetric; real aimed movements often have a slower corrective phase.
- The fitted Fitts constants come from a 1992 mouse study and are a starting point.
- Grapheme splitting covers common cases, not the whole of Unicode UAX #29.
- When a travelling zoom starts or ends near a canvas edge, clamping changes the path slightly (reported as `clamped_frames`).
- Plans take target rectangles; nothing reads them from a live page.
- The planners do not know how long a list is, so a scroll can run past its end.
- The flick curve is an editorial model, not a copy of any platform's scroll physics.

## Related skills

- [software-demo-production](https://github.com/cbevss/claude-software-demo-production): scripting, capturing and finishing a whole demo video.
- [motion-graphics](https://github.com/cbevss/claude-motion-graphics): titles, callouts, shapes and data graphics.
- [advanced-animation-easing](https://github.com/cbevss/claude-advanced-animation-easing): curve and spring mathematics.
- [kinetic-typography](https://github.com/cbevss/claude-kinetic-typography): animated copy and reading time.
- [premium-product-commercials](https://github.com/cbevss/claude-premium-product-commercials): the structure of the advert.

The collection hub is [Cinematic Production Director](https://github.com/cbevss/claude-cinematic-production-director).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the ground rules and checks.

If this skill saves you time, a star helps other people find it.

## License

[MIT](LICENSE). No third-party media is bundled. Remotion, GSAP and Motion are installed separately under their own licences; `tests/d3_zoom_vectors.json` holds numbers computed with `d3-interpolate`, and `zoom_keyframes.py` ports its zoom formula (ISC licence, copyright Mike Bostock).
