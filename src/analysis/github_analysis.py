import pandas as pd


SKILLS = [
    "python", "sql", "excel", "power bi", "tableau",
    "machine learning", "deep learning", "nlp",
    "llm", "rag", "langchain",
    "pytorch", "tensorflow",
    "spark", "airflow", "dbt",
    "snowflake", "bigquery",
    "aws", "azure", "gcp", "google cloud",
    "docker", "kubernetes",
    "fastapi", "streamlit",
    "databricks"
]


def github_skill_trends(github_csv_path):
    df = pd.read_csv(github_csv_path)

    # Normalize common column names
    rename_map = {
        "repo": "repo_name",
        "name": "repo_name",
        "repository": "repo_name",
        "desc": "description",
        "repo_description": "description"
    }
    df = df.rename(columns=rename_map)

    for col in ["repo_name", "description", "language"]:
        if col not in df.columns:
            df[col] = ""

    # numeric columns
    for col in ["stars", "stars_today"]:
        if col not in df.columns:
            df[col] = 0

    rows = []

    for _, r in df.iterrows():
        text = (
            str(r["repo_name"]) + " " +
            str(r["description"]) + " " +
            str(r["language"])
        ).lower()

        try:
            stars = int(r["stars"])
        except:
            stars = 0

        try:
            stars_today = int(r["stars_today"])
        except:
            stars_today = 0

        # score = stars + weighted daily stars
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
