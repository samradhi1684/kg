"""
Interactive Knowledge Graph Learning Playground
Main Streamlit application entry point
"""

import streamlit as st

# ── Page config must be first Streamlit call ──────────────────────────────────
st.set_page_config(
    page_title="Knowledge Graph Playground",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Local imports ─────────────────────────────────────────────────────────────
from utils.session import init_session
from utils.extractor import extract_triples
from utils.graph import build_graph_html
from utils.ui import (
    inject_css,
    render_header,
    render_input_section,
    render_triples_section,
    render_graph_section,
    render_learning_section,
    render_footer,
)


def main():
    inject_css()
    init_session()
    render_header()

    text, submitted = render_input_section()

    if submitted and text:
        with st.spinner("🔍 Extracting knowledge from your text…"):
            triples, error, from_cache = extract_triples(text)

        if error:
            st.error(f"⚠️ {error}")
        elif triples:
            if from_cache:
                st.caption("⚡ Served from cache")

            render_triples_section(triples)
            render_graph_section(triples)
            render_learning_section(triples)
        else:
            st.warning("No triples could be extracted. Try a more descriptive sentence.")

    render_footer()


if __name__ == "__main__":
    main()
