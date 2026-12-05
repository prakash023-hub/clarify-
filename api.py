"""
Clarify API — backend for Lovable / any React frontend.

Run: uvicorn api:app --host 0.0.0.0 --port 8000
"""
from __future__ import annotations

import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from engine import ResearchClient, verify_claim
from pendo_track import track as pendo_track

_client = ResearchClient()

ALLOWED_ORIGINS = os.environ.get(
    "CLARIFY_CORS_ORIGINS",
    "http://localhost:5173,http://localhost:3000,https://lovable.dev",
).split(",")

app = FastAPI(title="Clarify API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in ALLOWED_ORIGINS if o.strip()],
    allow_origin_regex=r"https://.*\.lovable\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class VerifyRequest(BaseModel):
    claim: str = Field(..., min_length=3, max_length=2000)


class SourceOut(BaseModel):
    title: str
    url: str
    snippet: str
    domain: str
    trust_score: float
    tier: str


class VerifyResponse(BaseModel):
    claim: str
    verdict: str
    confidence: str
    summary: str
    mode: str
    sources: list[SourceOut]


@app.get("/health")
def health():
    return {"ok": True, "live_search": _client.is_live}


@app.post("/api/verify", response_model=VerifyResponse)
def verify(body: VerifyRequest):
    text = body.claim.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Claim cannot be empty")

    result = verify_claim(text)
    sources = [
        SourceOut(
            title=s.get("title", "Source"),
            url=s.get("url", ""),
            snippet=s.get("snippet", ""),
            domain=s.get("domain", ""),
            trust_score=float(s.get("trust_score", 0)),
            tier=s.get("tier", "medium"),
        )
        for s in result.get("sources", [])
    ]

    top_source = sources[0] if sources else None
    avg_trust = (
        round(sum(s.trust_score for s in sources) / len(sources), 3)
        if sources
        else 0
    )
    pendo_track("claim_verification_api_completed", {
        "claim_text": text[:200],
        "claim_length": len(text),
        "verdict": result["verdict"],
        "confidence": result["confidence"],
        "mode": result["mode"],
        "source_count": len(sources),
        "avg_trust_score": avg_trust,
        "top_source_domain": top_source.domain if top_source else "",
        "top_source_tier": top_source.tier if top_source else "",
    })

    return VerifyResponse(
        claim=result["claim"],
        verdict=result["verdict"],
        confidence=result["confidence"],
        summary=result["summary"],
        mode=result["mode"],
        sources=sources,
    )
