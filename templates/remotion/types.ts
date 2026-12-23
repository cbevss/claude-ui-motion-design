// Shapes written by the Python planners in scripts/.
export type CursorSample = {f: number; x: number; y: number; down: boolean};
export type CursorEvent = {type: 'down' | 'up'; frame: number; x: number; y: number};
export type CameraSample = {f: number; scale: number; tx: number; ty: number};
export type Keystroke = {frame: number; char: string};

/** The sample for a frame, holding the first or last one outside the planned range. */
export const sampleAt = <T,>(samples: T[], frame: number): T =>
  samples[Math.max(0, Math.min(samples.length - 1, Math.round(frame)))];
