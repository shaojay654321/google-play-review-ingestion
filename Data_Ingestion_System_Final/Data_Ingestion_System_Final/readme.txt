Data Ingestion System - Phase I

Project Overview
This project implements a modular data ingestion pipeline for public Google Play reviews. The pipeline collects review data, cleans and validates it, performs VADER sentiment analysis, converts the data into normalized relational tables, stores the tables in SQLite, and runs database verification checks.

Project Structure
config.py
    Stores application IDs, review limits, language, country, and database path settings.

main.py
    Entry point that executes the complete pipeline by calling the other modules.

ingestion/
    scraper.py
        Collects Google Play review data with pagination support.

processing/
    cleaning.py
        Removes duplicates and invalid records and standardizes text, ratings, and timestamps.

    validation.py
        Produces data-quality, completeness, coverage, and distribution checks.

sentiment/
    vader.py
        Adds rating-based sentiment and VADER sentiment, then evaluates VADER against rating labels.

database/
    sqlite.py
        Creates normalized tables, validates references, loads data into SQLite, and runs verification queries.

data/
    review_db.db
        SQLite database containing the final structured data.

Pipeline
Google Play -> ingestion -> cleaning -> validation -> sentiment -> relational tables -> SQLite -> verification

How to Run
1. Install the required Python packages:
   pip install pandas google-play-scraper vaderSentiment scikit-learn

2. Open a terminal in the project root directory.

3. Run:
   python main.py

Output
The pipeline prints data-quality checks, monitoring statistics, VADER evaluation results, reference checks, and database verification metrics. The final database is written to data/review_db.db.
