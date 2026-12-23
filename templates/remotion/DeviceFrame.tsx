import React from 'react';

/** A neutral browser window or phone body drawn in CSS. No real product is imitated. */
export const DeviceFrame: React.FC<{
  kind: 'browser' | 'phone';
  x: number;
  y: number;
  width: number;
  height: number;
  address?: string;
  children: React.ReactNode;
}> = ({kind, x, y, width, height, address = 'app.example.com', children}) => {
  const browser = kind === 'browser';
  const bezel = browser ? 0 : Math.round(width * 0.035);
  const bar = browser ? 64 : 0;
  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        width,
        height,
        boxSizing: 'border-box',
        padding: bezel,
        borderRadius: browser ? 18 : width * 0.14,
        background: browser ? '#e9ebf0' : '#15171c',
        boxShadow: '0 30px 80px rgba(10,16,40,0.28)',
        overflow: 'hidden',
      }}
    >
      {browser ? (
        <div style={{height: bar, display: 'flex', alignItems: 'center', gap: 12, padding: '0 24px'}}>
          {[0, 1, 2].map((i) => (
            <div key={i} style={{width: 14, height: 14, borderRadius: 7, background: '#b9bec9'}} />
          ))}
          <div
            style={{
              marginLeft: 28,
              height: 36,
              width: 420,
              borderRadius: 18,
              background: '#ffffff',
              color: '#5b6272',
              font: '18px/36px sans-serif',
              paddingLeft: 20,
            }}
          >
            {address}
          </div>
        </div>
      ) : null}
      <div
        style={{
          position: 'relative',
          width: width - bezel * 2,
          height: height - bezel * 2 - bar,
          borderRadius: browser ? 0 : width * 0.105,
          overflow: 'hidden',
          background: '#ffffff',
        }}
      >
        {children}
      </div>
    </div>
  );
};
