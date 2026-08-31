from config import APPS, COUNTRY, DB_PATH, LANG, MAX_REVIEWS
from database.sqlite import (
    build_database_tables,
    load_tables,
    run_verification_queries,
    validate_references,
)
from ingestion.scraper import fetch_reviews
from processing.cleaning import clean_reviews
from processing.validation import (
    build_monitoring_report,
    build_quality_report,
    rating_distribution,
    reviews_by_app,
)
from sentiment.vader import add_sentiment_columns, evaluate_vader


def main():
    raw_df = fetch_reviews(
        APPS,
        max_reviews=MAX_REVIEWS,
        lang=LANG,
        country=COUNTRY,
    )

    if raw_df.empty:
        print("No reviews were collected. The pipeline will stop.")
        return

    clean_df = clean_reviews(raw_df)

    print("\nQuality report:")
    print(build_quality_report(clean_df))

    print("\nMonitoring report:")
    print(build_monitoring_report(clean_df))

    print("\nReviews by app:")
    print(reviews_by_app(clean_df))

    print("\nRating distribution:")
    print(rating_distribution(clean_df))

    enriched_df = add_sentiment_columns(clean_df)
    agreement, confusion_matrix_df, classification_report_text = evaluate_vader(enriched_df)

    print(f"\nVADER/rating agreement: {agreement:.4f}")
    print("\nVADER confusion matrix:")
    print(confusion_matrix_df)
    print("\nVADER classification report:")
    print(classification_report_text)

    apps_df, users_df, reviews_df, sentiments_df = build_database_tables(
        enriched_df,
        APPS,
    )

    print("\nReference checks:")
    for check, result in validate_references(
        apps_df,
        users_df,
        reviews_df,
        sentiments_df,
    ).items():
        print(f"{check}: {result}")

    load_tables(
        DB_PATH,
        apps_df,
        users_df,
        reviews_df,
        sentiments_df,
    )

    print(f"\nLoaded {len(reviews_df)} reviews into {DB_PATH}")

    verification_metrics, sample_join = run_verification_queries(DB_PATH)

    print("\nDatabase verification:")
    for metric, value in verification_metrics.items():
        print(f"{metric}: {value}")

    print("\nSample joined records:")
    print(sample_join)


if __name__ == "__main__":
    main()
