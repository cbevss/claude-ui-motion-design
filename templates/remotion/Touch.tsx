import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {CursorEvent, CursorSample, sampleAt} from './types';

/**
 * A translucent fingertip for touch UI, from a cursor_path.py plan with "pointer": "touch".
 * It appears just before contact, follows the finger while down and fades after release.
 * `size` is the disc diameter in canvas pixels: 44 design pixels times the device scale.
 */
export const Touch: React.FC<{
  samples: CursorSample[];
  events: CursorEvent[];
  size?: number;
  color?: string;
  fadeMs?: number;
}> = ({samples, events, size = 88, color = '#1b2234', fadeMs = 200}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const lead = Math.max(1, Math.round(0.07 * fps));
  const fade = Math.max(1, Math.round((fadeMs / 1000) * fps));
  const downs = events.filter((e) => e.type === 'down');
  const ups = events.filter((e) => e.type === 'up');
  return (
    <>
      {downs.map((start, i) => {
        const end = ups[i];
        if (!end || frame < start.frame - lead || frame >= end.frame + fade) return null;
        const before = Math.min(1, Math.max(0, (start.frame - frame) / (lead + 1)));
        const after = Math.min(1, Math.max(0, (frame - end.frame + 1) / fade));
        const at = frame < start.frame ? start : frame >= end.frame ? end : sampleAt(samples, frame);
        const r = (size / 2) * (1 + 0.35 * before + 0.5 * after);
        return (
          <div
            key={start.frame}
            style={{
              position: 'absolute',
              left: at.x - r,
              top: at.y - r,
              width: r * 2,
              height: r * 2,
              boxSizing: 'border-box',
              borderRadius: '50%',
              background: color,
              border: '3px solid #ffffff',
              opacity: 0.38 * (1 - before) * (1 - after),
            }}
          />
        );
      })}
    </>
  );
};
