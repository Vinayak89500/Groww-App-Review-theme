"""
pipeline.py — Orchestrator: runs all phases end-to-end.

Usage:
    python pipeline.py
"""

import sys
import time


def run():
    start = time.time()
    print("=" * 60)
    print("  GROWW APP — WEEKLY REVIEW PULSE PIPELINE")
    print("=" * 60)

    # ── Phase 1: Fetch reviews ───────────────────────────────
    from fetch_reviews import fetch_all
    reviews = fetch_all()
    if not reviews:
        print("\n❌ No reviews fetched. Check network / app IDs.")
        sys.exit(1)

    # ── Phase 2: Strip PII ───────────────────────────────────
    from strip_pii import strip_all
    clean = strip_all(reviews)

    # ── Phase 3: Extract themes (Groq LLM) ───────────────────
    from extract_themes import extract_and_group
    theme_data = extract_and_group(clean)

    # ── Phase 4: Generate weekly note ────────────────────────
    from generate_note import generate
    note = generate(theme_data)

    # ── Phase 5: Draft email ─────────────────────────────────
    from draft_email import draft
    eml_path = draft(note)

    elapsed = time.time() - start
    print("\n" + "=" * 60)
    print("  ✅ PIPELINE COMPLETE")
    print(f"  ⏱  {elapsed:.1f}s")
    print("=" * 60)
    print(f"\n  📄 Weekly note : output/weekly_pulse.md")
    print(f"  📧 Email draft : output/weekly_pulse.eml")
    print(f"  📊 Raw reviews : data/reviews_raw.json")
    print(f"  📋 Reviews CSV : data/reviews_sample.csv")
    print(f"  🧠 Themes JSON : output/themes.json\n")


if __name__ == "__main__":
    run()
