import { useEffect, useRef, useState } from 'react';
import { wsUrl } from '../api';

/**
 * Opens a WebSocket to `path`, calls onMessage for each JSON message,
 * and reconnects automatically. Returns the connection state.
 */
export default function useLiveSocket(path, onMessage) {
  const [connected, setConnected] = useState(false);
  const handler = useRef(onMessage);
  handler.current = onMessage;

  useEffect(() => {
    if (!path) return undefined;
    let ws;
    let ping;
    let retry;
    let closed = false;

    const open = () => {
      ws = new WebSocket(wsUrl(path));
      ws.onopen = () => {
        setConnected(true);
        ping = setInterval(() => ws.readyState === 1 && ws.send('ping'), 25000);
      };
      ws.onmessage = (e) => {
        try {
          handler.current(JSON.parse(e.data));
        } catch {
          /* ignore */
        }
      };
      ws.onclose = (e) => {
        setConnected(false);
        clearInterval(ping);
        if (!closed && e.code < 4000) retry = setTimeout(open, 2000);
      };
    };
    open();

    return () => {
      closed = true;
      clearInterval(ping);
      clearTimeout(retry);
      ws?.close();
    };
  }, [path]);

  return connected;
}
