import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {DeviceFrame, ProgressBar, ScrollArea, Touch, progress} from '../../../templates/remotion';
import data from './scroll.json';

const events = data.events as React.ComponentProps<typeof Touch>['events'];

const names = ['Groceries', 'Train ticket', 'Studio rent', 'Lunch', 'Books', 'Cloud storage', 'Bicycle repair',
  'Coffee', 'Printer paper', 'Cinema', 'Water bill', 'Plants', 'Stamps', 'Gym', 'Paint', 'Light bulbs'];

export const PhoneScroll: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#cfd6e6', fontFamily: 'Arial, Helvetica, sans-serif', color: '#1b2234'}}>
      <DeviceFrame kind="phone" x={690} y={40} width={540} height={1000}>
        <div style={{padding: '48px 36px 20px', fontSize: 40, fontWeight: 700}}>Spending</div>
        <div style={{padding: '0 36px 24px'}}>
          <ProgressBar width={430} value={progress(frame, 0, 45) * 0.68} />
          <div style={{fontSize: 22, color: '#5b6272', marginTop: 10}}>68% of this month's budget</div>
        </div>
        <ScrollArea offsets={data.scroll} width={502} height={760}>
          {names.map((name, i) => (
            <div key={name} style={{height: 110, margin: '0 36px', borderBottom: '2px solid #e6e9f0',
              display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: 28}}>
              <span>{name}</span>
              <span style={{color: '#5b6272'}}>{((i * 37) % 53) + 4}.00</span>
            </div>
          ))}
        </ScrollArea>
      </DeviceFrame>
      <Touch samples={data.touch} events={events} size={62} />
    </AbsoluteFill>
  );
};
