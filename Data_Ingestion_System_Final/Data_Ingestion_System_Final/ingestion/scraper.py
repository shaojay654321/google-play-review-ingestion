import pandas as pd
from google_play_scraper import Sort, reviews


def fetch_reviews(apps, max_reviews=100, lang="en", country="us"):
    """Fetch the newest Google Play reviews for each configured application."""
    frames = []

    for app_id in apps:
        print(f"Collecting reviews for {app_id}")

        continuation_token = None
        collected_reviews = []

        while len(collected_reviews) < max_reviews:
            batch_size = min(200, max_reviews - len(collected_reviews))

            result, continuation_token = reviews(
                app_id,
                continuation_token=continuation_token,
                lang=lang,
                country=country,
                sort=Sort.NEWEST,
                count=batch_size,
            )

            if not result:
                break

            collected_reviews.extend(result)
            print(f"Collected {len(collected_reviews)} reviews")

            if continuation_token is None:
                break

        app_df = pd.DataFrame(collected_reviews[:max_reviews])
        app_df["app_id"] = app_id
        frames.append(app_df)

    if not frames:
        return pd.DataFrame()

    return pd.concat(frames, ignore_index=True)
