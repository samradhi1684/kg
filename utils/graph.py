"""
utils/graph.py
Builds an interactive PyVis knowledge graph and returns its HTML string.
"""

from pyvis.network import Network


# ── Colour palette ────────────────────────────────────────────────────────────
SUBJECT_COLOR  = "#6C63FF"   # indigo-violet  → subject nodes
OBJECT_COLOR   = "#FF6584"   # coral-pink     → object nodes
EDGE_COLOR     = "#A0AEC0"   # slate-grey     → relation edges
FONT_COLOR     = "#FFFFFF"   # white text on nodes
BG_COLOR       = "#0F1117"   # matches Streamlit dark background


def build_graph_html(triples: list[dict]) -> str:
    """
    Converts a list of {'subject', 'relation', 'object'} dicts into an
    interactive PyVis graph and returns the rendered HTML as a string.
    """
    net = Network(
        height="520px",
        width="100%",
        bgcolor=BG_COLOR,
        font_color=FONT_COLOR,
        directed=True,
        notebook=False,
    )

    # Disable the default physics panel (cleaner UI)
    net.set_options("""
    {
      "physics": {
        "enabled": true,
        "barnesHut": {
          "gravitationalConstant": -8000,
          "centralGravity": 0.3,
          "springLength": 160,
          "springConstant": 0.04,
          "damping": 0.09
        }
      },
      "interaction": {
        "hover": true,
        "tooltipDelay": 200,
        "navigationButtons": false
      },
      "edges": {
        "smooth": { "type": "curvedCW", "roundness": 0.2 },
        "arrows": { "to": { "enabled": true, "scaleFactor": 0.8 } },
        "font": { "size": 12, "color": "#E2E8F0", "strokeWidth": 0 }
      },
      "nodes": {
        "shape": "dot",
        "size": 22,
        "font": { "size": 14, "bold": true }
      }
    }
    """)

    subjects_seen: set[str] = set()
    objects_seen:  set[str] = set()

    for t in triples:
        s, r, o = t["subject"], t["relation"], t["object"]

        # Add subject node
        if s not in subjects_seen and s not in objects_seen:
            net.add_node(
                s,
                label=s,
                color=SUBJECT_COLOR,
                title=f"<b>Subject:</b> {s}",
                borderWidth=2,
                borderWidthSelected=4,
            )
            subjects_seen.add(s)

        # Add object node
        if o not in objects_seen and o not in subjects_seen:
            net.add_node(
                o,
                label=o,
                color=OBJECT_COLOR,
                title=f"<b>Object:</b> {o}",
                borderWidth=2,
                borderWidthSelected=4,
            )
            objects_seen.add(o)
        elif o in subjects_seen:
            # Node already exists as a subject – keep subject colour
            pass

        # Add directed edge
        net.add_edge(
            s, o,
            label=r,
            color=EDGE_COLOR,
            title=f"<b>Relation:</b> {r}",
            width=2,
        )

    return net.generate_html(notebook=False)
