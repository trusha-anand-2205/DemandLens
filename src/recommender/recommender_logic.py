import pandas as pd
import numpy as np


def skill_match_score(course_skills, target_skills):
    """
    course_skills: list
    target_skills: set
    returns match ratio
    """
    if not isinstance(course_skills, list) or len(course_skills) == 0:
        return 0

    course_set = set([s.lower() for s in course_skills])
    match = course_set.intersection(target_skills)

    return len(match) / len(target_skills)


def compute_course_score(df, target_skills):
    """
    CourseScore =
      0.35 * rating +
      0.30 * log1p(num_reviews) +
      0.25 * skill_match +
      0.10 * log1p(learners)
    """
    df = df.copy()

    df["rating"] = df["rating"].fillna(df["rating"].median())
    df["num_reviews"] = df["num_reviews"].fillna(0)
    df["learners"] = df["learners"].fillna(0)

    df["skill_match"] = df["skills_extracted"].apply(
        lambda x: skill_match_score(x, target_skills)
    )

    df["course_score"] = (
        0.35 * df["rating"] +
        0.30 * np.log1p(df["num_reviews"]) +
        0.25 * df["skill_match"] +
        0.10 * np.log1p(df["learners"])
    )

    return df


def recommend_courses(df, role, role_skills, platform="All", top_n=10):
    """
    role_skills = ROLE_SKILLS dict for a role
    """
    core = set(role_skills["core"])
    optional = set(role_skills["optional"])
    target = core.union(optional)

    temp = df.copy()

    # Platform filter
    if platform != "All":
        temp = temp[temp["platform"] == platform]

    # Score courses
    temp = compute_course_score(temp, target)

    # Recommend best courses
    temp = temp.sort_values("course_score", ascending=False)

    return temp.head(top_n)[[
        "platform", "course_title", "rating", "num_reviews",
        "learners", "price", "skills_extracted", "course_score", "url"
    ]]
