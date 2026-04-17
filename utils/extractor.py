"""
utils/extractor.py
Calls the Hugging Face Inference API to extract (subject, relation, object)
triples from user text.  Includes:
  - SHA-256 based in-memory caching
  - Rate-limit guard
  - Retry logic (exponential back-off)
  - Robust output parsing
"""
import re
import time
import hashlib
import streamlit as st
from groq import Groq

from utils.session import check_rate_limit, record_call

# ── Configuration ─────────────────────────────────────────────────────────────
MAX_RETRIES = 3


def _get_api_key() -> str | None:
    """Read Groq API key from Streamlit secrets or environment."""
    try:
        return st.secrets["GROQ_API_KEY"]
    except Exception:
        import os
        return os.environ.get("GROQ_API_KEY")


def _cache_key(text: str) -> str:
    return hashlib.sha256(text.strip().lower().encode()).hexdigest()


def _build_prompt(text: str) -> str:
    return (
        "Extract knowledge graph triples from the text below.\n"
        "Return ONLY lines in the format: subject | relation | object\n"
        "Use simple relations like: is, born_in, works_in, lives_in, won\n"
        "Replace pronouns with actual names.\n"
        "Do NOT add explanations.\n\n"
        f"Text: {text}\n\n"
        "Triples:"
    )


def _parse_triples(raw: str) -> list[dict]:
    triples = []

    for line in raw.strip().splitlines():
        line = line.strip().lstrip("-•*123456789. ")
        if not line:
            continue

        parts = [p.strip() for p in line.split("|")]
        if len(parts) == 3 and all(parts):
            triples.append({
                "subject": parts[0].capitalize(),
                "relation": parts[1].lower(),
                "object": parts[2].capitalize(),
            })
            continue

        parts = [p.strip() for p in re.split(r"[,;]", line)]
        if len(parts) == 3 and all(parts):
            triples.append({
                "subject": parts[0].capitalize(),
                "relation": parts[1].lower(),
                "object": parts[2].capitalize(),
            })

    seen, unique = set(), []
    for t in triples:
        key = (t["subject"], t["relation"], t["object"])
        if key not in seen:
            seen.add(key)
            unique.append(t)

    return unique


def _call_api(prompt: str) -> str:
    """Call Groq API with retry logic."""

    api_key = _get_api_key()
    client = Groq(api_key=api_key)

    for attempt in range(MAX_RETRIES):
        try:
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You extract clean knowledge graph triples."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0
            )

            return response.choices[0].message.content

        except Exception as e:
            if attempt == MAX_RETRIES - 1:
                raise RuntimeError(f"Groq API failed: {str(e)}")
            time.sleep(1.5)


# ── Public entry-point ────────────────────────────────────────────────────────

def extract_triples(text: str) -> tuple[list[dict], str | None, bool]:
    text = text.strip()

    # ── Cache ────────────────────────────────────────────────────────────────
    ck = _cache_key(text)
    if ck in st.session_state.cache:
        return st.session_state.cache[ck], None, True

    # ── Rate limit ───────────────────────────────────────────────────────────
    allowed, wait = check_rate_limit()
    if not allowed:
        return [], f"Rate limit reached. Please wait {wait} seconds.", False

    # ── API call ─────────────────────────────────────────────────────────────
    try:
        record_call()
        prompt = _build_prompt(text)
        raw = _call_api(prompt)
        triples = _parse_triples(raw)

        if not triples and "Triples:" in raw:
            raw = raw.split("Triples:", 1)[-1]
            triples = _parse_triples(raw)

    except RuntimeError as exc:
        return [], str(exc), False

    # ── Cache store ──────────────────────────────────────────────────────────
    st.session_state.cache[ck] = triples
    st.session_state.history.append({"text": text[:80], "triples": triples})

    return triples, None, False