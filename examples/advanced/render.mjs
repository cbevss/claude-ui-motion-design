// Renders the composition headlessly at half size (960x540).
//   node render.mjs                        out/demo.mp4
//   node render.mjs --stills 0,50,112      out/still-<frame>.png
//   node render.mjs --frames 0-95          out/demo-0-95.mp4, part of the clip
//   node render.mjs --composition PhoneScroll --stills 0,30,100
// Set REMOTION_BROWSER to an installed Chrome binary to skip Remotion's browser download.
import {bundle} from '@remotion/bundler';
import {renderMedia, renderStill, selectComposition} from '@remotion/renderer';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const stills = args.includes('--stills') ? args[args.indexOf('--stills') + 1].split(',').map(Number) : null;
const range = args.includes('--frames') ? args[args.indexOf('--frames') + 1].split('-').map(Number) : null;
const id = args.includes('--composition') ? args[args.indexOf('--composition') + 1] : 'Demo';
const prefix = id === 'Demo' ? 'still' : `${id}-still`;
const browser = process.env.REMOTION_BROWSER
  ? {browserExecutable: process.env.REMOTION_BROWSER, chromeMode: 'chrome-for-testing'}
  : {};

const serveUrl = await bundle({
  entryPoint: path.join(here, 'src', 'index.tsx'),
  // The components live outside this folder, so resolve packages from this node_modules.
  webpackOverride: (config) => ({
    ...config,
    resolve: {...config.resolve, modules: [path.join(here, 'node_modules'), 'node_modules']},
  }),
});
const composition = await selectComposition({serveUrl, id, ...browser});

if (stills) {
  for (const frame of stills) {
    const output = path.join(here, 'out', `${prefix}-${frame}.png`);
    await renderStill({composition, serveUrl, output, frame, scale: 0.5, ...browser});
    console.log(`wrote out/${prefix}-${frame}.png`);
  }
} else {
  const file = `${id.toLowerCase()}${range ? `-${range.join('-')}` : ''}.mp4`;
  await renderMedia({
    composition,
    serveUrl,
    codec: 'h264',
    crf: 18,
    scale: 0.5,
    concurrency: 2,
    frameRange: range,
    outputLocation: path.join(here, 'out', file),
    ...browser,
  });
  console.log(`wrote out/${file}`);
}
