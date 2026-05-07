import React from 'react';
import { CameraIngest } from './components/CameraIngest';
import { ProcessedFeed } from './components/ProcessedFeed';

function App() {
  return (
    <div style={{ padding: '20px', fontFamily: 'system-ui, sans-serif', maxWidth: '800px', margin: '0 auto' }}>
      <h1>Real-Time Face Detection</h1>
      <p>Streaming <strong>without OpenCV</strong> via WebSockets & MediaPipe.</p>
      
      <div style={{ display: 'flex', gap: '20px', flexWrap: 'wrap', marginTop: '20px' }}>
        <CameraIngest />
        <ProcessedFeed />
      </div>
    </div>
  );
}

export default App;