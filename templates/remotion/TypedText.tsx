import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {Keystroke} from './types';

/**
 * Shows the characters typed so far, from a typing_schedule.py `keys` array.
 * The caret is solid while keys arrive and blinks on a one second cycle when idle.
 */
export const TypedText: React.FC<{
  keys: Keystroke[];
  focusFrame: number;
  blurFrame?: number;
  placeholder?: string;
  caretColor?: string;
}> = ({keys, focusFrame, blurFrame = Infinity, placeholder = '', caretColor = '#3b6cff'}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const typed = keys.filter((k) => k.frame <= frame);
  const focused = frame >= focusFrame && frame < blurFrame;
  const lastChange = typed.length ? typed[typed.length - 1].frame : focusFrame;
  const idle = frame - lastChange;
  const caretOn = focused && (idle < fps / 2 || (idle - fps / 2) % fps >= fps / 2);
  return (
    <span style={{whiteSpace: 'pre'}}>
      {typed.map((k) => k.char).join('')}
      <span
        style={{
          display: 'inline-block',
          width: 3,
          height: '1.1em',
          marginLeft: 1,
          marginRight: -4,
          verticalAlign: 'text-bottom',
          background: caretColor,
          opacity: caretOn ? 1 : 0,
        }}
      />
      {typed.length === 0 && !focused ? <span style={{opacity: 0.45}}>{placeholder}</span> : null}
    </span>
  );
};
