import React, {useId} from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';

/** One turn per `periodMs`, computed from the frame. */
export const Spinner: React.FC<{size?: number; color?: string; periodMs?: number}> = ({
  size = 36,
  color = '#3b6cff',
  periodMs = 800,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const angle = ((frame / fps) * 1000 * 360) / periodMs;
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" style={{transform: `rotate(${angle % 360}deg)`}}>
      <circle cx="12" cy="12" r="9" fill="none" stroke={color} strokeWidth="3" strokeOpacity="0.2" />
      <path d="M12 3 A9 9 0 0 1 21 12" fill="none" stroke={color} strokeWidth="3" strokeLinecap="round" />
    </svg>
  );
};

/** A placeholder bar with a soft highlight. SVG, so no CSS background-image is needed. */
export const Skeleton: React.FC<{width: number; height: number; periodMs?: number}> = ({
  width,
  height,
  periodMs = 1400,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const id = useId().replace(/:/g, '');
  const t = (((frame / fps) * 1000) % periodMs) / periodMs;
  const band = width * 0.5;
  return (
    <svg width={width} height={height} style={{display: 'block'}}>
      <defs>
        <linearGradient id={`g${id}`} x1="0" x2="1" y1="0" y2="0">
          <stop offset="0" stopColor="#ffffff" stopOpacity="0" />
          <stop offset="0.5" stopColor="#ffffff" stopOpacity="0.7" />
          <stop offset="1" stopColor="#ffffff" stopOpacity="0" />
        </linearGradient>
        <clipPath id={`c${id}`}>
          <rect width={width} height={height} rx={height / 3} />
        </clipPath>
      </defs>
      <g clipPath={`url(#c${id})`}>
        <rect width={width} height={height} fill="#e3e7ef" />
        <rect x={-band + t * (width + band)} width={band} height={height} fill={`url(#g${id})`} />
      </g>
    </svg>
  );
};

/** Determinate bar. `value` is 0 to 1 and must never go backwards. */
export const ProgressBar: React.FC<{value: number; width: number; color?: string}> = ({
  value,
  width,
  color = '#3b6cff',
}) => (
  <div style={{width, height: 8, borderRadius: 4, background: '#e3e7ef', overflow: 'hidden'}}>
    <div style={{width: width * Math.min(1, Math.max(0, value)), height: 8, background: color}} />
  </div>
);
