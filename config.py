"""Clarify — configuration and trusted-domain allowlist."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent

_env_file = ROOT / ".env"
if _env_file.is_file():
    for line in _env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))

NIMBLE_API_KEY = os.environ.get("NIMBLE_API_KEY", "")
NIMBLE_BASE_URL = os.environ.get("NIMBLE_BASE_URL", "https://sdk.nimbleway.com/v1")
DEMO_MODE = os.environ.get("CLARIFY_DEMO", "auto").lower()

ALLOWLISTED_DOMAINS: tuple[str, ...] = (
    "who.int",
    "cdc.gov",
    "nih.gov",
    "ncbi.nlm.nih.gov",
    "pubmed.ncbi.nlm.nih.gov",
    "reuters.com",
    "apnews.com",
    "bbc.com",
    "nature.com",
    "mayoclinic.org",
    "fda.gov",
    "statista.com",
    "hbr.org",
    "mckinsey.com",
    "productboard.com",
)

DOMAIN_TRUST: dict[str, float] = {
    "who.int": 0.98,
    "cdc.gov": 0.97,
    "fda.gov": 0.97,
    "nih.gov": 0.96,
    "reuters.com": 0.90,
    "apnews.com": 0.90,
    "bbc.com": 0.88,
    "nature.com": 0.92,
    "mayoclinic.org": 0.89,
    "statista.com": 0.86,
    "hbr.org": 0.84,
    "mckinsey.com": 0.83,
}
