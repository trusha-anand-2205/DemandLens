import os
import pandas as pd

from coursera_scraper import scrape_coursera
from edx_scraper import scrape_edx
from github_trending_scraper import scrape_github_trending


def main():
    # --------------------
    # Create folders
    # --------------------
    os.makedirs("data/raw/coursera", exist_ok=True)
    os.makedirs("data/raw/edx", exist_ok=True)
    os.makedirs("data/raw/github", exist_ok=True)

    # --------------------
    # Queries (IMPORTANT)
    # --------------------
    # If you scrape only "data science", dataset becomes too small.
    queries = [
        "data science",
        "data analyst",
        "machine learning",
        "python",
        "sql",
        "power bi",
        "tableau",
        "deep learning",
        "nlp",
        "data engineering"
    ]

    # --------------------
    # Coursera
    # --------------------
    print("\nScraping Coursera...")
    coursera_all = []

    for q in queries:
        print(f"  -> Coursera query: {q}")
        df = scrape_coursera(q, pages=2)
        df["category"] = q  # enforce category
        coursera_all.append(df)

    coursera_df = pd.concat(coursera_all, ignore_index=True)

    # remove duplicates (same course appears for multiple queries)
    coursera_df = coursera_df.drop_duplicates(subset=["platform", "course_title", "url"])

    coursera_df.to_csv("data/raw/coursera/coursera_raw.csv", index=False)
    print("Coursera rows:", len(coursera_df))

    # --------------------
    # edX
    # --------------------
    print("\nScraping edX...")
    edx_all = []

    for q in queries:
        print(f"  -> edX query: {q}")
        df = scrape_edx(q, pages=2)
        df["category"] = q
        edx_all.append(df)

    edx_df = pd.concat(edx_all, ignore_index=True)
    edx_df = edx_df.drop_duplicates(subset=["platform", "course_title", "url"])

    edx_df.to_csv("data/raw/edx/edx_raw.csv", index=False)
    print("edX rows:", len(edx_df))

    # --------------------
    # GitHub Trending
    # --------------------
    # GitHub is not a course platform, but you can keep it as a "demand signal".
    # IMPORTANT: In later analysis, do NOT mix it into course platform comparison.
    print("\nScraping GitHub Trending...")

    github_languages = ["python", "jupyter notebook", "sql", "javascript"]
    github_all = []

    for lang in github_languages:
        print(f"  -> GitHub language: {lang}")
        df = scrape_github_trending(since="daily", language=lang)
        df["category"] = f"github_trending_{lang}"
        github_all.append(df)

    github_df = pd.concat(github_all, ignore_index=True)
    github_df = github_df.drop_duplicates()

    github_df.to_csv("data/raw/github/github_trending_raw.csv", index=False)
    print("GitHub rows:", len(github_df))

    print("\nScraping completed successfully!")


if __name__ == "__main__":
    main()
