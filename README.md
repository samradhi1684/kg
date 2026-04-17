# 🧠 Interactive Knowledge Graph Learning Playground

A beginner-friendly web app that converts plain text into an interactive
knowledge graph, powered by **Hugging Face flan-t5-base** and visualised
with **PyVis**.

---

## Features

| Feature | Detail |
|---|---|
| Triple extraction | Hugging Face Inference API (flan-t5-base) |
| Graph visualisation | PyVis – interactive, zoomable, draggable |
| In-memory caching | SHA-256 hash per user session |
| Rate limiting | 10 API calls / 60 seconds per session |
| Retry logic | Exponential back-off, up to 3 attempts |
| Input restriction | 500 character hard cap |
| Learning section | Concept explainer + "Why KGs?" cards |

---

## Quick Start

```bash
git clone <repo>
cd kg_playground
pip install -r requirements.txt

# Add your HF token
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# Then edit secrets.toml and replace hf_YOUR_TOKEN_HERE

streamlit run app.py
```

---

## Deployment – Streamlit Cloud (Free)

1. Push this repo to GitHub (make sure `secrets.toml` is in `.gitignore`)
2. Go to [share.streamlit.io](https://share.streamlit.io) → New app
3. Point to `app.py`
4. In **Secrets**, add:
   ```toml
   HF_API_TOKEN = "hf_..."
   ```
5. Click **Deploy** – done ✅

---

## Getting a Free Hugging Face Token

1. Sign up at [huggingface.co](https://huggingface.co)
2. Go to **Settings → Access Tokens**
3. Create a token with **Read** scope
4. Paste it into your secrets

---

## Project Structure

```
kg_playground/
├── app.py                        ← Streamlit entry point
├── requirements.txt
├── .gitignore
├── .streamlit/
│   ├── config.toml               ← Dark theme config
│   └── secrets.toml.example      ← Token template (DO NOT commit real token)
└── utils/
    ├── __init__.py
    ├── session.py                ← Session state, rate limiting
    ├── extractor.py              ← HF API, caching, retry, parsing
    ├── graph.py                  ← PyVis graph builder
    └── ui.py                     ← All Streamlit rendering
```

---

## Tech Stack

- **Frontend + Backend**: Streamlit
- **LLM API**: Hugging Face Inference (flan-t5-base, free tier)
- **Graph**: PyVis
- **Language**: Python only
- **Deployment**: Streamlit Cloud (free)
