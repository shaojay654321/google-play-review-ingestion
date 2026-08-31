import sqlite3

import pandas as pd


def build_database_tables(df, app_names):
    """Transform the enriched review DataFrame into normalized relational tables."""
    apps_df = pd.DataFrame(
        [
            {"app_id": app_id, "app_name": app_name, "source": "google_play"}
            for app_id, app_name in app_names.items()
        ]
    )

    users_df = df[["userName"]].drop_duplicates().reset_index(drop=True)
    users_df["user_id"] = range(1, len(users_df) + 1)
    users_df = users_df.rename(columns={"userName": "user_name"})[
        ["user_id", "user_name"]
    ]

    working_df = df.merge(
        users_df,
        left_on="userName",
        right_on="user_name",
        how="left",
    )

    reviews_df = working_df[
        [
            "reviewId",
            "content",
            "score",
            "thumbsUpCount",
            "reviewCreatedVersion",
            "at",
            "replyContent",
            "repliedAt",
            "appVersion",
            "app_id",
            "user_id",
        ]
    ].copy()

    reviews_df = reviews_df.rename(
        columns={
            "reviewId": "review_id",
            "thumbsUpCount": "thumbs_up_count",
            "reviewCreatedVersion": "review_created_version",
            "at": "review_date",
            "replyContent": "reply_content",
            "repliedAt": "replied_at",
            "appVersion": "app_version",
        }
    )

    sentiments_df = working_df[
        ["reviewId", "vader_label", "vader_score"]
    ].copy()
    sentiments_df["model_name"] = "vader"
    sentiments_df = sentiments_df.rename(
        columns={
            "reviewId": "review_id",
            "vader_label": "label",
            "vader_score": "score",
        }
    )

    return apps_df, users_df, reviews_df, sentiments_df


def validate_references(apps_df, users_df, reviews_df, sentiments_df):
    """Check that review foreign-key style references point to valid records."""
    return {
        "valid_app_references": bool(reviews_df["app_id"].isin(apps_df["app_id"]).all()),
        "valid_user_references": bool(reviews_df["user_id"].isin(users_df["user_id"]).all()),
        "valid_sentiment_references": bool(
            reviews_df["review_id"].isin(sentiments_df["review_id"]).all()
        ),
    }


def load_tables(path, apps_df, users_df, reviews_df, sentiments_df):
    """Write all normalized tables to SQLite."""
    path.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(path) as connection:
        apps_df.to_sql("apps", connection, if_exists="replace", index=False)
        users_df.to_sql("users", connection, if_exists="replace", index=False)
        reviews_df.to_sql("reviews", connection, if_exists="replace", index=False)
        sentiments_df.to_sql("sentiments", connection, if_exists="replace", index=False)


def run_verification_queries(path):
    """Run database-level health checks and return a sample joined result."""
    queries = {
        "apps": "SELECT COUNT(*) FROM apps",
        "users": "SELECT COUNT(*) FROM users",
        "reviews": "SELECT COUNT(*) FROM reviews",
        "sentiments": "SELECT COUNT(*) FROM sentiments",
        "unique_reviews": "SELECT COUNT(DISTINCT review_id) FROM reviews",
        "invalid_ratings": "SELECT COUNT(*) FROM reviews WHERE score NOT BETWEEN 1 AND 5",
        "orphan_app_refs": """
            SELECT COUNT(*)
            FROM reviews r
            LEFT JOIN apps a ON r.app_id = a.app_id
            WHERE a.app_id IS NULL
        """,
        "orphan_user_refs": """
            SELECT COUNT(*)
            FROM reviews r
            LEFT JOIN users u ON r.user_id = u.user_id
            WHERE u.user_id IS NULL
        """,
    }

    metrics = {}

    with sqlite3.connect(path) as connection:
        for metric, query in queries.items():
            metrics[metric] = pd.read_sql_query(query, connection).iloc[0, 0]

        sample_join = pd.read_sql_query(
            """
            SELECT r.review_id,
                   a.app_name,
                   u.user_name,
                   r.score,
                   s.label AS vader_label,
                   s.score AS vader_score
            FROM reviews r
            JOIN apps a ON r.app_id = a.app_id
            JOIN users u ON r.user_id = u.user_id
            LEFT JOIN sentiments s ON r.review_id = s.review_id
            LIMIT 10
            """,
            connection,
        )

    return metrics, sample_join
