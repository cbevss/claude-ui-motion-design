import {Easing, interpolate} from 'remotion';

/** 10t^3 - 15t^4 + 6t^5: zero velocity and acceleration at both ends. */
export const minJerk = (t: number): number => {
  const c = Math.min(1, Math.max(0, t));
  return c * c * c * (10 + c * (-15 + 6 * c));
};

export const ease = {
  // Carbon expressive curves, the same values as templates/motion-tokens.json.
  enter: Easing.bezier(0, 0, 0.3, 1),
  exit: Easing.bezier(0.4, 0.14, 1, 1),
  move: Easing.bezier(0.4, 0.14, 0.3, 1),
};

/** 0 before `start`, 1 from `start + frames`, eased between. Clamped on both sides. */
export const progress = (
  frame: number,
  start: number,
  frames: number,
  easing: (t: number) => number = ease.enter,
): number =>
  interpolate(frame, [start, start + Math.max(1, frames)], [0, 1], {
    easing,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
