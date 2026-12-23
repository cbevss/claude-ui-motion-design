// Proves that GSAP and Motion values can be sampled by frame number in any order.
import {gsap} from 'gsap';
import {cubicBezier, spring} from 'motion';
import assert from 'node:assert/strict';

const fps = 30;
const order = [0, 1, 2, 3, 6, 9, 15, 30];
const shuffled = [15, 0, 30, 2, 9, 1, 6, 3];

const target = {x: 0};
const timeline = gsap.timeline({paused: true});
timeline.to(target, {x: 100, duration: 0.3, ease: 'power2.out'}).to(target, {x: 40, duration: 0.2});
const fromGsap = (frame) => {
  timeline.seek(frame / fps, true);
  return Number(target.x.toFixed(4));
};

const generator = spring({keyframes: [0, 100], stiffness: 300, damping: 30, mass: 1});
const fromMotion = (frame) => Number(generator.next((frame / fps) * 1000).value.toFixed(4));

const curve = cubicBezier(0.4, 0.14, 0.3, 1);
const fromCurve = (frame) => Number(curve(Math.min(1, frame / 9)).toFixed(4));

for (const [name, sample] of Object.entries({gsap: fromGsap, motionSpring: fromMotion, motionBezier: fromCurve})) {
  const ordered = new Map(order.map((f) => [f, sample(f)]));
  for (const f of shuffled) assert.equal(sample(f), ordered.get(f), `${name} differs at frame ${f}`);
  console.log(name.padEnd(13), order.map((f) => `${f}:${ordered.get(f)}`).join('  '));
}

// next() hands back one reused object, so read .value before calling it again.
const first = generator.next(100);
const second = generator.next(500);
console.log('motion generator reuses its state object:', first === second);
console.log('seek-check passed');
