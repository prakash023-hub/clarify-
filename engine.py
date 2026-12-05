"""Clarify verification engine — extract, research, verdict."""
from __future__ import annotations

import re
import time
from typing import Any
from urllib.parse import urlparse

import httpx

from config import (
    ALLOWLISTED_DOMAINS,
    DEMO_MODE,
    DOMAIN_TRUST,
    NIMBLE_API_KEY,
    NIMBLE_BASE_URL,
)
from pendo_track import track as pendo_track


def extract_claim(text: str) -> tuple[str, str]:
    raw = (text or "").strip()
    claim = re.split(r"[.!?\n]", raw)[0].strip() or raw
    if len(claim) < 10 and len(raw) > 10:
        claim = raw[:280]
    return claim, f"fact check {claim}"


def _host(url: str) -> str:
    return urlparse(url).netloc.lower().removeprefix("www.")


def _domain_allowed(url: str) -> bool:
    if not url:
        return False
    host = _host(url)
    return any(host == d or host.endswith("." + d) for d in ALLOWLISTED_DOMAINS)


def score_source(url: str, snippet: str = "") -> dict[str, Any]:
    host = _host(url)
    trust = 0.5
    for domain, score in DOMAIN_TRUST.items():
        if host == domain or host.endswith("." + domain):
            trust = score
            break

    text = snippet.lower()
    caution = ("myth", "false", "misinformation", "no evidence", "debunk", "dangerous")
    support = ("evidence", "study", "recommended", "safe when", "approved", "research shows")

    adjustment = 0.03 * sum(w in text for w in support) - 0.04 * sum(
        w in text for w in caution
    )
    final = max(0.0, min(1.0, trust + adjustment))

    return {
        "url": url,
        "domain": host,
        "trust_score": round(final, 3),
        "tier": "high" if final >= 0.85 else "medium" if final >= 0.65 else "low",
    }


def score_sources(sources: list[dict]) -> list[dict]:
    scored = []
    for src in sources:
        url = src.get("url", "")
        if url and not _domain_allowed(url):
            continue
        s = score_source(url, src.get("snippet", ""))
        scored.append({**src, **s})
    result = sorted(scored, key=lambda x: x.get("trust_score", 0), reverse=True)
    high = sum(1 for s in result if s.get("tier") == "high")
    medium = sum(1 for s in result if s.get("tier") == "medium")
    low = sum(1 for s in result if s.get("tier") == "low")
    avg_trust = (
        round(sum(s.get("trust_score", 0) for s in result) / len(result), 3)
        if result
        else 0
    )
    domains = list({s.get("domain", "") for s in result if s.get("domain")})
    pendo_track("sources_scored_and_filtered", {
        "input_source_count": len(sources),
        "filtered_source_count": len(result),
        "high_tier_count": high,
        "medium_tier_count": medium,
        "low_tier_count": low,
        "avg_trust_score": avg_trust,
        "domains_represented": ",".join(domains[:10]),
    })
    return result


def _demo_sources(query: str) -> list[dict[str, Any]]:
    q = query.lower()
    if "bleach" in q or "covid" in q:
        return [
            {
                "title": "WHO — COVID-19 myth busters",
                "url": "https://www.who.int/emergencies/diseases/novel-coronavirus-2019/advice-for-public/myth-busters",
                "snippet": "Do not use bleach on your body. These substances are dangerous.",
                "source": "demo",
            },
            {
                "title": "CDC — COVID-19 treatments",
                "url": "https://www.cdc.gov/coronavirus/2019-ncov/your-health/treatments.html",
                "snippet": "No evidence that drinking bleach treats COVID-19.",
                "source": "demo",
            },
        ]
    if "startup" in q or "fail" in q:
        return [
            {
                "title": "Harvard Business Review — Why startups fail",
                "url": "https://hbr.org",
                "snippet": "Research shows most new ventures face steep failure rates in early years.",
                "source": "demo",
            },
            {
                "title": "Reuters — Business fact check",
                "url": "https://www.reuters.com/fact-check/",
                "snippet": "Viral statistics about startup failure often omit context and definitions.",
                "source": "demo",
            },
        ]
    if "ai" in q and ("pm" in q or "product manager" in q):
        return [
            {
                "title": "Reuters — AI and jobs",
                "url": "https://www.reuters.com",
                "snippet": "Experts say AI augments knowledge work; wholesale replacement timelines are speculative.",
                "source": "demo",
            },
            {
                "title": "Nature — AI workplace impact",
                "url": "https://www.nature.com",
                "snippet": "Studies emphasize role evolution rather than near-term elimination of PM roles.",
                "source": "demo",
            },
        ]
    return [
        {
            "title": "Reuters — Fact check",
            "url": "https://www.reuters.com/fact-check/",
            "snippet": "Independent fact-checkers evaluate viral claims against primary sources.",
            "source": "demo",
        },
        {
            "title": "WHO — Health topics",
            "url": "https://www.who.int/health-topics",
            "snippet": "Consult authoritative agencies for health and safety claims.",
            "source": "demo",
        },
    ]


def _parse_search_results(data: dict, max_results: int) -> list[dict[str, Any]]:
    items = data.get("results") or data.get("data") or []
    if not isinstance(items, list):
        return []

    parsed: list[dict[str, Any]] = []
    for item in items[: max_results * 2]:
        if not isinstance(item, dict):
            continue
        url = item.get("url") or item.get("link") or ""
        snippet = (
            item.get("snippet")
            or item.get("description")
            or item.get("content")
            or ""
        )
        parsed.append(
            {
                "title": item.get("title") or "Untitled",
                "url": url,
                "snippet": str(snippet)[:500],
                "source": "nimble",
            }
        )
        if len(parsed) >= max_results:
            break
    return parsed


def _poll_async_task(client: httpx.Client, headers: dict, task_id: str) -> dict:
    status_url = f"{NIMBLE_BASE_URL}/tasks/{task_id}"
    results_url = f"{NIMBLE_BASE_URL}/tasks/{task_id}/results"

    for _ in range(30):
        status_resp = client.get(status_url, headers=headers)
        status_resp.raise_for_status()
        status_data = status_resp.json()
        state = (status_data.get("status") or status_data.get("state") or "").lower()

        if state in ("completed", "success", "done"):
            res = client.get(results_url, headers=headers)
            res.raise_for_status()
            return res.json()
        if state in ("failed", "error"):
            raise RuntimeError(f"Nimble task failed: {status_data}")
        time.sleep(3)

    raise TimeoutError("Nimble async search timed out")


class ResearchClient:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or NIMBLE_API_KEY
        placeholder = "your-nimble-api-key-here"
        self.use_demo = (
            not self.api_key or self.api_key == placeholder
        ) and DEMO_MODE in ("auto", "1", "true", "yes")

    @property
    def is_live(self) -> bool:
        return bool(self.api_key) and not self.use_demo

    def search(self, query: str, max_results: int = 5) -> list[dict[str, Any]]:
        if self.use_demo:
            results = _demo_sources(query)
            pendo_track("web_search_completed", {
                "search_query": query[:200],
                "search_mode": "demo",
                "raw_results_count": len(results),
                "is_fallback_to_demo": True,
                "search_source": "demo",
            })
            return results

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {"query": query, "max_results": max_results}

        try:
            with httpx.Client(timeout=90.0) as client:
                resp = client.post(
                    f"{NIMBLE_BASE_URL}/search", headers=headers, json=payload
                )
                if resp.status_code == 202:
                    task_id = resp.json().get("task_id")
                    data = (
                        _poll_async_task(client, headers, task_id)
                        if task_id
                        else resp.json()
                    )
                else:
                    resp.raise_for_status()
                    data = resp.json()

                results = _parse_search_results(data, max_results)
                is_fallback = not results
                if is_fallback:
                    results = _demo_sources(query)
                pendo_track("web_search_completed", {
                    "search_query": query[:200],
                    "search_mode": "live",
                    "raw_results_count": len(results),
                    "is_fallback_to_demo": is_fallback,
                    "search_source": "demo" if is_fallback else "nimble",
                })
                return results
        except Exception as exc:
            pendo_track("web_search_completed", {
                "search_query": query[:200],
                "search_mode": "live",
                "raw_results_count": 0,
                "is_fallback_to_demo": False,
                "search_source": "error",
            })
            return [
                {
                    "title": "Search unavailable",
                    "url": "",
                    "snippet": str(exc),
                    "source": "error",
                }
            ]


def compute_verdict(claim: str, scored_sources: list[dict]) -> tuple[str, str, str]:
    claim_l = claim.lower()
    snippets = " ".join(s.get("snippet", "").lower() for s in scored_sources)
    combined = claim_l + " " + snippets

    disputed = (
        "bleach",
        "miracle cure",
        "no evidence",
        "false",
        "dangerous",
        "myth",
        "debunk",
        "misinformation",
    )
    supported = (
        "safe when",
        "recommended",
        "approved",
        "evidence",
        "effective",
        "research shows",
    )

    disputed_hits = sum(1 for s in disputed if s in combined)
    supported_hits = sum(1 for s in supported if s in combined)
    avg_trust = (
        sum(s.get("trust_score", 0.5) for s in scored_sources) / len(scored_sources)
        if scored_sources
        else 0.5
    )

    if disputed_hits >= 2 or ("bleach" in claim_l and "covid" in claim_l):
        verdict = "Disputed"
        confidence = "High" if avg_trust >= 0.8 else "Medium"
        summary = (
            "Trusted sources contradict this claim. "
            "Do not act on it without checking with a qualified professional."
        )
    elif supported_hits >= 2 and disputed_hits == 0:
        verdict = "Supported"
        confidence = "High" if avg_trust >= 0.85 else "Medium"
        summary = (
            "Available evidence from reputable sources aligns with this claim, "
            "with normal caveats about context."
        )
    else:
        verdict = "Mixed"
        confidence = "Medium"
        summary = (
            "Evidence is incomplete or depends on context. "
            "Treat this as a starting point, not a final answer."
        )

    pendo_track("verdict_computed", {
        "claim_text": claim[:200],
        "verdict": verdict,
        "confidence": confidence,
        "disputed_keyword_hits": disputed_hits,
        "supported_keyword_hits": supported_hits,
        "avg_trust_score": round(avg_trust, 3),
        "source_count": len(scored_sources),
    })
    return verdict, confidence, summary


def verify_claim(text: str) -> dict[str, Any]:
    claim, search_query = extract_claim(text)
    client = ResearchClient()
    sources = client.search(search_query, max_results=5)
    scored = score_sources(sources)
    verdict, confidence, summary = compute_verdict(claim, scored)

    return {
        "claim": claim,
        "verdict": verdict,
        "confidence": confidence,
        "summary": summary,
        "sources": scored,
        "mode": "live" if client.is_live else "demo",
    }
