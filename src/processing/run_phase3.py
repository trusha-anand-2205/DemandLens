import os
import pandas as pd

from clean_data import clean_courses
from skill_extractor import add_skills_column
from feature_engineering import (
    add_trending_score,
    certification_popularity,
    skill_frequency_table,
    skill_trending_scores
)


def main():
    os.makedirs("data/cleaned", exist_ok=True)
    os.makedirs("data/outputs", exist_ok=True)

    # Load raw combined dataset
    df = pd.read_csv("data/raw/combined/courses_raw.csv")

    # Step 1: Clean
    df = clean_courses(df)

    # Step 2: Extract skills
    df = add_skills_column(df)

    # Step 3: Feature engineering
    df = add_trending_score(df)

    # Save cleaned dataset
    df.to_csv("data/cleaned/courses_cleaned.csv", index=False)

    # Step 4: Create output tables
    cert_table = certification_popularity(df)
    freq_table = skill_frequency_table(df)
    trending_table = skill_trending_scores(df)

    cert_table.to_csv("data/outputs/certification_popularity.csv", index=False)
    freq_table.to_csv("data/outputs/skill_frequency.csv", index=False)
    trending_table.to_csv("data/outputs/skill_trending_scores.csv", index=False)

    print("PHASE 3 Completed Successfully!")
    print("Saved:")
    print("- data/cleaned/courses_cleaned.csv")
    print("- data/outputs/certification_popularity.csv")
    print("- data/outputs/skill_frequency.csv")
    print("- data/outputs/skill_trending_scores.csv")


if __name__ == "__main__":
    main()
