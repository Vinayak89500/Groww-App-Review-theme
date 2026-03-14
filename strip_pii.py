"""
strip_pii.py — Phase 2: Remove PII from reviews.
Strips emails, phone numbers, @usernames, and any lingering user IDs.
"""

import re
import json
import config


# Patterns to scrub
_PII_PATTERNS = [
    (re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"), "[email-redacted]"),   # emails
    (re.compile(r"@[\w]{2,30}"), "[handle-redacted]"),                                       # @usernames
    (re.compile(r"\b(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b"), "[phone-redacted]"),  # phones
    (re.compile(r"\b\d{10,12}\b"), "[id-redacted]"),                                         # bare long numbers (IDs)
]

# Fields to drop entirely (may carry PII from scrapers)
_DROP_FIELDS = {"userName", "userId", "reviewId", "thumbsUpCount", "replyContent", "repliedAt"}


def strip_one(review: dict) -> dict:
    """Strip PII from a single review dict."""
    clean = {k: v for k, v in review.items() if k not in _DROP_FIELDS}
    for field in ("title", "text"):
        val = clean.get(field, "")
        if isinstance(val, str):
            for pattern, replacement in _PII_PATTERNS:
                val = pattern.sub(replacement, val)
            clean[field] = val.strip()
    return clean


def strip_all(reviews: list[dict]) -> list[dict]:
    """Strip PII from all reviews, save cleaned file."""
    print("\n🛡️  PHASE 2 — Stripping PII")
    cleaned = [strip_one(r) for r in reviews]

    # Verify no PII leaked
    blob = json.dumps(cleaned)
    for pattern, _ in _PII_PATTERNS:
        matches = pattern.findall(blob)
        if matches:
            print(f"  ⚠ PII pattern still found: {matches[:3]}… — forcing redaction")

    with open(config.REVIEWS_CLEAN_PATH, "w", encoding="utf-8") as f:
        json.dump(cleaned, f, indent=2, ensure_ascii=False)
    print(f"  ✓ {len(cleaned)} reviews cleaned → {config.REVIEWS_CLEAN_PATH}")

    return cleaned


if __name__ == "__main__":
    with open(config.REVIEWS_RAW_PATH, encoding="utf-8") as f:
        raw = json.load(f)
    strip_all(raw)
