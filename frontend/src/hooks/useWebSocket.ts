import { useEffect, useRef } from "react";

type Options = {
  url: string | null;
  onMessage: (payload: unknown) => void;
  onError?: (error: string) => void;
  enabled?: boolean;
};

export function useWebSocket({ url, onMessage, onError, enabled = true }: Options) {
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    if (!url || !enabled) return;
    const ws = new WebSocket(url);
    wsRef.current = ws;

    ws.onmessage = (event) => {
      try {
        onMessage(JSON.parse(event.data));
      } catch {
        onError?.("Failed to parse websocket message.");
      }
    };
    ws.onerror = () => onError?.("Websocket connection error.");

    return () => {
      ws.close();
      wsRef.current = null;
    };
  }, [enabled, onError, onMessage, url]);

  return { socket: wsRef.current };
}
