import { useCallback, useEffect, useMemo, useRef, useState } from "react";

import type { DebateTurn, TrialMeta, VerdictReport, WsEvent } from "../types/debate";

type Screen = "upload" | "trial" | "verdict";

const DEFAULT_DEMO_MESSAGE =
  "Live AI debate is offline. You are viewing a demo transcript and sample verdict until CrewAI and Ollama are configured.";

export function useDebateState() {
  const [screen, setScreen] = useState<Screen>("upload");
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [wsUrl, setWsUrl] = useState<string | null>(null);
  const [status, setStatus] = useState<string>("");
  const [error, setError] = useState<string>("");
  const [turns, setTurns] = useState<DebateTurn[]>([]);
  const [streamingTurn, setStreamingTurn] = useState<Omit<DebateTurn, "type"> | null>(null);
  const [verdict, setVerdict] = useState<VerdictReport | null>(null);
  const [trialMeta, setTrialMeta] = useState<TrialMeta | null>(null);
  const [demoNotice, setDemoNotice] = useState<{ message: string } | null>(null);
  const verdictTimerRef = useRef<number | null>(null);
  const turnsCountRef = useRef<number>(0);

  useEffect(() => {
    return () => {
      if (verdictTimerRef.current !== null) {
        window.clearTimeout(verdictTimerRef.current);
      }
    };
  }, []);

  useEffect(() => {
    turnsCountRef.current = turns.length;
  }, [turns.length]);

  const activeSpeaker = useMemo(() => {
    if (streamingTurn) {
      return streamingTurn.agent;
    }
    const last = turns[turns.length - 1];
    return last?.agent ?? null;
  }, [streamingTurn, turns]);

  const currentRound = useMemo(() => {
    if (streamingTurn) {
      return streamingTurn.round;
    }
    const last = turns[turns.length - 1];
    return last?.round ?? 0;
  }, [streamingTurn, turns]);

  const onEvent = useCallback((raw: unknown) => {
    const event = raw as WsEvent;
    if (event.type === "trial_meta") {
      setTrialMeta({
        debate_rounds: event.debate_rounds,
        content_truncated: event.content_truncated,
        original_char_length: event.original_char_length,
        redact_pii: event.redact_pii,
        pii_redactions: event.pii_redactions,
        strictness: event.strictness,
        fact_check: event.fact_check
      });
      return;
    }
    if (event.type === "debate_turn_start") {
      setStreamingTurn({
        agent: event.agent,
        round: event.round,
        round_label: event.round_label,
        text: ""
      });
      return;
    }
    if (event.type === "debate_turn_chunk") {
      setStreamingTurn((prev) => {
        if (!prev || prev.agent !== event.agent || prev.round !== event.round) {
          return {
            agent: event.agent,
            round: event.round,
            round_label: event.round_label,
            text: event.chunk
          };
        }
        return { ...prev, text: `${prev.text}${event.chunk}` };
      });
      return;
    }
    if (event.type === "debate_turn") {
      turnsCountRef.current += 1;
      setStreamingTurn((prev) => {
        if (!prev) return null;
        if (prev.agent !== event.agent || prev.round !== event.round) return prev;
        return null;
      });
      setTurns((prev) => [...prev, event]);
      return;
    }
    if (event.type === "demo_mode") {
      if (event.enabled && event.message) {
        setDemoNotice({ message: event.message });
      }
      return;
    }
    if (event.type === "status") {
      setStatus(event.message);
      return;
    }
    if (event.type === "verdict") {
      setVerdict(event.report);
      if (event.report.demo_mode) {
        setDemoNotice({
          message: event.report.demo_message?.trim() || DEFAULT_DEMO_MESSAGE
        });
      }
      setStatus("The Grand Arbiter is delivering the ruling...");
      if (verdictTimerRef.current !== null) {
        window.clearTimeout(verdictTimerRef.current);
      }
      const transitionDelayMs = Math.min(9000, Math.max(5000, turnsCountRef.current * 420));
      verdictTimerRef.current = window.setTimeout(() => {
        setScreen("verdict");
        setStatus("");
      }, transitionDelayMs);
      return;
    }
    if (event.type === "error") {
      setError(event.message);
    }
  }, []);

  const startTrial = useCallback((nextSessionId: string, nextWsUrl: string) => {
    if (verdictTimerRef.current !== null) {
      window.clearTimeout(verdictTimerRef.current);
    }
    setSessionId(nextSessionId);
    setWsUrl(nextWsUrl);
    setError("");
    setStatus("");
    turnsCountRef.current = 0;
    setTurns([]);
    setStreamingTurn(null);
    setVerdict(null);
    setTrialMeta(null);
    setDemoNotice(null);
    setScreen("trial");
  }, []);

  const reset = useCallback(() => {
    if (verdictTimerRef.current !== null) {
      window.clearTimeout(verdictTimerRef.current);
    }
    setScreen("upload");
    setSessionId(null);
    setWsUrl(null);
    setStatus("");
    setError("");
    turnsCountRef.current = 0;
    setTurns([]);
    setStreamingTurn(null);
    setVerdict(null);
    setTrialMeta(null);
    setDemoNotice(null);
  }, []);

  return {
    screen,
    sessionId,
    wsUrl,
    status,
    error,
    turns,
    streamingTurn,
    verdict,
    trialMeta,
    demoNotice,
    activeSpeaker,
    currentRound,
    onEvent,
    startTrial,
    reset,
    setError
  };
}
