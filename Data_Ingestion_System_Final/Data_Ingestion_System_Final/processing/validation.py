import pandas as pd


def build_quality_report(df):
    """Return the core data-quality checks used in the original notebook."""
    return pd.DataFrame(
        {
            "Metric": [
                "Total Reviews",
                "Duplicate Reviews",
                "Missing Content",
                "Missing Ratings",
                "Apps Collected",
            ],
            "Value": [
                len(df),
                int(df["reviewId"].duplicated().sum()),
                int(df["content"].isna().sum()),
                int(df["score"].isna().sum()),
                int(df["app_id"].nunique()),
            ],
        }
    )


def build_monitoring_report(df):
    """Return dataset coverage and completeness indicators."""
    return pd.Series(
        {
            "rows": len(df),
            "apps": int(df["app_id"].nunique()),
            "date_min": df["at"].min(),
            "date_max": df["at"].max(),
            "avg_review_length": round(df["content"].str.len().mean(), 2),
            "missing_reply_content_pct": round(df["replyContent"].isna().mean() * 100, 2),
            "missing_replied_at_pct": round(df["repliedAt"].isna().mean() * 100, 2),
        },
        name="value",
    )


def reviews_by_app(df):
    """Return the number of reviews collected for each app."""
    return df.groupby("app_id").size().rename("review_count")


def rating_distribution(df):
    """Return the distribution of star ratings."""
    return df["score"].value_counts().sort_index().rename("review_count")
