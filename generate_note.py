"""
generate_note.py — Phase 4: Generate the weekly one-page pulse note using Groq LLM.
Output: a scannable ≤250-word Markdown note.
"""

import json
import os
from datetime import datetime

import config
from extract_themes import _llm  # _llm(system, user, json_mode=False)


def generate(theme_data: dict) -> str:
    """Generate the weekly pulse note from themed review data."""
    print("\n📝 PHASE 4 — Generating Weekly Pulse Note")

    themes = theme_data["themes"]
    grouped = theme_data["grouped_reviews"]

    # Build context for LLM — send theme names + sampled reviews
    context_parts = []
    for theme in themes:
        reviews = grouped.get(theme, [])
        sample = reviews[:10]  # Cap to avoid token overflow
        quotes = "\n".join(f'  - [{r["rating"]}★] "{r["text"][:200]}"' for r in sample)
        context_parts.append(f"### {theme} ({len(reviews)} reviews)\n{quotes}")

    context = "\n\n".join(context_parts)
    week_str = datetime.now().strftime("%B %d, %Y")

    system = f"""You are a product analyst writing a weekly review pulse for the Groww App team.
Write a SCANNABLE one-page note in Markdown with EXACTLY these sections:

# 📊 Groww App — Weekly Review Pulse
**Week of {week_str}** | Reviews analyzed: {{total_count}}

## 🔥 Top Themes
(List the top 3 themes with a one-line description each. Use bullet points.)

## 💬 User Voices
(Pick 3 real, impactful, PII-free user quotes from the reviews. Format as blockquotes with star rating.)

## 🎯 Action Ideas
(3 concrete, prioritized actions the product team should take this week. Numbered list.)

---
*Auto-generated from {len(grouped)} themes across public App Store & Play Store reviews.*

HARD RULES:
- MUST be ≤ {config.MAX_NOTE_WORDS} words total
- NO usernames, emails, or IDs
- Use the actual review quotes provided, do not invent them
- Keep it scannable — short bullets, no walls of text
- Do NOT add any extra sections or commentary"""

    total_count = sum(len(revs) for revs in grouped.values())
    user_prompt = f"Total reviews: {total_count}\n\nThemed review data:\n\n{context}"

    note = _llm(system, user_prompt)

    # Post-check word count
    word_count = len(note.split())
    if word_count > config.MAX_NOTE_WORDS:
        print(f"  ⚠ Note is {word_count} words (limit {config.MAX_NOTE_WORDS}), asking LLM to trim…")
        trim_prompt = (
            f"This note is {word_count} words but must be ≤{config.MAX_NOTE_WORDS} words. "
            "Trim it while keeping all 3 sections intact. Return ONLY the trimmed note."
        )
        note = _llm("You are a concise editor.", f"{trim_prompt}\n\n{note}")

    word_count = len(note.split())
    print(f"  ✓ Note generated: {word_count} words")

    # Save
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    with open(config.WEEKLY_NOTE_PATH, "w", encoding="utf-8") as f:
        f.write(note)
    print(f"  💾 Saved → {config.WEEKLY_NOTE_PATH}")

    return note


if __name__ == "__main__":
    with open(config.THEMES_PATH, encoding="utf-8") as f:
        data = json.load(f)
    generate(data)
