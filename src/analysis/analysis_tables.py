import pandas as pd


def top_courses_by_trending(df, n=20):
    return df.sort_values("trending_score", ascending=False).head(n)


def platform_comparison(df):
    table = df.groupby("platform").agg(
        course_count=("course_title", "count"),
        avg_rating=("rating", "mean"),
        total_learners=("learners", "sum"),
        avg_price=("price", "mean")
    ).reset_index().sort_values("total_learners", ascending=False)

    return table


def top_skills_by_platform(df):
    temp = df.explode("skills_extracted")
    temp = temp.dropna(subset=["skills_extracted"])

    table = temp.groupby(["platform", "skills_extracted"]).agg(
        total_courses=("course_title", "count"),
        total_learners=("learners", "sum"),
        avg_rating=("rating", "mean")
    ).reset_index()

    return table


def price_vs_rating_table(df):
    return df[["platform", "course_title", "price", "rating", "learners", "num_reviews"]].copy()
