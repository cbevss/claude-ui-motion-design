# Compatibility

Status values: `Tested` (run here), `Documented, not tested` (from documentation), `Conceptual` (reasoned only). Tests were run on Windows 11.

| Component | Version | Status | Notes |
|---|---|---|---|
| Planner scripts | Python 3.13.14 | Tested | standard library only; written for 3.10+, older releases not run |
| Remotion, `@remotion/bundler`, `@remotion/renderer` | 4.0.551 | Tested | H.264 and still renders, concurrency 2 |
| `@remotion/gsap` with GSAP | 4.0.551 with 3.15.1 | Tested | `useGsapTimeline`, available from 4.0.517 |
| Motion pure functions | 15.0.3 | Tested | `spring`, `cubicBezier` in Node; `motion.*` React components not tried |
| Paused `@keyframes` driven by `animation-delay` | Remotion 4.0.551, Chrome 159 | Tested | stills rendered out of order |
| React | 19.3.1 | Tested | |
| TypeScript | 5.9.3 | Tested | `tsc --noEmit` on the example and components |
| Node.js | 26.15.1 | Tested | |
| Google Chrome as Remotion browser | 159 | Tested | `REMOTION_BROWSER` with `chromeMode: 'chrome-for-testing'` |
| Chrome Headless Shell downloaded by Remotion | | Documented, not tested | Remotion's default and its recommendation for consistent output |
| Pillow bitmap zoom | 13.0.0 | Tested | |
| FFmpeg | 9.1 | Tested | encoding the bitmap example and the GIF preview |
| matplotlib (basic plot) | 3.11.2 | Tested | |
| Linux, macOS | | Documented, not tested | paths are handled with `pathlib` and `node:path` |
| `@remotion/motion-blur` | | Documented, not tested | |
| Blender, After Effects | | Conceptual | the JSON tracks could be imported; no importer is provided |

## Licences that affect users

- **Remotion** is not open source in the usual sense. The free licence covers individuals, for-profit organisations with up to 3 employees, non-profit organisations and evaluation. Other organisations need a paid Company License. The licence FAQ adds that headcounts can combine when a client owns the Remotion project or several parties work on it, and that some public bodies and subsidiaries need written permission. The licence file says terms will change slightly in Remotion 5.0. Read the current text: <https://github.com/remotion-dev/remotion/blob/main/LICENSE.md> and <https://www.remotion.dev/docs/license/faq>.
- **GSAP** is free for commercial use under its own "no charge" standard licence, which prohibits use in competing visual animation builders. It is not an OSI licence.
- **Motion** is MIT.

The components in `templates/remotion/` are MIT, but running them requires Remotion under its terms.
