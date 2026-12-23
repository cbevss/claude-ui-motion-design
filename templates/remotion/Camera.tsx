import React from 'react';
import {useCurrentFrame} from 'remotion';
import {CameraSample, sampleAt} from './types';

/**
 * Applies the transforms from zoom_keyframes.py to a canvas-sized layer.
 * No will-change and no CSS transition: the frame number is the only clock.
 */
export const Camera: React.FC<{
  samples: CameraSample[];
  width: number;
  height: number;
  children: React.ReactNode;
}> = ({samples, width, height, children}) => {
  const {scale, tx, ty} = sampleAt(samples, useCurrentFrame());
  return (
    <div
      style={{
        position: 'absolute',
        width,
        height,
        transformOrigin: '0 0',
        transform: `translate(${tx}px, ${ty}px) scale(${scale})`,
      }}
    >
      {children}
    </div>
  );
};
