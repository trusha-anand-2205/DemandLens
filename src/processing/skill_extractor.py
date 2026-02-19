import pandas as pd


SKILL_DICTIONARY = {
    "python": ["python"],
    "sql": ["sql", "structured query language"],
    "excel": ["excel", "spreadsheets"],
    "power bi": ["power bi", "pbi"],
    "tableau": ["tableau"],
    "pandas": ["pandas"],
    "numpy": ["numpy"],
    "statistics": ["statistics", "probability"],
    "machine learning": ["machine learning", "ml"],
    "deep learning": ["deep learning"],
    "nlp": ["nlp", "natural language processing"],
    "spark": ["spark", "pyspark"],
    "airflow": ["airflow"],
    "dbt": ["dbt"],
    "snowflake": ["snowflake"],
    "bigquery": ["bigquery", "big query"],
    "aws": ["aws", "amazon web services"],
    "azure": ["azure"],
    "gcp": ["gcp", "google cloud"],
    "docker": ["docker"],
    "kubernetes": ["kubernetes", "k8s"],
    "git": ["git", "github"],
    "mlops": ["mlops", "model deployment", "model monitoring"],
    "llm": ["llm", "large language model"],
    "rag": ["rag", "retrieval augmented generation"],
    "prompt engineering": ["prompt engineering", "prompting"],
    "databricks": ["databricks"],
    "data warehouse": ["data warehouse", "data warehousing"],
    "etl": ["etl", "data pipeline", "data engineering"]
}


def extract_skills_from_text(text):
    if pd.isna(text):
        return []

    text = str(text).lower()

    found = []
    for skill, keywords in SKILL_DICTIONARY.items():
        for kw in keywords:
            if kw in text:
                found.append(skill)
                break

    return sorted(list(set(found)))


def add_skills_column(df):
    df = df.copy()

    # If some columns don't exist, create them
    for col in ["course_title", "description", "category", "url", "instructor"]:
        if col not in df.columns:
            df[col] = ""

    # Combine multiple columns (THIS IS THE FIX)
    combined_text = (
        df["course_title"].fillna("") + " " +
        df["category"].fillna("") + " " +
        df["url"].fillna("") + " " +
        df["instructor"].fillna("") + " " +
        df["description"].fillna("")
    )

    df["skills_extracted"] = combined_text.apply(extract_skills_from_text)
    return df
