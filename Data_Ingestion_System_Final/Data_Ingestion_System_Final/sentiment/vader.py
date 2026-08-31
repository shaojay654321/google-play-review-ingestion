import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

_analyzer = SentimentIntensityAnalyzer()
_LABELS = ["negative", "neutral", "positive"]


def rating_to_sentiment(score):
    """Convert a 1-5 star rating into a three-class sentiment label."""
    if score <= 2:
        return "negative"
    if score == 3:
        return "neutral"
    return "positive"


def get_vader_sentiment(text):
    """Return the VADER sentiment label and compound score for a text string."""
    compound = _analyzer.polarity_scores(str(text))["compound"]

    if compound >= 0.05:
        label = "positive"
    elif compound <= -0.05:
        label = "negative"
    else:
        label = "neutral"

    return label, compound


def add_sentiment_columns(df):
    """Add rating-based and VADER sentiment fields to a review DataFrame."""
    enriched = df.copy()
    enriched["rating_sentiment"] = enriched["score"].apply(rating_to_sentiment)
    enriched[["vader_label", "vader_score"]] = (
        enriched["content"].apply(get_vader_sentiment).apply(pd.Series)
    )
    return enriched


def evaluate_vader(df):
    """Evaluate VADER labels against rating-based sentiment labels."""
    agreement = (df["vader_label"] == df["rating_sentiment"]).mean()

    matrix = confusion_matrix(
        df["rating_sentiment"],
        df["vader_label"],
        labels=_LABELS,
    )

    matrix_df = pd.DataFrame(
        matrix,
        index=[f"Actual {label}" for label in _LABELS],
        columns=[f"Predicted {label}" for label in _LABELS],
    )

    report = classification_report(
        df["rating_sentiment"],
        df["vader_label"],
        labels=_LABELS,
        zero_division=0,
    )

    return agreement, matrix_df, report
