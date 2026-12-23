import {useGsapTimeline} from '@remotion/gsap';
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {
  Camera,
  ClickRipple,
  Cursor,
  DeviceFrame,
  Skeleton,
  Spinner,
  TypedText,
  ease,
  progress,
  sampleAt,
} from '../../../templates/remotion';
import plan from './plan.json';

const {layout, cues, camera, cursor, keys} = plan;
const events = plan.events as React.ComponentProps<typeof ClickRipple>['events'];
const box = (r: {x: number; y: number; w: number; h: number}): React.CSSProperties => ({
  position: 'absolute',
  left: r.x,
  top: r.y,
  width: r.w,
  height: r.h,
  boxSizing: 'border-box',
});
// The browser frame's content area in canvas coordinates.
const page = {x: 60, y: 114, w: 1800, h: 916};
const FONT = 'Arial, Helvetica, sans-serif';
const rows = ['Collect customer quotes', 'Check pricing table', 'Record product tour', 'Book review meeting'];

const Row: React.FC<{title: string; highlight?: number}> = ({title, highlight = 0}) => (
  <div
    style={{
      height: 92,
      marginBottom: 16,
      borderRadius: 14,
      border: '2px solid #e6e9f0',
      background: highlight > 0 ? `rgba(59,108,255,${0.12 * highlight})` : '#ffffff',
      display: 'flex',
      alignItems: 'center',
      gap: 24,
      padding: '0 30px',
      boxSizing: 'border-box',
    }}
  >
    <div style={{width: 30, height: 30, borderRadius: 8, border: '3px solid #b8c0d0'}} />
    <span style={{fontSize: 30}}>{title}</span>
  </div>
);

// A GSAP timeline that Remotion seeks: the toast for the finished action.
const Toast: React.FC = () => {
  const scope = useGsapTimeline<HTMLDivElement>(({timeline, selector}) => {
    timeline.fromTo(
      selector('[data-toast]'),
      {y: 40, opacity: 0},
      {y: 0, opacity: 1, duration: 0.3, ease: 'power2.out', immediateRender: true},
      (cues.loadedAt + 3) / plan.fps,
    );
  });
  return (
    <div ref={scope}>
      <div
        data-toast
        style={{
          ...box(layout.toast),
          borderRadius: 14,
          background: '#16213a',
          color: '#ffffff',
          font: `28px/76px ${FONT}`,
          paddingLeft: 32,
          opacity: 0,
        }}
      >
        Task created
      </div>
    </div>
  );
};

export const Demo: React.FC = () => {
  const frame = useCurrentFrame();
  const {width, height} = layout.canvas;
  const pointer = sampleAt(cursor, frame);
  const pressed = (r: {x: number; y: number; w: number; h: number}) =>
    pointer.down && pointer.x >= r.x && pointer.x <= r.x + r.w && pointer.y >= r.y && pointer.y <= r.y + r.h;

  // Panel: 300 ms in, 200 ms out.
  const opened = progress(frame, cues.openAt, 9, ease.enter);
  const closed = progress(frame, cues.loadedAt, 6, ease.exit);
  const panelShift = (1 - opened + closed) * (layout.panel.w + 120);
  const loading = frame >= cues.submitAt && frame < cues.loadedAt;
  const added = progress(frame, cues.loadedAt, 9, ease.enter);
  const highlight = 1 - progress(frame, cues.loadedAt + 18, 12, ease.move);

  return (
    <AbsoluteFill style={{background: '#cfd6e6', fontFamily: FONT, color: '#1b2234'}}>
      <Camera samples={camera} width={width} height={height}>
        <DeviceFrame kind="browser" x={60} y={50} width={1800} height={980} address="tasks.example.com">
          <AbsoluteFill style={{background: '#f6f7fa'}}>
            <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: 300, background: '#16213a'}}>
              <div style={{color: '#ffffff', fontSize: 34, fontWeight: 700, padding: '40px 36px'}}>Fieldnote</div>
              {['Inbox', 'Launch plan', 'Reports'].map((name, i) => (
                <div
                  key={name}
                  style={{
                    color: '#d7def0',
                    fontSize: 26,
                    padding: '18px 36px',
                    background: i === 1 ? '#2a3a63' : 'transparent',
                  }}
                >
                  {name}
                </div>
              ))}
            </div>
          </AbsoluteFill>
        </DeviceFrame>
        <div style={{position: 'absolute', left: layout.list.x, top: 200, fontSize: 52, fontWeight: 700}}>
          Launch plan
        </div>
        <div
          style={{
            ...box(layout.newTask),
            borderRadius: 14,
            background: pressed(layout.newTask) ? '#2a51c9' : '#3b6cff',
            color: '#ffffff',
            fontSize: 30,
            lineHeight: `${layout.newTask.h}px`,
            textAlign: 'center',
          }}
        >
          New task
        </div>
        <div style={box(layout.list)}>
          <div style={{height: 108 * added, opacity: added, overflow: 'hidden'}}>
            <Row title="Review copy" highlight={highlight} />
          </div>
          {rows.map((title) => (
            <Row key={title} title={title} />
          ))}
        </div>
        {/* The panel slides under the browser chrome, so it is clipped to the page area. */}
        <div style={{...box(page), overflow: 'hidden'}}>
          {/* Children keep canvas coordinates: the same rectangles the cursor was planned on. */}
          <div style={{position: 'absolute', left: -page.x, top: -page.y, transform: `translateX(${panelShift}px)`}}>
            <div
              style={{
                ...box(layout.panel),
                background: '#ffffff',
                borderRadius: 18,
                boxShadow: '0 24px 70px rgba(10,16,40,0.25)',
              }}
            />
            <div style={{position: 'absolute', left: 1176, top: 214, width: 600, fontSize: 40, fontWeight: 700}}>
              New task
            </div>
            <div style={{position: 'absolute', left: 1176, top: 306, width: 300, fontSize: 24, color: '#5b6272'}}>
              Title
            </div>
            <div
              style={{
                ...box(layout.titleField),
                borderRadius: 12,
                border: `3px solid ${frame >= cues.focusAt ? '#3b6cff' : '#d5dae5'}`,
                fontSize: 34,
                lineHeight: `${layout.titleField.h - 6}px`,
                paddingLeft: 22,
              }}
            >
              <TypedText
                keys={keys}
                focusFrame={cues.focusAt}
                blurFrame={cues.submitAt}
                placeholder="What needs doing?"
              />
            </div>
            <div
              style={{
                ...box(layout.create),
                borderRadius: 12,
                background: pressed(layout.create) ? '#2a51c9' : '#3b6cff',
                color: '#ffffff',
                fontSize: 30,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              {loading ? <Spinner size={38} color="#ffffff" /> : 'Create'}
            </div>
            <div style={{position: 'absolute', left: 1176, top: 576, opacity: loading ? 1 : 0}}>
              {[588, 520, 420].map((w) => (
                <div key={w} style={{marginBottom: 12}}>
                  <Skeleton width={w} height={20} />
                </div>
              ))}
            </div>
          </div>
        </div>
        <Toast />
        <ClickRipple events={events} />
        <Cursor samples={cursor} zoom={sampleAt(camera, frame).scale} size={38} />
      </Camera>
    </AbsoluteFill>
  );
};
