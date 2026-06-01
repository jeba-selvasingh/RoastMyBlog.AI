import type { VerdictReport as Verdict } from "../types/debate";

type Props = {
  report: Verdict;
  onReset: () => void;
};

function scoreColor(score: number): string {
  if (score >= 75) return "#22c55e";
  if (score >= 50) return "#f59e0b";
  return "#ef4444";
}

function criterionPercent(score: number): number {
  return Math.max(0, Math.min(100, (score / 25) * 100));
}

function formatCriterionTitle(name: string): string {
  return name.replaceAll("_", " ");
}

function CriterionRing({ score }: { score: number }) {
  const pct = criterionPercent(score);
  const color = scoreColor(pct);
  return (
    <div
      className="criterion-ring"
      style={{
        ["--ring-pct" as string]: `${pct}%`,
        ["--ring-color" as string]: color
      }}
      aria-hidden
    >
      <span className="criterion-ring__inner">
        <strong>{score}</strong>
        <span className="criterion-ring__max">/25</span>
      </span>
    </div>
  );
}

function buildVerdictMarkdown(report: Verdict): string {
  const meta = report.trial_meta;
  let md = `# Content Court — ${report.verdict}\n\n`;
  md += `**Overall score:** ${report.overall_score} / 100\n\n`;
  if (meta) {
    md += `## Trial settings\n\n`;
    md += `- Debate rounds: ${meta.debate_rounds}\n`;
    md += `- Fact-check mode: ${meta.fact_check ? "on" : "off"}\n`;
    md += `- Tone: ${meta.strictness ?? "balanced"}\n`;
    if (meta.redact_pii) md += `- PII redaction: ${meta.pii_redactions ?? 0} replacement(s)\n`;
    if (meta.content_truncated) {
      md += `- Content was truncated for processing (original ~${meta.original_char_length ?? "?"} characters)\n`;
    }
    md += `\n`;
  }
  md += `## Rubric\n\n`;
  for (const [name, item] of Object.entries(report.criteria)) {
    md += `### ${formatCriterionTitle(name)}\n\n`;
    md += `**${item.score} / 25**\n\n`;
    for (const obs of item.observations) {
      md += `- ${obs}\n`;
    }
    md += `\n`;
  }
  md += `## Key strengths\n\n`;
  for (const s of report.key_strengths) md += `- ${s}\n`;
  md += `\n## Key weaknesses\n\n`;
  for (const w of report.key_weaknesses) md += `- ${w}\n`;
  md += `\n## Recommendations\n\n`;
  for (const r of report.recommendations) md += `- ${r}\n`;
  md += `\n## Transcript\n\n`;
  for (const turn of report.transcript) {
    const who = turn.agent === "advocate" ? "Advocate" : "Devil's Advocate";
    md += `### R${turn.round} — ${who}\n\n${turn.text}\n\n`;
  }
  return md;
}

function downloadText(filename: string, content: string, mime: string) {
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

function CriterionMeter({ label, score }: { label: string; score: number }) {
  const pct = criterionPercent(score);
  const color = scoreColor(pct);
  return (
    <div
      className="criteria-meter-wrap"
      role="progressbar"
      aria-valuenow={score}
      aria-valuemin={0}
      aria-valuemax={25}
      aria-label={`${label}: ${score} out of 25`}
    >
      <div className="criteria-meter-track">
        <div className="criteria-meter-zones" aria-hidden>
          {[0, 1, 2, 3, 4].map((i) => (
            <span key={i} />
          ))}
        </div>
        <div
          className="criteria-meter-fill"
          style={{
            ["--meter-width" as string]: `${pct}%`,
            ["--meter-color" as string]: color
          }}
        />
      </div>
      <div className="criteria-meter-scale" aria-hidden>
        <span>0</span>
        <span>5</span>
        <span>10</span>
        <span>15</span>
        <span>20</span>
        <span>25</span>
      </div>
    </div>
  );
}

export function VerdictReport({ report, onReset }: Props) {
  const meta = report.trial_meta;

  return (
    <section className="panel verdict-panel">
      {meta ? (
        <div className="trial-meta-banner">
          <strong>Trial</strong>: {meta.debate_rounds} round(s)
          {meta.fact_check ? " · Fact-check on" : ""}
          {meta.strictness ? ` · ${meta.strictness}` : ""}
          {meta.redact_pii ? ` · PII redacted (${meta.pii_redactions ?? 0})` : ""}
          {meta.content_truncated ? ` · Truncated from ~${meta.original_char_length?.toLocaleString() ?? "?"} chars` : ""}
        </div>
      ) : null}

      <div className="verdict-export-row">
        <button type="button" className="secondary-btn" onClick={() => downloadText("verdict.md", buildVerdictMarkdown(report), "text/markdown;charset=utf-8")}>
          Download Markdown
        </button>
        <button
          type="button"
          className="secondary-btn"
          onClick={() => downloadText("verdict.txt", buildVerdictMarkdown(report), "text/plain;charset=utf-8")}
        >
          Download plain text
        </button>
      </div>

      <div className="verdict-layout">
        <div className="verdict-top">
          <div
            className="score-gauge"
            style={{ ["--score" as string]: `${Math.max(0, Math.min(100, report.overall_score))}%`, ["--score-color" as string]: scoreColor(report.overall_score) }}
          >
            <strong>{report.overall_score}</strong>
            <span>/100</span>
          </div>
          <div>
            <h2>Final Verdict</h2>
            <p className="verdict-badge">{report.verdict}</p>
          </div>
        </div>

        <div className="criteria-column">
          <h3 className="criteria-section-title">Scores by rubric area</h3>
          <p className="criteria-section-lead">Each dimension is scored out of 25. The ring and bar use the same scale.</p>
          <div className="criteria-grid">
            {Object.entries(report.criteria).map(([name, item]) => {
              const title = formatCriterionTitle(name);
              return (
                <div className="criteria-card" key={name}>
                  <div className="criteria-card-header">
                    <h4>{title}</h4>
                    <CriterionRing score={item.score} />
                  </div>
                  <CriterionMeter label={title} score={item.score} />
                  <ul className="criteria-observations">
                    {item.observations.map((obs, idx) => (
                      <li key={idx}>{obs}</li>
                    ))}
                  </ul>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      <div className="split">
        <div>
          <h3>Key Strengths</h3>
          <ul>{report.key_strengths.map((item, i) => <li key={i}>{item}</li>)}</ul>
        </div>
        <div>
          <h3>Key Weaknesses</h3>
          <ul>{report.key_weaknesses.map((item, i) => <li key={i}>{item}</li>)}</ul>
        </div>
      </div>

      <div>
        <h3>Recommendations</h3>
        <ul>{report.recommendations.map((item, i) => <li key={i}>{item}</li>)}</ul>
      </div>

      <details>
        <summary>Full Transcript</summary>
        <div className="debate-log">
          {report.transcript.map((turn, idx) => (
            <div key={`${turn.agent}-${turn.round}-${idx}`} className="log-row">
              <span className="chip">
                R{turn.round} · {turn.agent === "advocate" ? "Advocate" : "Devil's Advocate"}
              </span>
              <p>{turn.text}</p>
            </div>
          ))}
        </div>
      </details>

      <button className="gavel-btn" onClick={onReset}>
        Start New Trial
      </button>
    </section>
  );
}
