from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

APPS = {
    "com.ubercab.eats": "Uber Eats",
    "com.ss.android.ugc.trill": "TikTok",
    "com.instagram.android": "Instagram",
}

MAX_REVIEWS = 100
LANG = "en"
COUNTRY = "us"
DB_PATH = BASE_DIR / "data" / "review_db.db"
