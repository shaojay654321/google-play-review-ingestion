import re

import pandas as pd


def clean_review_text(text):
    """Normalize whitespace in review text."""
    text = str(text)
    text = text.replace("\n", " ")
    text = text.replace("\t", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def clean_reviews(df):
    """Clean duplicate, missing, malformed, and non-standard review fields."""
    cleaned = df.copy()

    initial_rows = len(cleaned)
    cleaned = cleaned.drop_duplicates(subset="reviewId")
    print(f"Removed {initial_rows - len(cleaned)} duplicate reviews.")

    cleaned = cleaned.dropna(subset=["content"])
    cleaned = cleaned[cleaned["content"].astype(str).str.strip() != ""]

    cleaned["at"] = pd.to_datetime(cleaned["at"], errors="coerce")
    cleaned = cleaned.dropna(subset=["at"])
    cleaned["repliedAt"] = pd.to_datetime(cleaned["repliedAt"], errors="coerce")

    cleaned["score"] = pd.to_numeric(cleaned["score"], errors="coerce")
    cleaned = cleaned[cleaned["score"].between(1, 5)]
    cleaned["score"] = cleaned["score"].astype(int)

    cleaned["content"] = cleaned["content"].apply(clean_review_text)

    return cleaned.reset_index(drop=True)
