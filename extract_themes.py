"""
extract_themes.py — Phase 3: Use Groq LLM to generate themes and group reviews.
"""

import json
import os
from groq import Groq

import config

client = None


def _get_client() -> Groq:
    global client
    if client is None:
        if not config.GROQ_API_KEY:
            raise RuntimeError("GROQ_API_KEY not set. Copy .env.example → .env and add your key.")
        client = Groq(api_key=config.GROQ_API_KEY)
    return client


def _llm(system: str, user: str, json_mode: bool = False) -> str:
    """Single Groq chat completion call."""
    kwargs = dict(
        model=config.GROQ_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=config.GROQ_TEMPERATURE,
        max_tokens=config.GROQ_MAX_TOKENS,
    )
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
    resp = _get_client().chat.completions.create(**kwargs)
    return resp.choices[0].message.content.strip()


def _build_review_block(reviews: list[dict], max_chars: int = 12000) -> str:
    """Concatenate review texts into a single block, capped to fit context."""
    lines = []
    total = 0
    for r in reviews:
        line = f"[{r['rating']}★] {r['text']}"
        if total + len(line) > max_chars:
            break
        lines.append(line)
        total += len(line)
    return "\n".join(lines)


def _parse_json_safe(raw: str):
    """Parse JSON from LLM output, stripping markdown fences if present."""
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
    return json.loads(raw)


# ── Step 1: Generate themes ──────────────────────────────
def generate_themes(reviews: list[dict]) -> list[str]:
    """Ask LLM to identify 3-5 recurring themes."""
    block = _build_review_block(reviews)
    system = (
        "You are an expert product analyst. Analyze mobile app reviews and identify "
        f"the {config.MIN_THEMES}–{config.MAX_THEMES} most important recurring themes. "
        'Return a JSON object with a "themes" key containing an array of short theme names. '
        'Example: {"themes": ["App Crashes", "Slow Withdrawals", "Great UI"]}'
    )
    raw = _llm(system, f"Here are recent Groww app reviews:\n\n{block}", json_mode=True)
    parsed = _parse_json_safe(raw)

    # Handle both {"themes": [...]} and bare [...]
    if isinstance(parsed, dict) and "themes" in parsed:
        themes = parsed["themes"]
    elif isinstance(parsed, list):
        themes = parsed
    else:
        raise ValueError(f"Unexpected LLM response format: {raw[:200]}")

    # Enforce 3-5 themes
    themes = themes[:config.MAX_THEMES]
    if len(themes) < config.MIN_THEMES:
        raise ValueError(f"Only got {len(themes)} themes, need at least {config.MIN_THEMES}")

    return themes


# ── Step 2: Group reviews under themes ────────────────────
def group_reviews(reviews: list[dict], themes: list[str]) -> dict:
    """Ask LLM to classify each review into a theme."""
    block = _build_review_block(reviews)
    themes_str = ", ".join(f'"{t}"' for t in themes)

    system = (
        "You are a review classifier. For each review below, assign it to the single "
        f"best-matching theme from this list: [{themes_str}]. "
        'Return a JSON object with a "mappings" key containing an array of objects, '
        'each with "index" (0-based review index) and "theme" keys. '
        'Example: {"mappings": [{"index": 0, "theme": "App Crashes"}]}'
    )
    raw = _llm(system, f"Reviews:\n\n{block}", json_mode=True)
    parsed = _parse_json_safe(raw)

    # Handle both {"mappings": [...]} and bare [...]
    if isinstance(parsed, dict) and "mappings" in parsed:
        mappings = parsed["mappings"]
    elif isinstance(parsed, list):
        mappings = parsed
    else:
        mappings = []

    grouped = {t: [] for t in themes}
    review_count = min(len(reviews), len(block.split("\n")))  # Reviews used in block
    for m in mappings:
        theme = m.get("theme", "")
        idx = m.get("index", -1)
        if theme in grouped and 0 <= idx < len(reviews):
            grouped[theme].append(reviews[idx])

    return grouped


def extract_and_group(reviews: list[dict]) -> dict:
    """Full Phase 3: generate themes + group reviews. Returns result dict."""
    print("\n🧠 PHASE 3 — Extracting Themes (Groq LLM)")

    themes = generate_themes(reviews)
    print(f"  ✓ Themes: {themes}")

    grouped = group_reviews(reviews, themes)
    for t, revs in grouped.items():
        print(f"    • {t}: {len(revs)} reviews")

    result = {"themes": themes, "grouped_reviews": {t: revs for t, revs in grouped.items()}}

    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    with open(config.THEMES_PATH, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"  💾 Saved themes → {config.THEMES_PATH}")

    return result


if __name__ == "__main__":
    with open(config.REVIEWS_CLEAN_PATH, encoding="utf-8") as f:
        clean = json.load(f)
    extract_and_group(clean)
