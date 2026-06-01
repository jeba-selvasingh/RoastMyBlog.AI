export type ContentType = "text" | "pdf" | "docx";

export type DebateTurn = {
  type: "debate_turn";
  agent: "advocate" | "devil_advocate";
  round: number;
  round_label: string;
  text: string;
};

export type DebateTurnStart = {
  type: "debate_turn_start";
  agent: "advocate" | "devil_advocate";
  round: number;
  round_label: string;
};

export type DebateTurnChunk = {
  type: "debate_turn_chunk";
  agent: "advocate" | "devil_advocate";
  round: number;
  round_label: string;
  chunk: string;
};

export type StatusMessage = {
  type: "status";
  message: string;
};

export type Criterion = {
  score: number;
  observations: string[];
};

export type VerdictReport = {
  overall_score: number;
  verdict: string;
  criteria: Record<string, Criterion>;
  key_strengths: string[];
  key_weaknesses: string[];
  recommendations: string[];
  /** Present when backend used LLM fallback (CrewAI/Ollama unavailable). */
  demo_mode?: boolean;
  demo_message?: string;
  transcript: Array<{
    round: number;
    agent: "advocate" | "devil_advocate";
    round_label: string;
    text: string;
  }>;
  trial_meta?: TrialMeta;
};

export type VerdictMessage = {
  type: "verdict";
  report: VerdictReport;
};

export type ErrorMessage = {
  type: "error";
  message: string;
};

export type DemoModeMessage = {
  type: "demo_mode";
  enabled: boolean;
  message: string;
};

export type TrialMeta = {
  debate_rounds: number;
  content_truncated?: boolean;
  original_char_length?: number;
  redact_pii?: boolean;
  pii_redactions?: number;
  strictness?: string;
  fact_check?: boolean;
};

export type TrialMetaMessage = { type: "trial_meta" } & TrialMeta;

export type WsEvent =
  | DebateTurn
  | DebateTurnStart
  | DebateTurnChunk
  | StatusMessage
  | VerdictMessage
  | ErrorMessage
  | DemoModeMessage
  | TrialMetaMessage;
