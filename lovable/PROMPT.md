# Copy everything below into Lovable (lovable.dev → New Project → paste prompt)

---

Build **Clarify** — a premium fact-checking web app for Mind the Product hackathon.

## Product

**One job:** User pastes a viral headline, LinkedIn post, startup stat, or health claim → app returns a clear verdict with cited sources.

**Audience:** Product managers and curious professionals who want clarity before they share.

**Tone:** Calm, trustworthy, editorial — like Linear meets Notion meets Perplexity. NOT playful, NOT hacker aesthetic.

## Design system (follow exactly)

- **Font:** Inter for UI, Fraunces or Playfair Display for the logo wordmark only
- **Background:** `#FAFAF9` (warm off-white), subtle grain optional
- **Surface cards:** white `#FFFFFF`, border `1px solid #E7E5E4`, radius `16px`, shadow `0 1px 3px rgba(0,0,0,0.04)`
- **Primary:** `#18181B` (near-black buttons), hover `#27272A`
- **Accent verdict colors:**
  - Supported: bg `#ECFDF5`, border `#6EE7B7`, text `#065F46`
  - Disputed: bg `#FEF2F2`, border `#FCA5A5`, text `#991B1B`
  - Mixed: bg `#FFFBEB`, border `#FCD34D`, text `#92400E`
- **Muted text:** `#78716C`
- **Max content width:** 1100px centered
- **Mobile-first**, beautiful on desktop with 2-column layout at `lg` breakpoint

## Page structure (single page app)

### Header (sticky, blur backdrop)
- Left: logo mark (simple "C" in rounded square, black) + wordmark "Clarify"
- Center (desktop): nav links — How it works, Examples (anchor scroll)
- Right: small pill badge — green dot + "Live" or amber "Demo" (read from API `/health`)

### Hero section
- Headline (Fraunces, 48px desktop / 32px mobile): **"Not sure if it's true? Clarify it."**
- Subhead (18px, muted): "Paste any claim. Get a sourced verdict in seconds."
- NO stock photos, NO illustrations — typography only

### Main workspace (2 columns on desktop)

**Left column — Input card**
- Label: "What did you read?"
- Large textarea, min-height 140px, placeholder: "e.g. 90% of startups fail in their first year"
- Primary button full width: **"Check claim"** — shows loading spinner + "Checking sources…" when active
- Below: "Try an example" with 4 clickable chips:
  - Startup stats → fills textarea
  - AI & PMs → fills textarea
  - Health myth → fills textarea
  - Medicine → fills textarea

**Right column — Results card**
- Default empty state: subtle icon + "Your verdict appears here" + helper text
- After submit, show:
  1. **Verdict banner** (large serif verdict word: Supported / Mixed / Disputed) + confidence badge top-right
  2. **Claim checked** block (gray bg inset)
  3. **Summary** paragraph
  4. **Evidence** section — list of source cards, each with:
     - Title (link opens new tab)
     - Trust badge (high/medium/low + score)
     - Snippet (2 lines max, truncate)
     - Domain in small muted text

### Footer
- "Mind the Product · World Product Day 2026"
- "Built by Prakash Raj"

## API integration (critical)

Backend URL is stored in env var `VITE_API_URL` (default `http://localhost:8000` for dev).

### GET `/health`
```json
{ "ok": true, "live_search": false }
```
Use `live_search` for header badge.

### POST `/api/verify`
Request:
```json
{ "claim": "Drinking bleach cures COVID-19" }
```

Response:
```json
{
  "claim": "Drinking bleach cures COVID-19",
  "verdict": "Disputed",
  "confidence": "High",
  "summary": "Trusted sources contradict this claim...",
  "mode": "demo",
  "sources": [
    {
      "title": "WHO — COVID-19 myth busters",
      "url": "https://www.who.int/...",
      "snippet": "Do not use bleach...",
      "domain": "who.int",
      "trust_score": 0.98,
      "tier": "high"
    }
  ]
}
```

Create `src/lib/api.ts`:
- `checkHealth()` → GET health
- `verifyClaim(claim: string)` → POST verify, handle errors with toast

Use React Query or simple useState for loading/error states.

## Components to create

- `Header.tsx`
- `Hero.tsx`
- `ClaimInput.tsx`
- `VerdictPanel.tsx`
- `SourceCard.tsx`
- `VerdictBanner.tsx`
- `ExampleChips.tsx`
- `pages/Index.tsx` (compose all)

## UX requirements

- Disable button while loading
- Smooth fade-in when results appear (framer-motion optional)
- Toast on API error: "Could not verify — try again"
- Textarea submits on Cmd+Enter
- Accessible: proper labels, focus rings, contrast AA
- No lorem ipsum — use real example claims

## Tech stack

- React + TypeScript + Vite
- Tailwind CSS
- shadcn/ui (Button, Textarea, Badge, Card, Skeleton, Toast)
- lucide-react icons

## Do NOT

- Do not use purple gradients or generic "AI slop" aesthetic
- Do not add auth, login, or dashboards
- Do not add chat interface — single input, single result
- Do not mock API in production — call real `VITE_API_URL`

Ship a polished, production-ready landing page that judges can click and use immediately.
