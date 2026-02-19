import os
import pandas as pd
import ast

from analysis_tables import (
    top_courses_by_trending,
    top_skills_by_platform
)

from plots import (
    plot_top_skills,
    plot_platform_comparison,
    plot_certification_popularity
)


def safe_literal_eval(x):
    try:
        return ast.literal_eval(x)
    except:
        return []


def github_skill_trend_table(github_df):
    """
    Converts GitHub trending repos into a skill trend table.
    We extract skills from:
    - repo_name
    - description
    - language
    """
    github_df = github_df.copy()

    for col in ["repo_name", "description", "language"]:
        if col not in github_df.columns:
            github_df[col] = ""

    github_df["combined_text"] = (
        github_df["repo_name"].fillna("") + " " +
        github_df["description"].fillna("") + " " +
        github_df["language"].fillna("")
    ).str.lower()

    # Basic keyword extraction (simple + effective)
    SKILLS = [
        "python", "sql", "excel", "power bi", "tableau",
        "machine learning", "deep learning", "nlp",
        "llm", "rag", "langchain",
        "pytorch", "tensorflow",
        "spark", "airflow", "dbt",
        "snowflake", "bigquery",
        "aws", "azure", "gcp",
        "docker", "kubernetes",
        "fastapi", "streamlit"
    ]

    rows = []

    for _, r in github_df.iterrows():
        text = r["combined_text"]

        stars = r.get("stars", 0)
        stars_today = r.get("stars_today", 0)

        # safe numeric
        try:
            stars = int(stars)
        except:
            stars = 0

        try:
            stars_today = int(stars_today)
        except:
            stars_today = 0

        score = stars + (stars_today * 3)

        for skill in SKILLS:
            if skill in text:
                rows.append({"skill": skill, "github_score": score})

    if not rows:
        return pd.DataFrame(columns=["skill", "github_score"])

    out = pd.DataFrame(rows)

    out = out.groupby("skill").agg(
        github_score=("github_score", "sum"),
        repo_mentions=("skill", "count")
    ).reset_index().sort_values("github_score", ascending=False)

    return out


def main():
    os.makedirs("reports/plots", exist_ok=True)
    os.makedirs("data/outputs", exist_ok=True)

    # -----------------------------
    # 1) Load cleaned course dataset
    # -----------------------------
    df = pd.read_csv("data/cleaned/courses_cleaned.csv")

    # Convert skills_extracted from string -> list
    if "skills_extracted" in df.columns:
        df["skills_extracted"] = df["skills_extracted"].apply(
            lambda x: safe_literal_eval(x) if isinstance(x, str) else x
        )
    else:
        df["skills_extracted"] = [[] for _ in range(len(df))]

    # -----------------------------
    # 2) Load PHASE 3 tables
    # -----------------------------
    skill_trending = pd.read_csv("data/outputs/skill_trending_scores.csv")
    cert_table = pd.read_csv("data/outputs/certification_popularity.csv")

    # -----------------------------
    # 3) Fix platform comparison (IMPORTANT)
    # Coursera/edX have no learners, so compare by:
    # - course_count
    # - avg_rating
    # - avg_reviews
    # -----------------------------
    platform_table = df.groupby("platform").agg(
        course_count=("course_title", "count"),
        avg_rating=("rating", "mean"),
        avg_reviews=("num_reviews", "mean")
    ).reset_index().sort_values("course_count", ascending=False)

    # -----------------------------
    # 4) Create analysis tables
    # -----------------------------
    top_courses = top_courses_by_trending(df, n=25)
    skill_platform_table = top_skills_by_platform(df)

    # Save new tables
    top_courses.to_csv("data/outputs/top_courses.csv", index=False)
    platform_table.to_csv("data/outputs/platform_comparison.csv", index=False)
    skill_platform_table.to_csv("data/outputs/skill_by_platform.csv", index=False)

    # -----------------------------
    # 5) Create plots (course plots)
    # -----------------------------
    plot_top_skills(skill_trending, top_n=15)
    plot_platform_comparison(platform_table)
    plot_certification_popularity(cert_table)

    # -----------------------------
    # 6) GitHub Trending analysis (Demand Signal)
    # -----------------------------
    github_path = "data/raw/github/github_trending_raw.csv"

    github_skill_trends = pd.DataFrame()

    if os.path.exists(github_path):
        github_df = pd.read_csv(github_path)

        # IMPORTANT: your github scraper columns may differ
        # Try to normalize common names:
        rename_map = {
            "repo": "repo_name",
            "repository": "repo_name",
            "name": "repo_name",
            "desc": "description",
            "repo_description": "description"
        }
        github_df = github_df.rename(columns=rename_map)

        github_skill_trends = github_skill_trend_table(github_df)
        github_skill_trends.to_csv("data/outputs/github_skill_trends.csv", index=False)

    # -----------------------------
    # 7) Combine course skill trend + GitHub trend into final skill score
    # -----------------------------
    # skill_trending columns:
    # skills_extracted, total_trending_score, total_courses, total_learners...
    final_scores = skill_trending.copy()

    final_scores = final_scores.rename(columns={"skills_extracted": "skill"})

    if not github_skill_trends.empty:
        final_scores = final_scores.merge(
            github_skill_trends[["skill", "github_score"]],
            on="skill",
            how="left"
        )
    else:
        final_scores["github_score"] = 0

    final_scores["github_score"] = final_scores["github_score"].fillna(0)

    # Normalize both scores
    if final_scores["total_trending_score"].max() > 0:
        final_scores["course_score_norm"] = final_scores["total_trending_score"] / final_scores["total_trending_score"].max()
    else:
        final_scores["course_score_norm"] = 0

    if final_scores["github_score"].max() > 0:
        final_scores["github_score_norm"] = final_scores["github_score"] / final_scores["github_score"].max()
    else:
        final_scores["github_score_norm"] = 0

    # Final Score (adjust weights as you want)
    final_scores["final_skill_score"] = (
        0.65 * final_scores["course_score_norm"] +
        0.35 * final_scores["github_score_norm"]
    )

    final_scores = final_scores.sort_values("final_skill_score", ascending=False)

    final_scores.to_csv("data/outputs/final_skill_scores.csv", index=False)

    # -----------------------------
    # 8) Write insights markdown file
    # -----------------------------
    with open("reports/phase4_insights.md", "w", encoding="utf-8") as f:
        f.write("# Phase 4 Insights Report\n\n")

        f.write("## Top Trending Skills (Courses)\n")
        f.write(skill_trending.head(15).to_markdown(index=False))

        f.write("\n\n## Platform Comparison (Courses Only)\n")
        f.write(platform_table.to_markdown(index=False))

        if not github_skill_trends.empty:
            f.write("\n\n## GitHub Trending Skills (Demand Signal)\n")
            f.write(github_skill_trends.head(15).to_markdown(index=False))

        f.write("\n\n## Final Skill Scores (Courses + GitHub)\n")
        f.write(final_scores.head(20).to_markdown(index=False))

    print("PHASE 4 completed successfully!")
    print("Saved plots in: reports/plots/")
    print("Saved tables in: data/outputs/")
    print("Saved final skill score table: data/outputs/final_skill_scores.csv")


if __name__ == "__main__":
    main()
