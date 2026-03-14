"""
config.py — Central configuration for the Groww Review Pulse pipeline.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ── App identifiers ──────────────────────────────────────
PLAY_STORE_APP_ID = "com.nextbillion.groww"
APP_STORE_APP_ID = 1404871703
APP_STORE_APP_NAME = "groww-mutual-fund-stocks"
APP_STORE_COUNTRY = "in"

# ── Review window ────────────────────────────────────────
REVIEW_WEEKS = 10            # Fetch reviews from the last N weeks (8-12)
MAX_REVIEWS_PER_SOURCE = 300 # Cap per store to stay reasonable

# ── Theme constraints ────────────────────────────────────
MIN_THEMES = 3
MAX_THEMES = 5

# ── Note constraints ─────────────────────────────────────
MAX_NOTE_WORDS = 250
NUM_QUOTES = 3
NUM_ACTION_IDEAS = 3

# ── Groq LLM ─────────────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = "llama-3.3-70b-versatile"
GROQ_TEMPERATURE = 0.3       # Low temp for consistent outputs
GROQ_MAX_TOKENS = 2048

# ── Paths ─────────────────────────────────────────────────
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")
REVIEWS_RAW_PATH = os.path.join(DATA_DIR, "reviews_raw.json")
REVIEWS_CLEAN_PATH = os.path.join(DATA_DIR, "reviews_clean.json")
REVIEWS_CSV_PATH = os.path.join(DATA_DIR, "reviews_sample.csv")
THEMES_PATH = os.path.join(OUTPUT_DIR, "themes.json")
WEEKLY_NOTE_PATH = os.path.join(OUTPUT_DIR, "weekly_pulse.md")
EMAIL_PATH = os.path.join(OUTPUT_DIR, "weekly_pulse.eml")

# ── Email defaults ────────────────────────────────────────
EMAIL_FROM = os.getenv("SMTP_USER", "review-pulse@groww.in")
EMAIL_TO = os.getenv("EMAIL_TO", os.getenv("SMTP_USER", "review-pulse@groww.in"))
EMAIL_SUBJECT_TPL = "📊 Groww App — Weekly Review Pulse (Week of {week})"
