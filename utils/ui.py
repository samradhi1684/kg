"""
utils/ui.py
All Streamlit rendering helpers – keeps app.py clean.
"""

import streamlit as st
import streamlit.components.v1 as components

from utils.session import MAX_INPUT_CHARS, calls_remaining
from utils.graph import build_graph_html

# ── Example texts ─────────────────────────────────────────────────────────────
EXAMPLES = {
    "🎓 Student": (
        "Albert Einstein was a physicist who developed the theory of relativity. "
        "He was born in Germany and later moved to the United States. "
        "Einstein won the Nobel Prize in Physics in 1921."
    ),
    "🏢 Company": (
        "Apple was founded by Steve Jobs, Steve Wozniak, and Ronald Wayne. "
        "Apple is headquartered in Cupertino, California. "
        "The company manufactures the iPhone and the MacBook."
    ),
    "🌍 Personal": (
        "Paris is the capital of France and is known for the Eiffel Tower. "
        "The Eiffel Tower was designed by Gustave Eiffel. "
        "France is a member of the European Union."
    ),
}


# ── CSS injection ─────────────────────────────────────────────────────────────

def inject_css():
    st.markdown(
        """
        <style>
        /* ── Google Fonts ─────────────────────────────────── */
        @import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;600&display=swap');

        /* ── Global reset ─────────────────────────────────── */
        html, body, [class*="css"] {
            font-family: 'DM Sans', sans-serif;
        }

        /* ── Hero header ──────────────────────────────────── */
        .kg-hero {
            background: linear-gradient(135deg, #1a1f3c 0%, #0d1117 60%, #1a0a2e 100%);
            border: 1px solid #2d3561;
            border-radius: 16px;
            padding: 2.5rem 2rem 2rem;
            margin-bottom: 2rem;
            position: relative;
            overflow: hidden;
        }
        .kg-hero::before {
            content: "";
            position: absolute;
            top: -60px; right: -60px;
            width: 240px; height: 240px;
            background: radial-gradient(circle, rgba(108,99,255,0.18) 0%, transparent 70%);
            border-radius: 50%;
        }
        .kg-hero-title {
            font-family: 'Space Mono', monospace;
            font-size: 2.1rem;
            font-weight: 700;
            color: #ffffff;
            margin: 0 0 0.4rem;
            letter-spacing: -0.5px;
        }
        .kg-hero-title span { color: #6C63FF; }
        .kg-hero-sub {
            color: #8892b0;
            font-size: 1.05rem;
            margin: 0;
            font-weight: 300;
        }

        /* ── Section cards ────────────────────────────────── */
        .kg-section {
            background: #161b2e;
            border: 1px solid #252d4a;
            border-radius: 12px;
            padding: 1.5rem 1.5rem 1.2rem;
            margin-bottom: 1.5rem;
        }
        .kg-section-title {
            font-family: 'Space Mono', monospace;
            font-size: 0.85rem;
            font-weight: 700;
            letter-spacing: 1.5px;
            text-transform: uppercase;
            color: #6C63FF;
            margin: 0 0 1rem;
        }

        /* ── Triple pill cards ────────────────────────────── */
        .triple-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 0.75rem;
        }
        .triple-card {
            background: #0d1117;
            border: 1px solid #2d3561;
            border-radius: 10px;
            padding: 0.9rem 1rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
            flex-wrap: wrap;
        }
        .pill {
            padding: 0.25rem 0.75rem;
            border-radius: 999px;
            font-size: 0.82rem;
            font-weight: 600;
            white-space: nowrap;
        }
        .pill-subject  { background: rgba(108,99,255,0.2); color: #a89bff; border: 1px solid #6C63FF; }
        .pill-relation { background: rgba(160,174,192,0.1); color: #CBD5E0; border: 1px solid #4a5568; font-style: italic; }
        .pill-object   { background: rgba(255,101,132,0.15); color: #ffb3c4; border: 1px solid #FF6584; }
        .pill-arrow    { color: #4a5568; font-size: 1rem; }

        /* ── Concept boxes ────────────────────────────────── */
        .concept-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 1rem;
            margin-top: 0.75rem;
        }
        .concept-box {
            border-radius: 10px;
            padding: 1rem;
            text-align: center;
        }
        .concept-subject  { background: rgba(108,99,255,0.12); border: 1px solid rgba(108,99,255,0.35); }
        .concept-relation { background: rgba(160,174,192,0.08); border: 1px solid rgba(160,174,192,0.2); }
        .concept-object   { background: rgba(255,101,132,0.1); border: 1px solid rgba(255,101,132,0.3); }
        .concept-icon  { font-size: 1.8rem; margin-bottom: 0.4rem; }
        .concept-label { font-family: 'Space Mono', monospace; font-size: 0.75rem; font-weight: 700;
                         letter-spacing: 1px; text-transform: uppercase; margin-bottom: 0.3rem; }
        .concept-desc  { font-size: 0.82rem; color: #8892b0; line-height: 1.4; }

        /* ── Why KG section ───────────────────────────────── */
        .why-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
            gap: 0.75rem;
            margin-top: 0.75rem;
        }
        .why-box {
            background: #0d1117;
            border: 1px solid #252d4a;
            border-radius: 10px;
            padding: 1rem;
        }
        .why-icon  { font-size: 1.5rem; margin-bottom: 0.4rem; }
        .why-label { font-weight: 600; font-size: 0.9rem; color: #e2e8f0; margin-bottom: 0.25rem; }
        .why-desc  { font-size: 0.8rem; color: #718096; line-height: 1.45; }

        /* ── Rate-limit badge ─────────────────────────────── */
        .rate-badge {
            display: inline-block;
            background: rgba(108,99,255,0.15);
            border: 1px solid rgba(108,99,255,0.4);
            color: #a89bff;
            padding: 0.15rem 0.7rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-family: 'Space Mono', monospace;
        }

        /* ── Streamlit overrides ──────────────────────────── */
        .stTextArea textarea {
            background: #0d1117 !important;
            border: 1px solid #2d3561 !important;
            border-radius: 10px !important;
            color: #e2e8f0 !important;
            font-family: 'DM Sans', sans-serif !important;
            font-size: 0.95rem !important;
        }
        .stButton > button {
            background: linear-gradient(135deg, #6C63FF, #8B5CF6) !important;
            color: white !important;
            border: none !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
            font-family: 'DM Sans', sans-serif !important;
            padding: 0.5rem 1.5rem !important;
        }
        .stButton > button:hover {
            background: linear-gradient(135deg, #7C73FF, #9B6CF6) !important;
            transform: translateY(-1px);
        }

        /* ── Footer ───────────────────────────────────────── */
        .kg-footer {
            text-align: center;
            color: #4a5568;
            font-size: 0.8rem;
            margin-top: 3rem;
            padding-top: 1.5rem;
            border-top: 1px solid #1a2035;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ── Header ────────────────────────────────────────────────────────────────────

def render_header():
    st.markdown(
        """
        <div class="kg-hero">
          <p class="kg-hero-title">🧠 Knowledge <span>Graph</span> Playground</p>
          <p class="kg-hero-sub">
            Turn any sentence into an interactive knowledge graph.
            Powered by Hugging Face · Built for curious minds.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ── Input section ─────────────────────────────────────────────────────────────

def render_input_section() -> tuple[str, bool]:
    st.markdown('<div class="kg-section">', unsafe_allow_html=True)
    st.markdown('<p class="kg-section-title">📝 Your Text</p>', unsafe_allow_html=True)

    # Example buttons
    cols = st.columns(len(EXAMPLES) + 1)
    for idx, (label, example_text) in enumerate(EXAMPLES.items()):
        if cols[idx].button(label, key=f"ex_{idx}"):
            st.session_state["input_text"] = example_text

    # Rate limit badge
    remaining = calls_remaining()
    cols[-1].markdown(
        f'<div style="padding-top:0.4rem">'
        f'<span class="rate-badge">⚡ {remaining} calls left</span></div>',
        unsafe_allow_html=True,
    )

    default_text = st.session_state.get("input_text", "")
    text = st.text_area(
        "Enter a few sentences about any topic:",
        value=default_text,
        height=120,
        max_chars=MAX_INPUT_CHARS,
        placeholder="e.g. Marie Curie was a physicist who discovered radium. She was born in Poland...",
        label_visibility="collapsed",
    )

    # Character counter
    char_count = len(text)
    color = "#FF6584" if char_count > MAX_INPUT_CHARS * 0.9 else "#6C63FF"
    st.markdown(
        f'<p style="color:{color};font-size:0.78rem;text-align:right;margin-top:-0.5rem">'
        f'{char_count}/{MAX_INPUT_CHARS} characters</p>',
        unsafe_allow_html=True,
    )

    submitted = st.button("🔍 Extract Knowledge Graph", use_container_width=False)
    st.markdown("</div>", unsafe_allow_html=True)

    return text, submitted


# ── Triples section ───────────────────────────────────────────────────────────

def render_triples_section(triples: list[dict]):
    st.markdown('<div class="kg-section">', unsafe_allow_html=True)
    st.markdown(
        f'<p class="kg-section-title">🔗 Extracted Triples '
        f'<span style="color:#8892b0;font-weight:400;font-size:0.78rem">'
        f'({len(triples)} found)</span></p>',
        unsafe_allow_html=True,
    )

    cards_html = '<div class="triple-grid">'
    for t in triples:
        cards_html += (
            f'<div class="triple-card">'
            f'<span class="pill pill-subject">{t["subject"]}</span>'
            f'<span class="pill-arrow">→</span>'
            f'<span class="pill pill-relation">{t["relation"]}</span>'
            f'<span class="pill-arrow">→</span>'
            f'<span class="pill pill-object">{t["object"]}</span>'
            f'</div>'
        )
    cards_html += "</div>"
    st.markdown(cards_html, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


# ── Graph section ─────────────────────────────────────────────────────────────

def render_graph_section(triples: list[dict]):
    st.markdown('<div class="kg-section">', unsafe_allow_html=True)
    st.markdown('<p class="kg-section-title">🕸️ Interactive Graph</p>', unsafe_allow_html=True)

    # Legend
    st.markdown(
        '<div style="display:flex;gap:1.5rem;margin-bottom:0.75rem;font-size:0.82rem">'
        '<span><span style="color:#6C63FF">●</span> Subject node</span>'
        '<span><span style="color:#FF6584">●</span> Object node</span>'
        '<span><span style="color:#A0AEC0">──</span> Relation edge</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    html = build_graph_html(triples)
    components.html(html, height=540, scrolling=False)
    st.markdown("</div>", unsafe_allow_html=True)


# ── Learning section ──────────────────────────────────────────────────────────

def render_learning_section(triples: list[dict]):
    # ── Concept explainer ──────────────────────────────────────────────────────
    st.markdown('<div class="kg-section">', unsafe_allow_html=True)
    st.markdown('<p class="kg-section-title">📖 Understanding the Triple</p>', unsafe_allow_html=True)

    # Pull first triple as a concrete example
    eg = triples[0]
    st.markdown(
        f'<p style="color:#8892b0;font-size:0.9rem;margin-bottom:0.75rem">'
        f'Every fact in a knowledge graph is stored as a <b style="color:#e2e8f0">triple</b>: '
        f'three connected pieces of information. Using your first triple as an example:</p>',
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="concept-grid">
          <div class="concept-box concept-subject">
            <div class="concept-icon">🟣</div>
            <div class="concept-label" style="color:#a89bff">Subject</div>
            <div style="font-size:1rem;font-weight:600;color:#ffffff;margin-bottom:0.3rem">
              {eg["subject"]}
            </div>
            <div class="concept-desc">
              The <b>entity</b> the fact is about.
              Think of it as the "who" or "what".
            </div>
          </div>
          <div class="concept-box concept-relation">
            <div class="concept-icon">🔗</div>
            <div class="concept-label" style="color:#CBD5E0">Relation</div>
            <div style="font-size:1rem;font-weight:600;color:#ffffff;margin-bottom:0.3rem">
              {eg["relation"]}
            </div>
            <div class="concept-desc">
              The <b>predicate</b> that links the two entities.
              Think of it as the action or relationship type.
            </div>
          </div>
          <div class="concept-box concept-object">
            <div class="concept-icon">🔴</div>
            <div class="concept-label" style="color:#ffb3c4">Object</div>
            <div style="font-size:1rem;font-weight:600;color:#ffffff;margin-bottom:0.3rem">
              {eg["object"]}
            </div>
            <div class="concept-desc">
              The <b>target entity</b> or value.
              Think of it as the "whom" or "what value".
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Why Knowledge Graphs? ─────────────────────────────────────────────────
    st.markdown('<div class="kg-section">', unsafe_allow_html=True)
    st.markdown('<p class="kg-section-title">💡 Why Knowledge Graphs?</p>', unsafe_allow_html=True)

    st.markdown(
        """
        <div class="why-grid">
          <div class="why-box">
            <div class="why-icon">🔍</div>
            <div class="why-label">Better Search</div>
            <div class="why-desc">
              Google, Bing, and Alexa use KGs to answer questions directly
              instead of returning a list of links.
            </div>
          </div>
          <div class="why-box">
            <div class="why-icon">🤖</div>
            <div class="why-label">AI & NLP</div>
            <div class="why-desc">
              LLMs and chatbots use KGs to ground answers in structured facts,
              reducing hallucinations.
            </div>
          </div>
          <div class="why-box">
            <div class="why-icon">🏥</div>
            <div class="why-label">Healthcare</div>
            <div class="why-desc">
              Drug–disease–gene relationships are stored as triples to speed
              up medical research.
            </div>
          </div>
          <div class="why-box">
            <div class="why-icon">🛒</div>
            <div class="why-label">Recommendations</div>
            <div class="why-desc">
              Amazon and Netflix model product/content relationships in KGs
              to improve personalisation.
            </div>
          </div>
          <div class="why-box">
            <div class="why-icon">🕵️</div>
            <div class="why-label">Fraud Detection</div>
            <div class="why-desc">
              Banks traverse KGs to spot suspicious patterns across
              accounts, transactions, and people.
            </div>
          </div>
          <div class="why-box">
            <div class="why-icon">📚</div>
            <div class="why-label">Education</div>
            <div class="why-desc">
              Adaptive learning platforms map concept dependencies as KGs
              to personalise study paths.
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)


# ── Footer ────────────────────────────────────────────────────────────────────

def render_footer():
    st.markdown(
        """
        <div class="kg-footer">
          Built with Streamlit · Powered by 🤗 Hugging Face flan-t5-base ·
          Visualised with PyVis<br>
          <span style="opacity:0.5">Free &amp; open-source · Deploy on Streamlit Cloud</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
