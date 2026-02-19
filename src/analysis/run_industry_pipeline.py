import os
import pandas as pd

from github_analysis import github_skill_trends
from google_trends_analysis import google_trends_to_skill_scores


def normalize(series):
    series = series.fillna(0)
    if series.max() == 0:
        return series * 0
    return series / series.max()


def main():
    os.makedirs("data/outputs", exist_ok=True)

    # ----------------------------
    # 1) GitHub Trending Analysis
    # ----------------------------
    github_path = "data/raw/github/github_trending_raw.csv"
    github_out = pd.DataFrame()

    if os.path.exists(github_path):
        github_out = github_skill_trends(github_path)

        github_out.to_csv("data/outputs/github_skill_trends.csv", index=False)
        print("Saved: data/outputs/github_skill_trends.csv")
    else:
        print("GitHub file not found:", github_path)

    # ----------------------------
    # 2) Google Trends Analysis
    # ----------------------------
    google_path = "data/raw/google_trends/google_trends_raw.csv"
    google_out = pd.DataFrame()

    if os.path.exists(google_path):
        google_out = google_trends_to_skill_scores(google_path)

        google_out.to_csv("data/outputs/google_trends_skill_trends.csv", index=False)
        print("Saved: data/outputs/google_trends_skill_trends.csv")
    else:
        print("Google Trends file not found:", google_path)

    # ----------------------------
    # 3) Merge into Industry Score
    # ----------------------------
    skills = set()

    if not github_out.empty:
        skills.update(github_out["skill"].tolist())

    if not google_out.empty:
        skills.update(google_out["skill"].tolist())

    combined = pd.DataFrame({"skill": sorted(list(skills))})

    # Merge GitHub
    if not github_out.empty:
        combined = combined.merge(
            github_out[["skill", "github_score", "repo_mentions"]],
            on="skill",
            how="left"
        )
    else:
        combined["github_score"] = 0
        combined["repo_mentions"] = 0

    # Merge Google
    if not google_out.empty:
        combined = combined.merge(
            google_out[["skill", "google_popularity", "google_growth"]],
            on="skill",
            how="left"
        )
    else:
        combined["google_popularity"] = 0
        combined["google_growth"] = 0

    combined = combined.fillna(0)

    # ----------------------------
    # 4) Normalize Scores
    # ----------------------------
    combined["github_norm"] = normalize(combined["github_score"])
    combined["google_growth_norm"] = normalize(combined["google_growth"].abs())
    combined["google_popularity_norm"] = normalize(combined["google_popularity"])

    # ----------------------------
    # 5) Final Industry Score
    # ----------------------------
    # GitHub = fast developer trends
    # Google growth = general interest growth
    combined["industry_skill_score"] = (
        0.60 * combined["github_norm"] +
        0.30 * combined["google_growth_norm"] +
        0.10 * combined["google_popularity_norm"]
    )

    combined = combined.sort_values("industry_skill_score", ascending=False)

    combined.to_csv("data/outputs/industry_skill_scores.csv", index=False)
    print("Saved: data/outputs/industry_skill_scores.csv")

    print("\nPipeline B completed successfully!")
    print("Outputs created in: data/outputs/")


if __name__ == "__main__":
    main()
