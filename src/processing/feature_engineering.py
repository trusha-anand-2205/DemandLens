import pandas as pd
import numpy as np


def add_trending_score(df):
    df = df.copy()

    df["rating"] = df["rating"].fillna(df["rating"].median())
    df["num_reviews"] = df["num_reviews"].fillna(0)

    # Trending score based on rating + reviews only
    df["trending_score"] = df["rating"] * (1 + np.log1p(df["num_reviews"]))

    return df



def certification_popularity(df):
    """
    Returns table:
    certificate -> avg learners, avg rating
    """
    temp = df.copy()
    temp["certificate"] = temp["certificate"].fillna(False)

    table = temp.groupby(["platform", "certificate"]).agg(
        avg_learners=("learners", "mean"),
        avg_rating=("rating", "mean"),
        course_count=("course_title", "count")
    ).reset_index()

    return table


def skill_frequency_table(df):
    """
    Explodes skills_extracted list and counts frequency.
    """
    temp = df.copy()
    temp = temp.explode("skills_extracted")

    temp = temp.dropna(subset=["skills_extracted"])

    table = temp.groupby("skills_extracted").agg(
        skill_count=("course_title", "count"),
        total_learners=("learners", "sum"),
        avg_rating=("rating", "mean")
    ).reset_index().sort_values("total_learners", ascending=False)

    return table


def skill_trending_scores(df):
    """
    Trending score aggregated per skill.
    """
    temp = df.copy()
    temp = temp.explode("skills_extracted")
    temp = temp.dropna(subset=["skills_extracted"])

    table = temp.groupby("skills_extracted").agg(
        total_courses=("course_title", "count"),
        total_learners=("learners", "sum"),
        avg_rating=("rating", "mean"),
        total_trending_score=("trending_score", "sum")
    ).reset_index().sort_values("total_trending_score", ascending=False)

    return table
