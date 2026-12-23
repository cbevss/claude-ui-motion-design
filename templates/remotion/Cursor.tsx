import React from 'react';
import {useCurrentFrame} from 'remotion';
import {CursorSample, sampleAt} from './types';

/**
 * Arrow pointer whose tip (the hot spot) sits exactly on the sample position.
 * `zoom` is the camera scale; `zoomFollow` 1 lets the pointer grow with the UI, 0 keeps
 * its on-screen size constant.
 */
export const Cursor: React.FC<{
  samples: CursorSample[];
  size?: number;
  zoom?: number;
  zoomFollow?: number;
}> = ({samples, size = 40, zoom = 1, zoomFollow = 0.5}) => {
  const {x, y, down} = sampleAt(samples, useCurrentFrame());
  const scale = Math.pow(zoom, zoomFollow - 1) * (down ? 0.88 : 1);
  return (
    <svg
      width={size}
      height={size * 1.4}
      viewBox="0 0 20 28"
      style={{
        position: 'absolute',
        left: x,
        top: y,
        overflow: 'visible',
        transformOrigin: '0 0',
        transform: `scale(${scale})`,
        filter: 'drop-shadow(0 2px 3px rgba(0,0,0,0.35))',
      }}
    >
      <path
        d="M0 0 L0 22 L5.4 17.4 L9 26 L13.2 24.2 L9.6 15.8 L17 15.2 Z"
        fill="#111418"
        stroke="#ffffff"
        strokeWidth={1.6}
        strokeLinejoin="round"
      />
    </svg>
  );
};
