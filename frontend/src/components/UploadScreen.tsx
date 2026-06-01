import { FormEvent, useState } from "react";

import type { ContentType } from "../types/debate";

type Props = {
  onBeginTrial: (payload: {
    content_type: ContentType;
    content?: string;
    file?: string;
    enable_fact_check: boolean;
    debate_rounds?: number;
    redact_pii?: boolean;
    strictness?: "balanced" | "strict" | "lenient";
  }) => Promise<void>;
  error?: string;
};

export function UploadScreen({ onBeginTrial, error }: Props) {
  const [text, setText] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [enableFactCheck, setEnableFactCheck] = useState(false);
  const [redactPii, setRedactPii] = useState(false);
  const [debateRounds, setDebateRounds] = useState(5);
  const [strictness, setStrictness] = useState<"balanced" | "strict" | "lenient">("balanced");
  const [busy, setBusy] = useState(false);

  async function toBase64(inputFile: File): Promise<string> {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => {
        const result = String(reader.result || "");
        resolve(result.split(",")[1] || "");
      };
      reader.onerror = reject;
      reader.readAsDataURL(inputFile);
    });
  }

  const onSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setBusy(true);
    try {
      if (file) {
        const ext = file.name.toLowerCase().endsWith(".pdf") ? "pdf" : "docx";
        const encoded = await toBase64(file);
        await onBeginTrial({
          content_type: ext,
          file: encoded,
          enable_fact_check: enableFactCheck,
          debate_rounds: debateRounds,
          redact_pii: redactPii,
          strictness
        });
      } else {
        await onBeginTrial({
          content_type: "text",
          content: text,
          enable_fact_check: enableFactCheck,
          debate_rounds: debateRounds,
          redact_pii: redactPii,
          strictness
        });
      }
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="panel upload-panel">
      <div className="upload-grid">
        <div className="upload-intro">
          <span className="court-kicker">Court Clerk Filing Desk</span>
          <h2>Start A New Trial</h2>
          <p className="subtitle">Submit your draft and watch Advocate vs Devil's Advocate debate in real-time.</p>
          <ul className="intro-points">
            <li>Paste text or upload PDF/DOCX</li>
            <li>Automatic 5-round courtroom debate</li>
            <li>Final judge report with scoring breakdown</li>
          </ul>
        </div>
        <form className="upload-form" onSubmit={onSubmit}>
          <label className="label">Paste content</label>
          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Paste your blog, white paper, or journal draft here..."
            disabled={Boolean(file)}
          />

          <label className="label">or upload PDF / DOCX</label>
          <input
            type="file"
            accept=".pdf,.docx"
            onChange={(e) => setFile(e.target.files?.[0] || null)}
          />

          <label className="checkbox">
            <input
              type="checkbox"
              checked={enableFactCheck}
              onChange={(e) => setEnableFactCheck(e.target.checked)}
            />
            Enable optional fact-check mode
          </label>

          <label className="checkbox">
            <input type="checkbox" checked={redactPii} onChange={(e) => setRedactPii(e.target.checked)} />
            Redact likely emails &amp; phone numbers before sending to the model
          </label>

          <label className="label">Debate rounds (1–10)</label>
          <input
            type="number"
            min={1}
            max={10}
            value={debateRounds}
            onChange={(e) => setDebateRounds(Math.min(10, Math.max(1, Number(e.target.value) || 1)))}
            className="input-number"
          />

          <label className="label">Critique tone</label>
          <select className="select-input" value={strictness} onChange={(e) => setStrictness(e.target.value as typeof strictness)}>
            <option value="balanced">Balanced</option>
            <option value="strict">Strict (demand evidence)</option>
            <option value="lenient">Lenient (major issues only)</option>
          </select>

          <button type="submit" className="gavel-btn" disabled={busy}>
            {busy ? "Filing..." : "Begin Trial"}
          </button>
        </form>
      </div>
      {error ? <p className="error">{error}</p> : null}
    </section>
  );
}
