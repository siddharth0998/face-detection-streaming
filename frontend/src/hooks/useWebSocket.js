import { useEffect, useRef, useState, useCallback } from 'react';

export const useWebSocket = (url, onMessageCallback = null) => {
  const ws = useRef(null);
  const [isConnected, setIsConnected] = useState(false);

  useEffect(() => {
    ws.current = new WebSocket(url);

    ws.current.onopen = () => setIsConnected(true);
    ws.current.onclose = () => setIsConnected(false);
    
    if (onMessageCallback) {
      ws.current.onmessage = onMessageCallback;
    }

    // Cleanup on unmount
    return () => {
      if (ws.current) {
        ws.current.close();
      }
    };
  }, [url, onMessageCallback]);

  // Use useCallback so this function reference doesn't change on every render
  const sendMessage = useCallback((message) => {
    if (ws.current && ws.current.readyState === WebSocket.OPEN) {
      ws.current.send(message);
    }
  }, []);

  return { isConnected, sendMessage };
};