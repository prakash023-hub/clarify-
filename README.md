---
title: Clarify
emoji: 🔍
colorFrom: sky
colorTo: indigo
sdk: gradio
sdk_version: 4.44.0
app_file: app.py
pinned: false
license: mit
---

# Clarify

**Paste what you're not sure about. Get clarity in seconds.**

Clarify is a shipped web product for [Mind the Product — World Product Day 2026](https://mindtheproduct.devpost.com/). Product managers, designers, and curious people paste a viral headline or claim and get a structured verdict with trusted sources.

## Live demo

Deploy to Hugging Face Spaces (see below) and add your public URL to Devpost.

## Who it's for

- PMs sanity-checking stats before a roadmap deck
- Anyone scrolling LinkedIn/Twitter who wants a second opinion
- Teams who need a fast "is this real?" check without opening ten tabs

## How it works

1. **Extract** — normalizes the pasted text into a checkable claim
2. **Research** — searches the live web (Nimble API) or curated demo sources
3. **Verdict** — Supported / Mixed / Disputed with trust-weighted sources

Only high-trust domains (WHO, CDC, Reuters, HBR, etc.) are scored and shown.

## Run locally

```bash
cd clarify
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open http://localhost:7862

Optional: copy `.env.example` to `.env` and set `NIMBLE_API_KEY` for live search.

## Deploy (Hugging Face Spaces)

1. Create repo on GitHub: `prakash023-hub/clarify`
2. Push this project
3. Go to [huggingface.co/new-space](https://huggingface.co/new-space) → Gradio → link GitHub repo
4. Add `NIMBLE_API_KEY` under **Settings → Repository secrets** (optional)
5. Space builds automatically — that URL is your Devpost **deployed project link**

## Novus.ai (required for prizes)

1. Register at [novus.pendo.io/register](https://novus.pendo.io/register)
2. Connect your GitHub repo (`clarify`)
3. Novus scans the codebase and opens a PR to add product analytics
4. Merge the PR and redeploy
5. Screenshot your Novus dashboard for Devpost

## Devpost checklist

- [ ] Public deployed URL (HF Spaces)
- [ ] Novus installed + dashboard screenshot
- [ ] 2–3 min demo video (YouTube unlisted)
- [ ] Description: what you built, who it's for, tools used

**Deadline:** Jun 20, 2026 @ 9:30 PM IST

## Tools

- Python, Gradio, httpx
- Built with Cursor
- Novus.ai for product analytics

## Example claims

- "90% of startups fail in their first year"
- "AI will replace all product managers by 2027"
- "Drinking bleach cures COVID-19"
