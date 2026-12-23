import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {CursorEvent} from './types';

/** A ring at each mouse-down point, drawn under the cursor. */
export const ClickRipple: React.FC<{
  events: CursorEvent[];
  color?: string;
  radius?: number;
  durationMs?: number;
}> = ({events, color = '#3b6cff', radius = 44, durationMs = 400}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const frames = Math.round((durationMs / 1000) * fps);
  return (
    <>
      {events
        .filter((e) => e.type === 'down' && frame >= e.frame && frame < e.frame + frames)
        .map((e) => {
          const t = (frame - e.frame + 1) / frames;
          const r = radius * (0.35 + 0.65 * (1 - Math.pow(1 - t, 3)));
          return (
            <div
              key={e.frame}
              style={{
                position: 'absolute',
                left: e.x - r,
                top: e.y - r,
                width: r * 2,
                height: r * 2,
                boxSizing: 'border-box',
                borderRadius: '50%',
                border: `4px solid ${color}`,
                opacity: 1 - t,
              }}
            />
          );
        })}
    </>
  );
};
