import {registerRoot, Composition} from 'remotion';
import React from 'react';
import {BrakesVideo} from './Brakes.jsx';
import {EnginesVideo} from './Engines.jsx';
import {GearsVideo} from './Gears.jsx';
const Root = () => (<>
  <Composition id="Brakes" component={BrakesVideo} durationInFrames={300} fps={30} width={1080} height={1920} />
  <Composition id="Engines" component={EnginesVideo} durationInFrames={300} fps={30} width={1080} height={1920} />
  <Composition id="Gears" component={GearsVideo} durationInFrames={300} fps={30} width={1080} height={1920} />
</>);
registerRoot(Root);
