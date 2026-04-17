import streamlit as st

# ── PAGE CONFIG ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Knowledge Graph Visualization",
    page_icon="🧠",
    layout="wide",
)

# ── LOCAL IMPORTS ────────────────────────────────────────────────────────────
from utils.session import init_session
from utils.extractor import extract_triples
from utils.graph import build_graph_html
from utils.ui import (
    inject_css,
    render_triples_section,
    render_graph_section,
    render_learning_section,
)

# ── GLOBAL STYLE (PREMIUM LOOK) ───────────────────────────────────────────────
st.markdown("""
<style>
    .main {
        padding-top: 2rem;
    }

    .hero {
        text-align: center;
        padding: 40px 20px;
    }

    .hero h1 {
        font-size: 42px;
        margin-bottom: 10px;
    }

    .hero p {
        font-size: 18px;
        color: gray;
    }

    .card {
        background-color: #f8f9fa;
        padding: 20px;
        border-radius: 12px;
        margin-top: 20px;
    }

    .stButton button {
        border-radius: 10px;
        background-color: black;
        color: white;
        font-weight: 500;
    }

    textarea {
        border-radius: 10px !important;
    }
</style>
""", unsafe_allow_html=True)


# ── HERO SECTION ──────────────────────────────────────────────────────────────
def render_hero():
    st.markdown("""
    <div class="hero">
        <h1>🧠 Knowledge Graph Visualizer</h1>
        <p>Turn natural language into interactive knowledge graphs</p>
    </div>
    """, unsafe_allow_html=True)


# ── INPUT SECTION ─────────────────────────────────────────────────────────────
def render_input():
    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        text = st.text_area(
            "Enter your text",
            height=150,
            placeholder="e.g. Albert Einstein was born in Germany..."
        )

        submitted = st.button("Generate Graph")

    return text, submitted


# ── MAIN APP ──────────────────────────────────────────────────────────────────
def main():
    inject_css()
    init_session()

    render_hero()

    text, submitted = render_input()

    if submitted:
        text = text.strip()

        if not text:
            st.warning("Please enter some text.")
            return

        if len(text) > 500:
            st.error("Text too long. Keep it under 500 characters.")
            return

        with st.spinner("🔍 Extracting knowledge..."):
            triples, error, from_cache = extract_triples(text)

        if error:
            st.error("⚠️ Something went wrong")
            st.caption(error)

        elif triples:
            if from_cache:
                st.caption("⚡ Served from cache")

            st.markdown("---")

            st.markdown("### 🧩 Extracted Triples")
            render_triples_section(triples)

            st.markdown("---")

            st.markdown("### 🔗 Knowledge Graph")
            render_graph_section(triples)

            st.markdown("---")

            st.markdown("### 💡 How it works")
            render_learning_section(triples)

        else:
            st.warning("No triples extracted. Try clearer sentences.")

    st.markdown("---")
    st.caption("Built by Samradhi 🚀")


if __name__ == "__main__":
    main()