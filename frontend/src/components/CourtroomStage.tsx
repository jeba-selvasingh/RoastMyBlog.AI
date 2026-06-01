import type { DebateTurn } from "../types/debate";
import { CourtroomScene3D } from "./CourtroomScene3D";

type Props = {
  turns: DebateTurn[];
  streamingTurn: Omit<DebateTurn, "type"> | null;
  activeSpeaker: "advocate" | "devil_advocate" | null;
  round: number;
  totalRounds: number;
  status: string;
};

function AgentCard({
  name,
  role,
  speaking,
  isStreaming,
  latestText
}: {
  name: string;
  role: string;
  speaking: boolean;
  isStreaming: boolean;
  latestText: string;
}) {
  const placeholder = isStreaming ? "\u00a0" : "Awaiting argument...";
  return (
    <div className={`agent-card ${speaking ? "active" : ""}`}>
      <div className="avatar-orb" />
      <h3>{name}</h3>
      <p className="agent-role">{role}</p>
      <div className={`speech-card${isStreaming ? " is-streaming" : ""}`}>
        <p>{latestText || placeholder}</p>
      </div>
    </div>
  );
}

export function CourtroomStage({ turns, streamingTurn, activeSpeaker, round, totalRounds, status }: Props) {
  const advocateTurn = [...turns].reverse().find((turn) => turn.agent === "advocate");
  const devilTurn = [...turns].reverse().find((turn) => turn.agent === "devil_advocate");
  const roundLabel = streamingTurn?.round_label ?? turns[turns.length - 1]?.round_label ?? "Opening Statements";
  const advocateText = streamingTurn?.agent === "advocate" ? streamingTurn.text : (advocateTurn?.text ?? "");
  const devilText = streamingTurn?.agent === "devil_advocate" ? streamingTurn.text : (devilTurn?.text ?? "");

  return (
    <section className="panel courtroom">
      <div className="trial-layout">
        <div>
          <div className="judge-bench">
            <div className="judge-icon">⚖</div>
            <h2>The Grand Arbiter</h2>
            <p>{status || "Observing debate..."}</p>
          </div>
          <CourtroomScene3D activeSpeaker={activeSpeaker} />
        </div>

        <aside className="trial-sidebar">
          <div className="round-banner">
            Round {Math.max(round, 1)} of {Math.max(totalRounds, 1)} — {roundLabel}
          </div>
          <div className="stage-3d">
            <AgentCard
              name="The Advocate"
              role="Defense Attorney"
              speaking={activeSpeaker === "advocate"}
              isStreaming={streamingTurn?.agent === "advocate"}
              latestText={advocateText}
            />
            <AgentCard
              name="The Devil's Advocate"
              role="Prosecutor"
              speaking={activeSpeaker === "devil_advocate"}
              isStreaming={streamingTurn?.agent === "devil_advocate"}
              latestText={devilText}
            />
          </div>
        </aside>
      </div>

      <div className="debate-log">
        <h3>Debate Log</h3>
        {turns.map((turn, idx) => (
          <div key={`${turn.agent}-${turn.round}-${idx}`} className="log-row">
            <span className="chip">
              R{turn.round} · {turn.agent === "advocate" ? "Advocate" : "Devil's Advocate"}
            </span>
            <p>{turn.text}</p>
          </div>
        ))}
        {streamingTurn ? (
          <div key={`streaming-${streamingTurn.agent}-${streamingTurn.round}`} className="log-row stream-active">
            <span className="chip">
              R{streamingTurn.round} · {streamingTurn.agent === "advocate" ? "Advocate" : "Devil's Advocate"}
            </span>
            <p>{streamingTurn.text || "\u00a0"}</p>
          </div>
        ) : null}
      </div>
    </section>
  );
}
