import pandas as pd
import numpy as np
import re


def clean_text(x):
    if pd.isna(x):
        return None
    x = str(x).strip()
    x = re.sub(r"\s+", " ", x)
    return x


def clean_price(x):
    """
    Converts:
    '$19.99' -> 19.99
    'Free' -> 0
    None -> None
    """
    if pd.isna(x):
        return None

    x = str(x).lower().strip()

    if "free" in x:
        return 0.0

    x = re.sub(r"[^0-9.]", "", x)
    if x == "":
        return None

    try:
        return float(x)
    except:
        return None


def clean_number(x):
    """
    Converts:
    '1,200' -> 1200
    '12k' -> 12000
    '1.2m' -> 1200000
    """
    if pd.isna(x):
        return None

    x = str(x).lower().strip()
    x = x.replace(",", "")

    match = re.match(r"([0-9]*\.?[0-9]+)([km]?)", x)
    if not match:
        return None

    num = float(match.group(1))
    suffix = match.group(2)

    if suffix == "k":
        num *= 1000
    elif suffix == "m":
        num *= 1000000

    return int(num)


def standardize_level(level):
    """
    Standardizes:
    beginner, beginner level -> Beginner
    intermediate -> Intermediate
    advanced -> Advanced
    """
    if pd.isna(level):
        return None

    level = str(level).lower()

    if "beginner" in level:
        return "Beginner"
    if "intermediate" in level:
        return "Intermediate"
    if "advanced" in level:
        return "Advanced"

    return None


def clean_courses(df):
    # Standard cleaning
    df = df.copy()

    # Clean text columns
    text_cols = ["platform", "course_title", "instructor", "category", "description", "url"]
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].apply(clean_text)

    # Convert rating
    if "rating" in df.columns:
        df["rating"] = pd.to_numeric(df["rating"], errors="coerce")

    # Convert reviews/learners
    for col in ["num_reviews", "learners"]:
        if col in df.columns:
            df[col] = df[col].apply(clean_number)

    # Price
    if "price" in df.columns:
        df["price"] = df["price"].apply(clean_price)

    # Level
    if "level" in df.columns:
        df["level"] = df["level"].apply(standardize_level)

    # Remove duplicates
    if "platform" in df.columns and "course_title" in df.columns:
        df = df.drop_duplicates(subset=["platform", "course_title"])

    return df
