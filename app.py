"""
Clarify — paste a claim, get clarity in seconds.

Mind the Product / World Product Day 2026
Run: python app.py
"""
from __future__ import annotations

import html

import gradio as gr

from engine import ResearchClient, verify_claim
from pendo_track import track as pendo_track

_client = ResearchClient()
IS_LIVE = _client.is_live

EXAMPLES = [
    ("Startup stats", "90% of startups fail in their first year"),
    ("AI & PMs", "AI will replace all product managers by 2027"),
    ("Health myth", "Drinking bleach cures COVID-19"),
    ("Medicine", "Paracetamol is safe at label dose for fever"),
]

STATUS_LABEL = "Live search" if IS_LIVE else "Demo mode"
STATUS_HINT = (
    "Searching trusted sources in real time"
    if IS_LIVE
    else "Add NIMBLE_API_KEY in Space secrets for live web search"
)

PENDO_HEAD = """
<script>
(function(apiKey){
    (function(p,e,n,d,o){var v,w,x,y,z;o=p[d]=p[d]||{};o._q=o._q||[];
    v=['initialize','identify','updateOptions','pageLoad','track', 'trackAgent'];for(w=0,x=v.length;w<x;++w)(function(m){
    o[m]=o[m]||function(){o._q[m===v[0]?'unshift':'push']([m].concat([].slice.call(arguments,0)));};})(v[w]);
    y=e.createElement(n);y.async=!0;y.src='https://cdn.pendo.io/agent/static/'+apiKey+'/pendo.js';
    z=e.getElementsByTagName(n)[0];z.parentNode.insertBefore(y,z);})(window,document,'script','pendo');
})('fb4bba18-2aa1-4cf8-b01f-3d446a8a0f39');

pendo.initialize({
    visitor: {
        id: ''
    }
});
</script>
"""

CSS = """
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700&family=Instrument+Serif:ital@0;1&display=swap');

:root {
    --surface: #ffffff;
    --surface-muted: #f4f6fb;
    --border: #e2e8f0;
    --text: #0f172a;
    --text-muted: #64748b;
    --accent: #4f46e5;
    --accent-soft: #eef2ff;
    --radius: 16px;
    --shadow: 0 1px 2px rgba(15, 23, 42, 0.06), 0 12px 40px rgba(15, 23, 42, 0.08);
}

html, body {
    margin: 0;
    min-height: 100%;
    background: #0b0f1a !important;
}

.gradio-container {
    max-width: 1080px !important;
    width: 100% !important;
    margin: 0 auto !important;
    padding: 0 20px 48px !important;
    background: transparent !important;
    font-family: "DM Sans", system-ui, sans-serif !important;
}

.contain, .main, .wrap, .app, .gradio-container > .main {
    background: transparent !important;
}

footer, .footer { display: none !important; }

.clarify-header-wrap, .clarify-footer-wrap {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
}

.clarify-workspace {
    gap: 20px !important;
    align-items: stretch !important;
}

.clarify-input-col, .clarify-results-col {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    box-shadow: var(--shadow) !important;
    padding: 24px !important;
    min-height: 480px !important;
}

.clarify-input-col label span {
    font-weight: 600 !important;
    color: var(--text) !important;
    font-size: 0.88rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.06em !important;
}

.clarify-input-col textarea {
    font-family: "DM Sans", system-ui, sans-serif !important;
    font-size: 1rem !important;
    line-height: 1.6 !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    padding: 16px !important;
    background: var(--surface) !important;
    min-height: 140px !important;
}

.clarify-input-col textarea:focus {
    border-color: #a5b4fc !important;
    box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.12) !important;
    outline: none !important;
}

.clarify-check-btn button {
    width: 100% !important;
    min-height: 52px !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    background: linear-gradient(135deg, #4f46e5 0%, #6366f1 100%) !important;
    border: none !important;
    box-shadow: 0 4px 14px rgba(79, 70, 229, 0.32) !important;
}

.clarify-check-btn button:hover {
    box-shadow: 0 6px 20px rgba(79, 70, 229, 0.4) !important;
}

.clarify-examples-label {
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--text-muted);
    margin: 20px 0 10px;
}

.clarify-example-row {
    flex-wrap: wrap !important;
    gap: 8px !important;
}

.clarify-example-row button {
    border-radius: 999px !important;
    font-size: 0.8rem !important;
    font-weight: 500 !important;
    padding: 7px 14px !important;
    border: 1px solid var(--border) !important;
    background: var(--surface) !important;
    color: var(--text-muted) !important;
    box-shadow: none !important;
    flex: 0 1 auto !important;
    min-width: 0 !important;
}

.clarify-example-row button:hover {
    border-color: #c7d2fe !important;
    color: var(--accent) !important;
    background: var(--accent-soft) !important;
}

.clarify-results-col {
    padding: 0 !important;
    overflow: hidden !important;
}

.clarify-results-col > .html-container {
    padding: 0 !important;
    margin: 0 !important;
    border: none !important;
    background: transparent !important;
}

/* Result panel HTML */
.clarify-result * { box-sizing: border-box; }

.clarify-result .panel-head {
    padding: 20px 24px 0;
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--text-muted);
}

.clarify-result .panel-body { padding: 16px 24px 24px; }

.clarify-result .empty-state {
    text-align: center;
    padding: 72px 28px;
    color: var(--text-muted);
}

.clarify-result .empty-icon {
    width: 56px;
    height: 56px;
    margin: 0 auto 16px;
    border-radius: 16px;
    background: var(--surface-muted);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.4rem;
    color: #94a3b8;
}

.clarify-result .empty-state h3 {
    margin: 0 0 8px;
    color: var(--text);
    font-size: 1.05rem;
    font-weight: 600;
}

.clarify-result .empty-state p {
    margin: 0;
    font-size: 0.9rem;
    line-height: 1.55;
    max-width: 280px;
    margin-left: auto;
    margin-right: auto;
}

.clarify-result .verdict-banner {
    border-radius: 14px;
    padding: 18px 20px;
    margin-bottom: 16px;
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 14px;
}

.clarify-result .verdict-banner.supported {
    background: linear-gradient(135deg, #ecfdf5, #d1fae5);
    border: 1px solid #6ee7b7;
}

.clarify-result .verdict-banner.disputed {
    background: linear-gradient(135deg, #fef2f2, #fee2e2);
    border: 1px solid #fca5a5;
}

.clarify-result .verdict-banner.mixed {
    background: linear-gradient(135deg, #fffbeb, #fef3c7);
    border: 1px solid #fcd34d;
}

.clarify-result .verdict-label {
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    opacity: 0.65;
    margin-bottom: 4px;
}

.clarify-result .verdict-value {
    font-family: "Instrument Serif", Georgia, serif;
    font-size: 1.85rem;
    line-height: 1.1;
    margin: 0;
    color: var(--text);
}

.clarify-result .confidence-badge {
    flex-shrink: 0;
    padding: 7px 11px;
    border-radius: 9px;
    background: rgba(255, 255, 255, 0.7);
    font-size: 0.75rem;
    font-weight: 600;
    color: var(--text);
}

.clarify-result .claim-block {
    background: var(--surface-muted);
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 16px;
}

.clarify-result .claim-block .label {
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--text-muted);
    margin-bottom: 6px;
}

.clarify-result .claim-block .text {
    margin: 0;
    font-size: 0.95rem;
    line-height: 1.55;
    color: var(--text);
}

.clarify-result .summary-block p {
    margin: 0 0 18px;
    font-size: 0.92rem;
    line-height: 1.65;
    color: #334155;
}

.clarify-result .sources-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 10px;
}

.clarify-result .sources-header h4 {
    margin: 0;
    font-size: 0.82rem;
    font-weight: 700;
    color: var(--text);
}

.clarify-result .sources-count {
    font-size: 0.75rem;
    color: var(--text-muted);
}

.clarify-result .source-card {
    border: 1px solid var(--border);
    border-radius: 11px;
    padding: 12px 14px;
    margin-bottom: 8px;
    background: var(--surface);
}

.clarify-result .source-card:hover { border-color: #c7d2fe; }

.clarify-result .source-top {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 5px;
}

.clarify-result .source-title {
    margin: 0;
    font-size: 0.88rem;
    font-weight: 600;
    color: var(--text);
    line-height: 1.35;
}

.clarify-result .source-title a {
    color: inherit;
    text-decoration: none;
}

.clarify-result .source-title a:hover { color: var(--accent); }

.clarify-result .trust-badge {
    flex-shrink: 0;
    font-size: 0.68rem;
    font-weight: 700;
    padding: 3px 7px;
    border-radius: 6px;
    text-transform: uppercase;
}

.clarify-result .trust-badge.high { background: #dcfce7; color: #166534; }
.clarify-result .trust-badge.medium { background: #fef9c3; color: #854d0e; }
.clarify-result .trust-badge.low { background: #f1f5f9; color: #475569; }

.clarify-result .source-snippet {
    margin: 0;
    font-size: 0.82rem;
    line-height: 1.5;
    color: var(--text-muted);
}

.clarify-result .source-domain {
    margin-top: 6px;
    font-size: 0.72rem;
    color: #94a3b8;
}

.clarify-result .loading {
    text-align: center;
    padding: 80px 24px;
}

.clarify-result .spinner {
    width: 34px;
    height: 34px;
    border: 3px solid #e2e8f0;
    border-top-color: var(--accent);
    border-radius: 50%;
    margin: 0 auto 14px;
    animation: clarify-spin 0.75s linear infinite;
}

@keyframes clarify-spin { to { transform: rotate(360deg); } }

/* Header / footer HTML */
.clarify-brand * { box-sizing: border-box; }

.clarify-brand .page-header {
    text-align: center;
    padding: 44px 0 28px;
}

.clarify-brand .brand-row {
    display: inline-flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
}

.clarify-brand .brand-mark {
    width: 42px;
    height: 42px;
    border-radius: 12px;
    background: linear-gradient(135deg, #4f46e5, #818cf8);
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    font-weight: 700;
    font-size: 1.15rem;
    box-shadow: 0 8px 24px rgba(79, 70, 229, 0.35);
}

.clarify-brand .brand-name {
    font-family: "Instrument Serif", Georgia, serif;
    font-size: 2.1rem;
    font-weight: 400;
    color: #f8fafc;
    letter-spacing: -0.02em;
    margin: 0;
}

.clarify-brand .tagline {
    color: #94a3b8;
    font-size: 1.02rem;
    margin: 0 auto 14px;
    max-width: 500px;
    line-height: 1.5;
}

.clarify-brand .status-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 6px 14px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #cbd5e1;
    font-size: 0.78rem;
    font-weight: 500;
}

.clarify-brand .status-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #34d399;
    box-shadow: 0 0 0 3px rgba(52, 211, 153, 0.22);
}

.clarify-brand .status-dot.demo {
    background: #fbbf24;
    box-shadow: 0 0 0 3px rgba(251, 191, 36, 0.22);
}

.clarify-brand .page-footer {
    text-align: center;
    margin-top: 32px;
    padding-top: 20px;
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    color: #64748b;
    font-size: 0.8rem;
    line-height: 1.6;
}

.clarify-brand .page-footer strong {
    color: #94a3b8;
    font-weight: 600;
}
"""


def _esc(text: str) -> str:
    return html.escape(str(text or ""))


def _header_html() -> str:
    dot = "" if IS_LIVE else " demo"
    return f"""
    <div class="clarify-brand">
        <header class="page-header">
            <div class="brand-row">
                <div class="brand-mark">C</div>
                <h1 class="brand-name">Clarify</h1>
            </div>
            <p class="tagline">Paste what you're not sure about. Get a clear, sourced verdict in seconds.</p>
            <div class="status-pill">
                <span class="status-dot{dot}"></span>
                <span>{_esc(STATUS_LABEL)} · {_esc(STATUS_HINT)}</span>
            </div>
        </header>
    </div>
    """


def _footer_html() -> str:
    return """
    <div class="clarify-brand">
        <footer class="page-footer">
            <strong>Mind the Product · World Product Day 2026</strong><br>
            Built for PMs and curious people who want clarity before they share.
        </footer>
    </div>
    """


def _render_empty() -> str:
    return """
    <div class="clarify-result">
        <div class="panel-head">Results</div>
        <div class="panel-body">
            <div class="empty-state">
                <div class="empty-icon">◎</div>
                <h3>Your verdict appears here</h3>
                <p>Paste a headline or claim on the left, then hit <strong>Check claim</strong>.</p>
            </div>
        </div>
    </div>
    """


def _render_loading() -> str:
    return """
    <div class="clarify-result">
        <div class="panel-head">Results</div>
        <div class="panel-body">
            <div class="loading">
                <div class="spinner"></div>
                <p style="margin:0;color:#64748b;font-weight:500;font-size:0.9rem;">Checking trusted sources…</p>
            </div>
        </div>
    </div>
    """


def _render_sources(sources: list) -> str:
    if not sources:
        return '<p style="color:#64748b;font-size:0.88rem;margin:0;">No allowlisted sources found. Try rephrasing.</p>'

    cards = []
    for s in sources[:5]:
        title = _esc(s.get("title", "Source"))
        url = _esc(s.get("url", ""))
        snippet = _esc((s.get("snippet") or "")[:200])
        tier = _esc(s.get("tier", "medium"))
        trust = s.get("trust_score", "—")
        domain = _esc(s.get("domain", ""))
        link = f'<a href="{url}" target="_blank" rel="noopener">{title}</a>' if url else title
        cards.append(f"""
            <div class="source-card">
                <div class="source-top">
                    <p class="source-title">{link}</p>
                    <span class="trust-badge {tier}">{tier} · {trust}</span>
                </div>
                <p class="source-snippet">{snippet}</p>
                <div class="source-domain">{domain}</div>
            </div>
        """)
    return "\n".join(cards)


def _render_result(result: dict) -> str:
    vkey = result["verdict"].lower().strip()
    sources = result.get("sources", [])
    return f"""
    <div class="clarify-result">
        <div class="panel-head">Results</div>
        <div class="panel-body">
            <div class="verdict-banner {vkey}">
                <div>
                    <div class="verdict-label">Verdict</div>
                    <h2 class="verdict-value">{_esc(result['verdict'])}</h2>
                </div>
                <span class="confidence-badge">{_esc(result['confidence'])} confidence</span>
            </div>
            <div class="claim-block">
                <div class="label">Claim checked</div>
                <p class="text">{_esc(result['claim'])}</p>
            </div>
            <div class="summary-block">
                <p>{_esc(result['summary'])}</p>
            </div>
            <div class="sources-header">
                <h4>Evidence</h4>
                <span class="sources-count">{len(sources)} source{'s' if len(sources) != 1 else ''}</span>
            </div>
            {_render_sources(sources)}
        </div>
    </div>
    """


def analyze(claim_text: str) -> str:
    if not claim_text or not claim_text.strip():
        return _render_empty()
    result = verify_claim(claim_text.strip())
    sources = result.get("sources", [])
    top_source = sources[0] if sources else {}
    avg_trust = (
        round(sum(s.get("trust_score", 0) for s in sources) / len(sources), 3)
        if sources
        else 0
    )
    pendo_track("claim_verified", {
        "claim_text": claim_text.strip()[:200],
        "claim_length": len(claim_text.strip()),
        "verdict": result.get("verdict", ""),
        "confidence": result.get("confidence", ""),
        "mode": result.get("mode", ""),
        "source_count": len(sources),
        "avg_trust_score": avg_trust,
        "top_source_domain": top_source.get("domain", ""),
        "top_source_tier": top_source.get("tier", ""),
    })
    return _render_result(result)


def build_ui() -> gr.Blocks:
    theme = gr.themes.Base(
        primary_hue=gr.themes.colors.indigo,
        neutral_hue=gr.themes.colors.slate,
        font=[gr.themes.GoogleFont("DM Sans"), "system-ui", "sans-serif"],
    ).set(
        body_background_fill="transparent",
        block_background_fill="#ffffff",
        block_border_width="0px",
        block_shadow="none",
        button_primary_background_fill="linear-gradient(135deg, #4f46e5, #6366f1)",
        button_primary_text_color="white",
        input_background_fill="#ffffff",
    )

    with gr.Blocks(
        title="Clarify — Fact-check claims instantly",
        theme=theme,
        css=CSS,
        head=PENDO_HEAD,
        fill_width=True,
    ) as demo:
        gr.HTML(_header_html(), elem_classes=["clarify-header-wrap"])

        with gr.Row(elem_classes=["clarify-workspace"]):
            with gr.Column(scale=1, elem_classes=["clarify-input-col"]):
                claim = gr.Textbox(
                    label="What did you read?",
                    placeholder="Paste a viral headline, LinkedIn post, startup stat, or health claim…",
                    lines=5,
                    max_lines=8,
                )
                check_btn = gr.Button(
                    "Check claim",
                    variant="primary",
                    size="lg",
                    elem_classes=["clarify-check-btn"],
                )
                gr.HTML('<div class="clarify-examples-label">Try an example</div>')
                with gr.Row(elem_classes=["clarify-example-row"]):
                    example_btns = [gr.Button(label, size="sm") for label, _ in EXAMPLES]

            with gr.Column(scale=1, elem_classes=["clarify-results-col"]):
                results_html = gr.HTML(value=_render_empty())

        gr.HTML(_footer_html(), elem_classes=["clarify-footer-wrap"])

        for idx, (btn, (label, text)) in enumerate(zip(example_btns, EXAMPLES)):
            def _select_example(t=text, lbl=label, i=idx):
                pendo_track("example_claim_selected", {
                    "example_label": lbl,
                    "example_claim_text": t[:200],
                    "example_index": i,
                })
                return t
            btn.click(_select_example, outputs=claim)

        check_btn.click(fn=lambda: _render_loading(), outputs=results_html).then(
            fn=analyze, inputs=claim, outputs=results_html
        )
        claim.submit(fn=lambda: _render_loading(), outputs=results_html).then(
            fn=analyze, inputs=claim, outputs=results_html
        )

    return demo


if __name__ == "__main__":
    build_ui().launch(server_name="0.0.0.0", server_port=7862, show_error=True)
