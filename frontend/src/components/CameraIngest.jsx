import React, { useRef, useEffect, useState } from 'react';
import { useWebSocket } from '../hooks/useWebSocket';

export const CameraIngest = () => {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const [isStreaming, setIsStreaming] = useState(false);

  // Connect to the ingest websocket using our custom hook
  const { isConnected, sendMessage } = useWebSocket("ws://localhost:8000/api/v1/stream/ingest");

  const startCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true });
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        setIsStreaming(true);
      }
    } catch (err) {
      console.error("Error accessing webcam:", err);
      alert("Please allow webcam access to test the pipeline.");
    }
  };

  useEffect(() => {
    let interval;
    if (isStreaming && isConnected) {
      interval = setInterval(() => {
        if (canvasRef.current && videoRef.current) {
          const ctx = canvasRef.current.getContext('2d');
          
          // Draw the current video frame onto the canvas
          ctx.drawImage(videoRef.current, 0, 0, canvasRef.current.width, canvasRef.current.height);
          
          // Extract bytes as JPEG and send via WebSocket
          canvasRef.current.toBlob((blob) => {
            if (blob) {
              sendMessage(blob);
            }
          }, 'image/jpeg', 0.8); // 0.8 quality to keep payload small and fast
        }
      }, 100); // 10 FPS (100ms interval) - perfect for real-time web streaming
    }
    return () => clearInterval(interval);
  }, [isStreaming, isConnected, sendMessage]);

  return (
    <div style={{ padding: '10px', border: '1px solid #ccc', borderRadius: '8px' }}>
      <h3>1. Camera Input (Producer)</h3>
      <p>WebSocket Status: <strong style={{ color: isConnected ? 'green' : 'red' }}>
        {isConnected ? 'Connected' : 'Disconnected'}
      </strong></p>
      
      {!isStreaming && (
        <button onClick={startCamera} style={{ padding: '10px 20px', cursor: 'pointer' }}>
          Start Camera
        </button>
      )}

      <div style={{ marginTop: '10px' }}>
        {/* We keep the video visible for debugging, but in a real app you might hide it */}
        <video ref={videoRef} autoPlay playsInline muted width="320" height="240" style={{ background: '#000' }} />
        {/* The canvas is hidden; it's purely a tool to extract image bytes */}
        <canvas ref={canvasRef} width="320" height="240" style={{ display: 'none' }} />
      </div>
    </div>
  );
};