import os
import pandas as pd
import ast

from role_skills import ROLE_SKILLS
from recommender_logic import recommend_courses
from study_plan import generate_study_plan


def main():
    os.makedirs("reports", exist_ok=True)

    # Load cleaned dataset
    df = pd.read_csv("data/cleaned/courses_cleaned.csv")

    # Convert skills_extracted string -> list
    try:
        df["skills_extracted"] = df["skills_extracted"].apply(
            lambda x: ast.literal_eval(x) if isinstance(x, str) else x
        )
    except:
        pass

    # Generate sample recommendations for each role
    with open("reports/phase5_recommendations.md", "w", encoding="utf-8") as f:
        f.write("# Phase 5 — Recommendation System Output\n\n")

        for role, skills in ROLE_SKILLS.items():
            f.write(f"## {role}\n\n")

            # Top courses (All platforms)
            rec = recommend_courses(df, role, skills, platform="All", top_n=8)

            f.write("### Top Recommended Courses\n\n")
            f.write(rec.to_markdown(index=False))
            f.write("\n\n")

            # Study plan
            plan = generate_study_plan(role, skills, weekly_hours=10)

            f.write("### Study Plan (10 hours/week)\n\n")
            for week, topics in plan.items():
                f.write(f"- **{week}**: {', '.join(topics)}\n")

            f.write("\n---\n\n")

    print("PHASE 5 completed successfully!")
    print("Saved: reports/phase5_recommendations.md")


if __name__ == "__main__":
    main()
