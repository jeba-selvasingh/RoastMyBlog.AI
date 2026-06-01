from fastapi.testclient import TestClient

from app.main import app, debate_manager


def test_start_review_text_success() -> None:
    client = TestClient(app)
    response = client.post(
        "/api/review",
        json={
            "content_type": "text",
            "content": "AI-assisted writing can improve clarity when used thoughtfully.",
            "enable_fact_check": False,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert "session_id" in body
    assert body["ws_url"].startswith("/ws/debate/")


def test_websocket_streams_debate_and_verdict(monkeypatch) -> None:
    async def fake_run_debate(*, content, send_event, **kwargs):
        await send_event({"type": "trial_meta", "debate_rounds": 1, "fact_check": False})
        await send_event({"type": "debate_turn", "agent": "advocate", "round": 1, "round_label": "Opening Statements", "text": "Defense"})
        await send_event({"type": "debate_turn", "agent": "devil_advocate", "round": 1, "round_label": "Opening Statements", "text": "Prosecution"})
        report = {
            "overall_score": 70,
            "verdict": "Revise and Resubmit",
            "criteria": {
                "logical_coherence": {"score": 18, "observations": ["Solid flow", "Some gaps"]},
                "factual_accuracy": {"score": 16, "observations": ["Limited citations", "Mostly plausible"]},
                "writing_quality": {"score": 20, "observations": ["Readable", "Minor verbosity"]},
                "bias_detection": {"score": 16, "observations": ["Some one-sided framing", "Could add counterpoints"]},
            },
            "key_strengths": ["Clear thesis"],
            "key_weaknesses": ["Needs stronger evidence"],
            "recommendations": ["Add citations"],
            "transcript": [],
            "trial_meta": {"debate_rounds": 1},
        }
        await send_event({"type": "verdict", "report": report})
        return report

    monkeypatch.setattr(debate_manager, "run_debate", fake_run_debate)
    client = TestClient(app)
    start = client.post(
        "/api/review",
        json={"content_type": "text", "content": "Sample article content.", "enable_fact_check": False},
    )
    session_id = start.json()["session_id"]

    with client.websocket_connect(f"/ws/debate/{session_id}") as ws:
        meta = ws.receive_json()
        first = ws.receive_json()
        second = ws.receive_json()
        third = ws.receive_json()

    assert meta["type"] == "trial_meta"
    assert first["type"] == "debate_turn"
    assert second["type"] == "debate_turn"
    assert third["type"] == "verdict"


def test_health_returns_shape() -> None:
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "ollama" in body
    assert "crewai_available" in body
    assert "defaults" in body
