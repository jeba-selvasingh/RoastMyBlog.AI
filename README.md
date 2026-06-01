# The Content Court — Project Specification v1

## Product Vision

A courtroom-themed agentic content review platform where three AI agents publicly debate the merits and flaws of a user's written content (blogs, white papers, journals) in a live, theatrical 5-round trial — then deliver a structured judicial verdict with scores, breakdowns, and a publish-readiness ruling.

**Tagline idea:** *"Your content is on trial. Will it survive?"*

---

## The Cast (Agent Design)

### 1. The Advocate (Defense Attorney)
- **Role:** Defends the author's work. Identifies strengths, validates arguments, highlights what's working well.
- **Personality:** Supportive but intellectually rigorous. Not a yes-man — they argue genuinely for the content's merits with evidence from the text.
- **Key behaviors:**
  - Identifies the author's strongest arguments and explains why they hold up
  - Points out well-structured reasoning, good use of evidence, clear writing
  - Pre-empts potential criticisms by acknowledging and reframing weaker points
  - Challenges the Devil's Advocate's rebuttals with counter-arguments

### 2. The Devil's Advocate (Prosecutor)
- **Role:** Attacks the content. Finds logical fallacies, weak arguments, bias, unsupported claims, and poor writing.
- **Personality:** Sharp, incisive, and relentless — but fair. Not mean-spirited; they operate on evidence and logic.
- **Key behaviors:**
  - Identifies logical fallacies (strawman, false dichotomy, appeal to authority, etc.)
  - Flags unsupported or poorly supported claims
  - Detects bias, one-sidedness, or missing counterarguments
  - Challenges writing clarity, structure, and flow issues
  - Uses web search (optional) to fact-check specific claims against external sources

### 3. The Grand Arbiter (Judge)
- **Role:** Presides over the debate. Observes all 5 rounds, then delivers the final structured verdict.
- **Personality:** Wise, measured, and authoritative. Synthesizes both perspectives into an actionable, balanced ruling.
- **Key behaviors:**
  - Does NOT participate in the debate rounds
  - Receives the full debate transcript after 5 rounds
  - Weighs arguments from both sides based on evidence quality
  - Produces the final structured report with scores and recommendations

---

## Evaluation Criteria (The Rubric)

Each criterion is scored individually (out of 25) contributing to a total score out of 100.

| Criterion | What the agents assess |
|---|---|
| **Logical Coherence & Argument Strength** (0-25) | Are claims supported by reasoning? Are there logical fallacies? Does the argument flow build coherently? Do conclusions follow from premises? |
| **Factual Accuracy & Citation Quality** (0-25) | Internal consistency: does the author contradict themselves? Are claims supported by cited evidence? Optional: web search verification of specific factual claims. |
| **Writing Quality & Clarity** (0-25) | Structure, readability, grammar, flow. Is the content accessible to its target audience? Are ideas explained clearly? Is there unnecessary jargon or filler? |
| **Bias & One-sidedness Detection** (0-25) | Does the author present only one perspective? Are counterarguments acknowledged? Is there ideological, commercial, or confirmation bias? Is evidence cherry-picked? |

---

## The Debate Flow (5 Rounds)

```
┌─────────────────────────────────────────────────────────┐
│                    CONTENT SUBMITTED                     │
│              (text paste or PDF/DOCX upload)             │
└─────────────────────┬───────────────────────────────────┘
                      ▼
┌─────────────────────────────────────────────────────────┐
│              DOCUMENT PARSING & PREPARATION              │
│         Extract text → chunk if needed → prepare        │
│           analysis context for both agents               │
└─────────────────────┬───────────────────────────────────┘
                      ▼
┌─────────────────────────────────────────────────────────┐
│                  ROUND 1: OPENING STATEMENTS             │
│  Advocate: Initial defense of the content's strengths    │
│  Devil's Advocate: Initial prosecution — key weaknesses  │
└─────────────────────┬───────────────────────────────────┘
                      ▼
┌─────────────────────────────────────────────────────────┐
│                  ROUNDS 2-4: THE DEBATE                  │
│  Each round: Advocate responds → Devil's Advocate rebuts │
│  Agents reference each other's previous arguments        │
│  Arguments sharpen and deepen with each round            │
└─────────────────────┬───────────────────────────────────┘
                      ▼
┌─────────────────────────────────────────────────────────┐
│                  ROUND 5: CLOSING ARGUMENTS              │
│  Advocate: Final defense summary                         │
│  Devil's Advocate: Final prosecution summary             │
└─────────────────────┬───────────────────────────────────┘
                      ▼
┌─────────────────────────────────────────────────────────┐
│              THE GRAND ARBITER'S VERDICT                 │
│  Receives full debate transcript → produces report       │
└─────────────────────────────────────────────────────────┘
```

**Total agent calls per review:** 10 debate turns (5 Advocate + 5 Devil's Advocate) + 1 Arbiter verdict = 11 LLM calls

**Estimated time per review:** With qwen2.5:32b on 24GB+ VRAM, ~15-30 seconds per agent turn = ~3-6 minutes total for the debate + ~30-60 seconds for the Arbiter's verdict.

---

## Architecture

### Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React (TypeScript) |
| Backend | FastAPI (Python) |
| Agent Framework | CrewAI |
| LLM | Ollama — qwen2.5:32b |
| Real-time Communication | WebSocket (FastAPI → React) |
| Document Parsing | PyMuPDF (PDF), python-docx (DOCX) |
| Fact-checking Tool | Web search integration (optional, agent-invoked) |

### System Architecture

```
┌──────────────────────────────────────────┐
│             React Frontend                │
│                                           │
│  ┌─────────────────────────────────────┐  │
│  │         Upload Interface            │  │
│  │   (Text paste / PDF / DOCX)         │  │
│  └──────────────┬──────────────────────┘  │
│                 │                          │
│  ┌──────────────▼──────────────────────┐  │
│  │      Courtroom Stage UI             │  │
│  │  ┌──────────┐   ┌────────────────┐  │  │
│  │  │ Advocate  │   │ Devil's        │  │  │
│  │  │ Avatar &  │   │ Advocate       │  │  │
│  │  │ Speech    │   │ Avatar &       │  │  │
│  │  │ Bubble    │   │ Speech Bubble  │  │  │
│  │  └──────────┘   └────────────────┘  │  │
│  │        ┌──────────────┐             │  │
│  │        │ Grand Arbiter│             │  │
│  │        │ (Judge Bench)│             │  │
│  │        └──────────────┘             │  │
│  └──────────────┬──────────────────────┘  │
│                 │                          │
│  ┌──────────────▼──────────────────────┐  │
│  │       Verdict Report Panel          │  │
│  │  Score / Breakdown / Verdict        │  │
│  └─────────────────────────────────────┘  │
│                                           │
│            WebSocket Connection           │
└──────────────┬───────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────┐
│           FastAPI Backend                 │
│                                           │
│  ┌─────────────────────────────────────┐  │
│  │      /api/review (POST)             │  │
│  │      /ws/debate (WebSocket)         │  │
│  └──────────────┬──────────────────────┘  │
│                 │                          │
│  ┌──────────────▼──────────────────────┐  │
│  │      Document Parser Service        │  │
│  │   PyMuPDF / python-docx / raw text  │  │
│  └──────────────┬──────────────────────┘  │
│                 │                          │
│  ┌──────────────▼──────────────────────┐  │
│  │      CrewAI Orchestration           │  │
│  │                                     │  │
│  │  Debate Loop Manager (custom):      │  │
│  │  - Manages 5 rounds                 │  │
│  │  - Passes context between agents    │  │
│  │  - Pushes each turn via WebSocket   │  │
│  │  - Collects full transcript         │  │
│  │  - Triggers Arbiter at round 5      │  │
│  └──────────────┬──────────────────────┘  │
│                 │                          │
│  ┌──────────────▼──────────────────────┐  │
│  │         Ollama (qwen2.5:32b)        │  │
│  │         + Web Search Tool           │  │
│  └─────────────────────────────────────┘  │
└──────────────────────────────────────────┘
```

### The CrewAI Debate Loop — Custom Orchestration Pattern

Since CrewAI's native `Process.sequential` doesn't support an iterative debate loop, we implement a **custom orchestration wrapper**:

```
debate_manager.py (pseudo-logic):

transcript = []
content = parse_document(uploaded_file)

for round in range(1, 6):
    # Advocate turn
    advocate_prompt = build_advocate_prompt(content, transcript, round)
    advocate_response = advocate_agent.execute(advocate_prompt)
    transcript.append({"round": round, "agent": "advocate", "text": advocate_response})
    ws.send({"type": "debate_turn", "agent": "advocate", "round": round, "text": advocate_response})

    # Devil's Advocate turn
    devil_prompt = build_devil_prompt(content, transcript, round)
    devil_response = devil_agent.execute(devil_prompt)
    transcript.append({"round": round, "agent": "devil", "text": devil_response})
    ws.send({"type": "debate_turn", "agent": "devil", "round": round, "text": devil_response})

# Arbiter verdict
arbiter_prompt = build_arbiter_prompt(content, transcript)
verdict = arbiter_agent.execute(arbiter_prompt)
ws.send({"type": "verdict", "report": verdict})
```

**Key design decision:** We use CrewAI agents for their role/goal/backstory persona management and tool access, but manage the debate loop ourselves rather than using CrewAI's built-in process orchestration. This gives us full control over round management, transcript building, and WebSocket push timing.

---

## Frontend UX — The Courtroom

### Screen 1: Upload (The Filing)
- Clean, centered interface
- Title: "The Content Court — Your Content is on Trial"
- Two input options:
  - Text area for paste input
  - Drag-and-drop zone for PDF/DOCX
- "Begin Trial" button (gavel icon)
- Content type indicator (Blog / White Paper / Journal) — optional metadata

### Screen 2: The Trial (The Debate)
- **Courtroom layout:**
  - Top center: Grand Arbiter (judge avatar) sitting behind a bench — inactive during debate, observing
  - Left: The Advocate (defense avatar) — e.g., warm colors, shield icon
  - Right: The Devil's Advocate (prosecutor avatar) — e.g., cool/red colors, flame/sword icon
- **Debate flow:**
  - Round indicator: "Round 1 of 5 — Opening Statements"
  - Active speaker's avatar glows/animates
  - Speech card appears below their avatar with typing animation (simulated, since turn-level streaming)
  - Previous rounds collapse into a scrollable debate log below
  - Progress bar showing rounds completed
- **Transition to verdict:**
  - After Round 5, both avatars dim
  - Grand Arbiter avatar activates with a dramatic gavel animation
  - "The Grand Arbiter is deliberating..." loading state

### Screen 3: The Verdict (The Report)
- **Header:** Overall score (out of 100) displayed prominently with a visual gauge/meter
- **Verdict badge:** One of three rulings:
  - "Publish as-is" (green gavel) — Score 75-100
  - "Revise and Resubmit" (yellow gavel) — Score 50-74
  - "Major Rework Required" (red gavel) — Score 0-49
- **Per-criteria breakdown:** Four cards, one per criterion, each showing:
  - Criterion name
  - Score out of 25
  - Key observations (2-3 bullet points from the Arbiter)
- **Key Strengths:** Top 3-5 strengths identified by the Advocate that the Arbiter agreed with
- **Key Weaknesses:** Top 3-5 weaknesses identified by the Devil's Advocate that the Arbiter agreed with
- **Recommendations:** Specific, actionable improvement suggestions
- **Full Debate Transcript:** Expandable/collapsible section showing all 10 debate turns
- **Export:** Download report as PDF

---

## API Contracts

### POST /api/review
Initiates a new content review trial.

**Request:**
```json
{
  "content_type": "text" | "pdf" | "docx",
  "content": "<raw text for text type>",
  "file": "<base64 encoded file for pdf/docx>",
  "enable_fact_check": true | false
}
```

**Response:**
```json
{
  "session_id": "uuid",
  "ws_url": "/ws/debate/{session_id}"
}
```

### WebSocket /ws/debate/{session_id}
Streams debate turns and final verdict in real-time.

**Server → Client Messages:**

```json
// Debate turn
{
  "type": "debate_turn",
  "agent": "advocate" | "devil_advocate",
  "round": 1-5,
  "round_label": "Opening Statements" | "Cross-Examination" | ... | "Closing Arguments",
  "text": "The Advocate's argument text..."
}

// Arbiter deliberating
{
  "type": "status",
  "message": "The Grand Arbiter is deliberating..."
}

// Final verdict
{
  "type": "verdict",
  "report": {
    "overall_score": 72,
    "verdict": "Revise and Resubmit",
    "criteria": {
      "logical_coherence": { "score": 20, "observations": ["...", "..."] },
      "factual_accuracy": { "score": 15, "observations": ["...", "..."] },
      "writing_quality": { "score": 22, "observations": ["...", "..."] },
      "bias_detection": { "score": 15, "observations": ["...", "..."] }
    },
    "key_strengths": ["...", "..."],
    "key_weaknesses": ["...", "..."],
    "recommendations": ["...", "..."],
    "transcript": [...]
  }
}

// Error
{
  "type": "error",
  "message": "Failed to process document"
}
```

---

## Project Structure

```
the-content-court/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── UploadScreen/
│   │   │   │   ├── UploadScreen.tsx
│   │   │   │   ├── TextInput.tsx
│   │   │   │   └── FileDropZone.tsx
│   │   │   ├── Courtroom/
│   │   │   │   ├── CourtroomStage.tsx
│   │   │   │   ├── AgentAvatar.tsx
│   │   │   │   ├── SpeechCard.tsx
│   │   │   │   ├── RoundIndicator.tsx
│   │   │   │   └── DebateLog.tsx
│   │   │   ├── Verdict/
│   │   │   │   ├── VerdictReport.tsx
│   │   │   │   ├── ScoreGauge.tsx
│   │   │   │   ├── CriteriaCard.tsx
│   │   │   │   └── TranscriptViewer.tsx
│   │   │   └── common/
│   │   │       ├── GavelButton.tsx
│   │   │       └── ProgressBar.tsx
│   │   ├── hooks/
│   │   │   ├── useWebSocket.ts
│   │   │   └── useDebateState.ts
│   │   ├── types/
│   │   │   └── debate.ts
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── vite.config.ts
│
├── backend/
│   ├── app/
│   │   ├── main.py                    # FastAPI app, routes, WebSocket
│   │   ├── config.py                  # Ollama config, model settings
│   │   ├── parsers/
│   │   │   ├── __init__.py
│   │   │   ├── pdf_parser.py          # PyMuPDF extraction
│   │   │   ├── docx_parser.py         # python-docx extraction
│   │   │   └── text_parser.py         # Raw text handling
│   │   ├── agents/
│   │   │   ├── __init__.py
│   │   │   ├── advocate.py            # CrewAI Advocate agent definition
│   │   │   ├── devil_advocate.py      # CrewAI Devil's Advocate agent definition
│   │   │   ├── arbiter.py             # CrewAI Grand Arbiter agent definition
│   │   │   └── prompts.py             # All agent system prompts & round templates
│   │   ├── orchestration/
│   │   │   ├── __init__.py
│   │   │   ├── debate_manager.py      # Custom 5-round debate loop
│   │   │   └── transcript.py          # Transcript building & management
│   │   ├── tools/
│   │   │   ├── __init__.py
│   │   │   └── web_search.py          # Optional fact-checking web search tool
│   │   └── schemas/
│   │       ├── __init__.py
│   │       └── models.py              # Pydantic models for API & WebSocket
│   ├── requirements.txt
│   └── Dockerfile
│
├── docker-compose.yml                  # Frontend + Backend + Ollama
├── README.md
└── .env.example
```

---

## Key Technical Decisions & Risks

### Decision 1: CrewAI with Custom Debate Loop
**Choice:** Use CrewAI agents for persona management but bypass CrewAI's process orchestration for the debate loop.
**Risk:** We're using CrewAI for ~30% of its capabilities (agent definitions, tool binding, LLM abstraction). If CrewAI's overhead or abstractions cause issues, we could strip it down to raw Ollama calls with prompt templates.
**Mitigation:** Keep the debate_manager.py loosely coupled — if CrewAI is swapped out, only the agent definitions change.

### Decision 2: Turn-Level Streaming (Not Token-Level)
**Choice:** Each agent completes a full response, then the entire response is pushed to the frontend via WebSocket.
**Risk:** Users wait 15-30 seconds per turn with no visible progress.
**Mitigation:** Typing animation on the frontend simulates streaming. Agent avatar glows during "thinking." A subtle progress indicator shows the round timer.

### Decision 3: qwen2.5:32b on Local Ollama
**Choice:** Single 32B model for all three agents, differentiated by prompts.
**Risk:** 32B model quality for nuanced literary/logical analysis may be inconsistent. Debate responses might be generic or repetitive across rounds.
**Mitigation:** Heavy prompt engineering per round (Round 1 = broad analysis, Round 3 = deep dive on specific claims, Round 5 = synthesis). If quality is poor, test smaller specialized models per agent.

### Decision 4: Stateless Architecture
**Choice:** No user accounts, no database, no review history.
**Risk:** Users can't revisit past reviews. No analytics on usage.
**Mitigation:** Report export as PDF provides a portable takeaway. Add a lightweight SQLite + session-based history in v1.1 if users request it.

---

## Roadmap

### v1 (Current Scope)
- Text paste + PDF/DOCX upload
- 3 CrewAI agents with 5-round debate
- Courtroom UI with turn-level streaming via WebSocket
- Structured verdict report (score/100, criteria breakdown, verdict)
- Report export as PDF
- Ollama + qwen2.5:32b
- Optional web search fact-checking tool

### v2 (Future)
- URL scraping input (Medium, Substack, WordPress, LinkedIn)
- User accounts + review history (SQLite/PostgreSQL)
- Configurable debate rounds (3/5/7)
- Multiple model support (user selects model tier)
- Comparative reviews (upload two versions, see improvement)
- API access for CI/CD integration (lint your blog before publishing)
- Token-level streaming if CrewAI or alternative supports it
