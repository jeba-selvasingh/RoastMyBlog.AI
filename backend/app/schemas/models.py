from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field, model_validator


class ReviewRequest(BaseModel):
    content_type: Literal["text", "pdf", "docx"]
    content: Optional[str] = None
    file: Optional[str] = None
    enable_fact_check: bool = False
    debate_rounds: Optional[int] = Field(default=None, ge=1, le=10)
    redact_pii: bool = False
    strictness: Literal["balanced", "strict", "lenient"] = "balanced"

    @model_validator(mode="after")
    def validate_payload(self) -> "ReviewRequest":
        if self.content_type == "text" and not self.content:
            raise ValueError("content is required for content_type='text'")
        if self.content_type in {"pdf", "docx"} and not self.file:
            raise ValueError("file is required for content_type='pdf'/'docx'")
        return self


class ReviewStartResponse(BaseModel):
    session_id: str
    ws_url: str


class CriterionReport(BaseModel):
    score: int = Field(ge=0, le=25)
    observations: List[str]


class VerdictReport(BaseModel):
    overall_score: int = Field(ge=0, le=100)
    verdict: str
    criteria: Dict[str, CriterionReport]
    key_strengths: List[str]
    key_weaknesses: List[str]
    recommendations: List[str]
    transcript: List[dict]
