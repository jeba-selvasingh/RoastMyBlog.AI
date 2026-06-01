import { useCallback, useEffect, useMemo, useState } from "react";

import { CourtroomStage } from "./components/CourtroomStage";
import { DemoModeBanner } from "./components/DemoModeBanner";
import { UploadScreen } from "./components/UploadScreen";
import { VerdictReport } from "./components/VerdictReport";
import { useDebateState } from "./hooks/useDebateState";
import { useWebSocket } from "./hooks/useWebSocket";

const API_BASE = "http://localhost:8000";

type HealthPayload = {
  status: string;
  ollama: { ok?: boolean; status_code?: number; error?: string };
  crewai_available: boolean;
  defaults?: { debate_rounds?: number; use_ollama_stream?: boolean };
};

export default function App() {
  const state = useDebateState();
  const [health, setHealth] = useState<HealthPayload | null>(null);

  useEffect(() => {
    let cancelled = false;
    fetch(`${API_BASE}/health`)
      .then((r) => r.json())
      .then((data: HealthPayload) => {
        if (!cancelled) setHealth(data);
      })
      .catch(() => {
        if (!cancelled) setHealth(null);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const wsAbsoluteUrl = useMemo(() => {
    if (!state.wsUrl) return null;
    if (state.wsUrl.startsWith("ws://") || state.wsUrl.startsWith("wss://")) {
      return state.wsUrl;
    }
    return `${API_BASE.replace("http://", "ws://").replace("https://", "wss://")}${state.wsUrl}`;
  }, [state.wsUrl]);

  useWebSocket({
    url: state.screen === "trial" ? wsAbsoluteUrl : null,
    enabled: state.screen === "trial",
    onMessage: state.onEvent,
    onError: state.setError
  });

  const beginTrial = useCallback(
    async (payload: {
      content_type: "text" | "pdf" | "docx";
      content?: string;
      file?: string;
      enable_fact_check: boolean;
      debate_rounds?: number;
      redact_pii?: boolean;
      strictness?: "balanced" | "strict" | "lenient";
    }) => {
      const response = await fetch(`${API_BASE}/api/review`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      if (!response.ok) {
        const body = await response.json().catch(() => ({ detail: "Unable to start trial." }));
        throw new Error(body.detail || "Unable to start trial.");
      }
      const data = (await response.json()) as { session_id: string; ws_url: string };
      state.startTrial(data.session_id, data.ws_url);
    },
    [state]
  );

  const safeBeginTrial = async (payload: {
    content_type: "text" | "pdf" | "docx";
    content?: string;
    file?: string;
    enable_fact_check: boolean;
    debate_rounds?: number;
    redact_pii?: boolean;
    strictness?: "balanced" | "strict" | "lenient";
  }) => {
    try {
      await beginTrial(payload);
    } catch (error) {
      state.setError(error instanceof Error ? error.message : "Unable to start trial.");
    }
  };

  return (
    <main className="app-bg">
      <header className="app-header">
        <div>
          <p className="app-eyebrow">AI Editorial Review Studio</p>
          <h1>The Content Court</h1>
          {health ? (
            <p className="health-strip">
              API {health.status}
              {health.ollama?.ok === false ? " · Ollama unreachable (debate may use demo/fallback)" : ""}
              {health.ollama?.ok ? " · Ollama reachable" : ""}
              {health.crewai_available ? " · CrewAI loaded" : " · CrewAI unavailable"}
            </p>
          ) : (
            <p className="health-strip health-strip--muted">Checking API health…</p>
          )}
        </div>
      </header>
      {state.demoNotice && (state.screen === "trial" || state.screen === "verdict") ? (
        <DemoModeBanner message={state.demoNotice.message} />
      ) : null}
      <section className="content-shell">
        {state.screen === "upload" ? <UploadScreen onBeginTrial={safeBeginTrial} error={state.error} /> : null}
        {state.screen === "trial" ? (
          <CourtroomStage
            turns={state.turns}
            streamingTurn={state.streamingTurn}
            activeSpeaker={state.activeSpeaker}
            round={state.currentRound}
            totalRounds={state.trialMeta?.debate_rounds ?? 5}
            status={state.status}
          />
        ) : null}
        {state.screen === "verdict" && state.verdict ? <VerdictReport report={state.verdict} onReset={state.reset} /> : null}
      </section>
    </main>
  );
}
