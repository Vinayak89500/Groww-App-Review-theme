"""
fetch_reviews.py — Phase 1: Pull Groww app reviews from Play Store & App Store.
Public APIs only, no login required.
"""

import json
import os
from datetime import datetime, timedelta
from google_play_scraper import Sort, reviews as gp_reviews
from app_store_scraper import AppStore

import config


def _cutoff_date():
    """Reviews older than this are excluded."""
    return datetime.now() - timedelta(weeks=config.REVIEW_WEEKS)


def fetch_play_store(max_count: int = config.MAX_REVIEWS_PER_SOURCE) -> list[dict]:
    """Fetch recent reviews from Google Play Store."""
    print(f"  ↳ Fetching Play Store reviews for {config.PLAY_STORE_APP_ID}…")
    cutoff = _cutoff_date()
    all_reviews = []
    continuation_token = None
    batch_size = min(200, max_count)

    while len(all_reviews) < max_count:
        result, continuation_token = gp_reviews(
            config.PLAY_STORE_APP_ID,
            lang="en",
            country="in",
            sort=Sort.NEWEST,
            count=batch_size,
            continuation_token=continuation_token,
        )
        if not result:
            break

        for r in result:
            review_date = r.get("at")
            if isinstance(review_date, datetime) and review_date < cutoff:
                continue
            all_reviews.append({
                "rating": r.get("score"),
                "title": "",                          # Play Store reviews rarely have titles
                "text": (r.get("content") or "").strip(),
                "date": review_date.isoformat() if isinstance(review_date, datetime) else str(review_date),
                "source": "Google Play",
            })

        if continuation_token is None:
            break

    print(f"    ✓ Got {len(all_reviews)} Play Store reviews")
    return all_reviews[:max_count]


def fetch_app_store(max_count: int = config.MAX_REVIEWS_PER_SOURCE) -> list[dict]:
    """Fetch recent reviews from Apple App Store."""
    print(f"  ↳ Fetching App Store reviews for {config.APP_STORE_APP_NAME}…")
    cutoff = _cutoff_date()

    try:
        app = AppStore(
            country=config.APP_STORE_COUNTRY,
            app_name=config.APP_STORE_APP_NAME,
            app_id=config.APP_STORE_APP_ID,
        )
        app.review(how_many=max_count)
        raw = app.reviews
    except Exception as e:
        print(f"    ⚠ App Store fetch failed: {e}")
        print(f"    ↳ Continuing with Play Store reviews only")
        return []

    all_reviews = []
    for r in raw:
        review_date = r.get("date")
        if isinstance(review_date, datetime) and review_date < cutoff:
            continue
        all_reviews.append({
            "rating": r.get("rating"),
            "title": (r.get("title") or "").strip(),
            "text": (r.get("review") or "").strip(),
            "date": review_date.isoformat() if isinstance(review_date, datetime) else str(review_date),
            "source": "App Store",
        })

    print(f"    ✓ Got {len(all_reviews)} App Store reviews")
    return all_reviews[:max_count]


def fetch_all() -> list[dict]:
    """Fetch from both stores, merge, sort by date desc, and save."""
    print("\n📥 PHASE 1 — Fetching Reviews")
    os.makedirs(config.DATA_DIR, exist_ok=True)

    play = fetch_play_store()
    appstore = fetch_app_store()
    combined = play + appstore

    # Sort newest first
    combined.sort(key=lambda r: r.get("date", ""), reverse=True)

    # Remove empty-text reviews
    combined = [r for r in combined if r.get("text")]

    # Save raw JSON
    with open(config.REVIEWS_RAW_PATH, "w", encoding="utf-8") as f:
        json.dump(combined, f, indent=2, ensure_ascii=False)
    print(f"  💾 Saved {len(combined)} reviews → {config.REVIEWS_RAW_PATH}")

    # Save sample CSV
    _save_csv(combined)

    return combined


def _save_csv(reviews: list[dict]):
    """Save a redacted CSV sample for deliverables."""
    import csv
    with open(config.REVIEWS_CSV_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["rating", "title", "text", "date", "source"])
        writer.writeheader()
        writer.writerows(reviews)
    print(f"  💾 Saved CSV → {config.REVIEWS_CSV_PATH}")


if __name__ == "__main__":
    fetch_all()
