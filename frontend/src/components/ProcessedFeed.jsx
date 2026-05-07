import React, { useRef, useCallback } from 'react';
import { useWebSocket } from '../hooks/useWebSocket';

export const ProcessedFeed = () => {
  const imgRef = useRef(null);

  // Callback to handle incoming bytes from the backend
  const handleIncomingFrame = useCallback((event) => {
    if (imgRef.current) {
      // Convert raw bytes to a Blob, then create a temporary local URL for the <img> tag
      const blob = new Blob([event.data], { type: 'image/jpeg' });
      const url = URL.createObjectURL(blob);
      imgRef.current.src = url;
      
      // Cleanup the URL immediately after it loads to prevent memory leaks in the browser!
      imgRef.current.onload = () => URL.revokeObjectURL(url);
    }
  }, []);

  // Connect to the output websocket
  const { isConnected } = useWebSocket("ws://localhost:8000/api/v1/stream/out", handleIncomingFrame);

  return (
    <div style={{ padding: '10px', border: '1px solid #ccc', borderRadius: '8px' }}>
      <h3>2. Processed Output (Consumer)</h3>
      <p>WebSocket Status: <strong style={{ color: isConnected ? 'green' : 'red' }}>
        {isConnected ? 'Connected' : 'Disconnected'}
      </strong></p>
      
      <div style={{ marginTop: '10px' }}>
        {/* This image tag receives the frames drawn by Pillow */}
        <img 
          ref={imgRef} 
          width="320" 
          height="240" 
          alt="Waiting for stream..." 
          style={{ background: '#000', border: '2px solid red' }} 
        />
      </div>
    </div>
  );
};