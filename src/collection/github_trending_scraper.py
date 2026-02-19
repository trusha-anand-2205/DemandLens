import os
import time
import requests
import pandas as pd
from bs4 import BeautifulSoup


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


def scrape_github_trending(since="daily", language=None):
    """
    since: daily | weekly | monthly
    language: python | javascript | go | etc. OR None for all
    """

    base_url = "https://github.com/trending"
    if language:
        base_url += f"/{language}"

    params = {"since": since}

    r = requests.get(base_url, headers=HEADERS, params=params, timeout=20)

    if r.status_code != 200:
        print("\n[ERROR] GitHub Trending request failed")
        print("Status:", r.status_code)
        print(r.text[:250])
        return pd.DataFrame()

    soup = BeautifulSoup(r.text, "lxml")

    repo_articles = soup.select("article.Box-row")

    if not repo_articles:
        print("\n[INFO] No repositories found. GitHub layout may have changed.")
        return pd.DataFrame()

    all_rows = []

    for repo in repo_articles:
        try:
            a = repo.select_one("h2 a")
            if not a:
                continue

            repo_name = a.get_text(" ", strip=True).replace(" / ", "/")
            repo_url = "https://github.com" + a.get("href", "").strip()

            desc_tag = repo.select_one("p")
            description = desc_tag.get_text(" ", strip=True) if desc_tag else None

            lang_tag = repo.select_one('span[itemprop="programmingLanguage"]')
            repo_language = lang_tag.get_text(strip=True) if lang_tag else None

            stars_tag = repo.select_one("a[href$='/stargazers']")
            forks_tag = repo.select_one("a[href$='/forks']")

            stars = stars_tag.get_text(strip=True).replace(",", "") if stars_tag else None
            forks = forks_tag.get_text(strip=True).replace(",", "") if forks_tag else None

            trending_tag = repo.select_one("span.d-inline-block.float-sm-right")
            trending_stars = trending_tag.get_text(" ", strip=True) if trending_tag else None

            all_rows.append({
                "platform": "GitHub Trending",
                "course_title": repo_name,        # using your schema
                "instructor": None,
                "rating": None,
                "num_reviews": forks,             # store forks here
                "learners": stars,                # store stars here
                "price": None,
                "duration": None,
                "level": repo_language,           # store language here
                "last_updated": since,
                "category": language if language else "all",
                "certificate": False,
                "description": description,
                "url": repo_url,
                "skills_extracted": trending_stars
            })

        except:
            continue

    columns = [
        "platform", "course_title", "instructor", "rating", "num_reviews",
        "learners", "price", "duration", "level", "last_updated", "category",
        "certificate", "description", "url", "skills_extracted"
    ]

    df = pd.DataFrame(all_rows, columns=columns)
    return df


if __name__ == "__main__":
    df = scrape_github_trending(since="daily", language="python")

    os.makedirs("data/raw/github", exist_ok=True)
    df.to_csv("data/raw/github/github_trending_raw.csv", index=False)

    print("Rows scraped:", len(df))
    print(df.head())
