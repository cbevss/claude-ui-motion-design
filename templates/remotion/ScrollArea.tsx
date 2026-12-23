import React from 'react';
import {useCurrentFrame} from 'remotion';
import {sampleAt} from './types';

/** Translates content by the `scroll` track from cursor_path.py. Never uses scrollTop. */
export const ScrollArea: React.FC<{
  offsets: number[];
  width: number;
  height: number;
  children: React.ReactNode;
}> = ({offsets, width, height, children}) => {
  const offset = sampleAt(offsets, useCurrentFrame());
  return (
    <div style={{position: 'relative', width, height, overflow: 'hidden'}}>
      <div style={{transform: `translateY(${-offset}px)`}}>{children}</div>
    </div>
  );
};
