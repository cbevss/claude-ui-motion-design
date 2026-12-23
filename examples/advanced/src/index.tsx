import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {Demo} from './Demo';
import {PhoneScroll} from './PhoneScroll';
import plan from './plan.json';
import scroll from './scroll.json';

const {width, height} = plan.layout.canvas;

const Root: React.FC = () => (
  <>
    <Composition id="Demo" component={Demo} durationInFrames={plan.durationInFrames} fps={plan.fps}
      width={width} height={height} />
    <Composition id="PhoneScroll" component={PhoneScroll} durationInFrames={scroll.durationInFrames}
      fps={scroll.fps} width={width} height={height} />
  </>
);

registerRoot(Root);
