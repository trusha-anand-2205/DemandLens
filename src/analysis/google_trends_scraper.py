import os
import time
import pandas as pd
from pytrends.request import TrendReq


def fetch_google_trends(keywords, timeframe="today 12-m", geo="IN"):
    """
    keywords: list (max 5 per request)
    timeframe: "today 12-m" or "today 5-y"
    geo: "IN" for India, "" for worldwide
    """

    pytrends = TrendReq(hl="en-US", tz=330)

    pytrends.build_payload(
        kw_list=keywords,
        timeframe=timeframe,
        geo=geo
    )

    df = pytrends.interest_over_time()

    if df.empty:
        return df

    if "isPartial" in df.columns:
        df = df.drop(columns=["isPartial"])

    df = df.reset_index()
    return df


def run_google_trends_scraper():
    os.makedirs("data/raw/google_trends", exist_ok=True)

    # Skills list (IMPORTANT: Keep simple keywords)
    skills = [
        "Python", "SQL", "Power BI", "Tableau",
        "Machine Learning", "Deep Learning",
        "MLOps", "Databricks", "Snowflake",
        "Airflow", "dbt",
        "AWS", "Azure", "Google Cloud",
        "Docker", "Kubernetes"
    ]

    chunks = [skills[i:i+5] for i in range(0, len(skills), 5)]
    all_chunks = []

    for idx, chunk in enumerate(chunks, start=1):
        print(f"Fetching Google Trends chunk {idx}/{len(chunks)}: {chunk}")

        df = fetch_google_trends(
            keywords=chunk,
            timeframe="today 12-m",
            geo="IN"
        )

        if not df.empty:
            all_chunks.append(df)

        # IMPORTANT: Prevent 429 Too Many Requests
        time.sleep(8)

    if not all_chunks:
        print("No Google Trends data returned.")
        return

    # Merge by date
    final = all_chunks[0]
    for extra in all_chunks[1:]:
        final = final.merge(extra, on="date", how="outer")

    final.to_csv("data/raw/google_trends/google_trends_raw.csv", index=False)
    print("Saved: data/raw/google_trends/google_trends_raw.csv")


if __name__ == "__main__":
    run_google_trends_scraper()
