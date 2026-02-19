# app/streamlit_app.py

import os
import sys
import ast
import pandas as pd
import streamlit as st
import plotly.express as px

# -------------------------------------------------------
# IMPORTANT FIX: allows importing src/ modules in Streamlit
# -------------------------------------------------------
sys.path.append(os.path.abspath("."))

from src.recommender.role_skills import ROLE_SKILLS
from src.recommender.recommender_logic import recommend_courses
from src.recommender.study_plan import generate_study_plan


# -----------------------------
# Page settings
# -----------------------------
st.set_page_config(page_title="Skill Demand Analyzer", layout="wide")

st.title("📊 College Course & Skill Demand Analyzer")
st.caption(
    "Trending skills + platform comparison + certificate popularity + personalized learning roadmap"
)

# -----------------------------
# Load datasets
# -----------------------------
@st.cache_data
def load_data():
    courses = pd.read_csv("data/cleaned/courses_cleaned.csv")
    skills = pd.read_csv("data/outputs/skill_trending_scores.csv")
    platform = pd.read_csv("data/outputs/platform_comparison.csv")
    cert = pd.read_csv("data/outputs/certification_popularity.csv")
    return courses, skills, platform, cert


courses, skills, platform, cert = load_data()

# -----------------------------
# Convert skills_extracted column safely (string -> list)
# -----------------------------
if "skills_extracted" in courses.columns:
    try:
        courses["skills_extracted"] = courses["skills_extracted"].apply(
            lambda x: ast.literal_eval(x) if isinstance(x, str) else x
        )
    except:
        pass


# -----------------------------
# Tabs
# -----------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "🔥 Trending Skills",
        "🏫 Platform Comparison",
        "🎓 Certificates",
        "⭐ Top Courses",
        "🎯 Recommender",
    ]
)

# =========================================================
# TAB 1: Trending Skills
# =========================================================
with tab1:
    st.subheader("🔥 Top Trending Skills")

    top_n = st.slider("Select Top N Skills", 5, 30, 15)

    # Defensive check: required columns
    if "skills_extracted" not in skills.columns or "total_trending_score" not in skills.columns:
        st.error("skill_trending_scores.csv is missing required columns.")
    else:
        top_skills = skills.head(top_n).copy()
        top_skills = top_skills.sort_values("total_trending_score", ascending=True)

        fig = px.bar(
            top_skills,
            x="total_trending_score",
            y="skills_extracted",
            orientation="h",
            title="Top Trending Skills (Total Trending Score)",
        )
        st.plotly_chart(fig, use_container_width=True)

        st.write("### Skill Table")
        st.dataframe(skills.head(top_n), use_container_width=True)


# =========================================================
# TAB 2: Platform Comparison (FIXED: removed total_learners)
# =========================================================
with tab2:
    st.subheader("🏫 Platform Comparison")

    # Your platform_comparison.csv columns:
    # platform, course_count, avg_rating, avg_reviews
    required_cols = {"platform", "course_count", "avg_reviews"}

    if not required_cols.issubset(set(platform.columns)):
        st.error(
            f"platform_comparison.csv must contain columns: {required_cols}\n"
            f"Found: {list(platform.columns)}"
        )
    else:
        fig2 = px.bar(
            platform,
            x="platform",
            y="course_count",
            title="Total Courses by Platform",
        )
        st.plotly_chart(fig2, use_container_width=True)

        fig2b = px.bar(
            platform,
            x="platform",
            y="avg_reviews",
            title="Average Reviews by Platform",
        )
        st.plotly_chart(fig2b, use_container_width=True)

        st.write("### Platform Table")
        st.dataframe(platform, use_container_width=True)


# =========================================================
# TAB 3: Certificates
# =========================================================
with tab3:
    st.subheader("🎓 Certificate Popularity")

    # Defensive checks
    required_cols = {"platform", "certificate", "avg_learners"}
    if not required_cols.issubset(set(cert.columns)):
        st.error(
            f"certification_popularity.csv must contain columns: {required_cols}\n"
            f"Found: {list(cert.columns)}"
        )
    else:
        cert_plot = cert.copy()
        cert_plot["certificate"] = cert_plot["certificate"].astype(str)

        fig3 = px.bar(
            cert_plot,
            x="platform",
            y="avg_learners",
            color="certificate",
            barmode="group",
            title="Average Learners: Certificate vs Non-Certificate",
        )
        st.plotly_chart(fig3, use_container_width=True)

        st.write("### Certificate Popularity Table")
        st.dataframe(cert, use_container_width=True)


# =========================================================
# TAB 4: Top Courses
# =========================================================
with tab4:
    st.subheader("⭐ Top Courses by Trending Score")

    if "trending_score" not in courses.columns:
        st.error("Column 'trending_score' not found. Run PHASE 3 again.")
    else:
        top_courses = courses.sort_values("trending_score", ascending=False).head(30)

        # Only show columns that exist (safe)
        show_cols = [
            "platform",
            "course_title",
            "rating",
            "num_reviews",
            "learners",
            "price",
            "trending_score",
            "url",
        ]
        show_cols = [c for c in show_cols if c in courses.columns]

        st.dataframe(top_courses[show_cols], use_container_width=True)


# =========================================================
# TAB 5: Recommender
# =========================================================
with tab5:
    st.subheader("🎯 Personalized Learning Path Recommender")

    col1, col2, col3 = st.columns(3)

    with col1:
        role = st.selectbox("Select your interested role", list(ROLE_SKILLS.keys()))

    with col2:
        platform_choice = st.selectbox("Preferred platform", ["All", "Coursera", "Udemy"])

    with col3:
        weekly_hours = st.slider("Weekly study hours", 3, 30, 10)

    st.divider()

    # Role skills
    st.write("## 📌 Skill Roadmap")
    core = ROLE_SKILLS[role]["core"]
    optional = ROLE_SKILLS[role]["optional"]

    st.markdown("### ✅ Core Skills (Learn first)")
    st.write(", ".join(core))

    st.markdown("### ➕ Optional Skills (Learn after core)")
    st.write(", ".join(optional))

    st.divider()

    # Recommended courses
    st.write("## 🎓 Top Recommended Courses")

    try:
        rec_df = recommend_courses(
            courses,
            role,
            ROLE_SKILLS[role],
            platform=platform_choice,
            top_n=10,
        )
        st.dataframe(rec_df, use_container_width=True)
    except Exception as e:
        st.error(f"Recommendation failed: {e}")

    st.divider()

    # Weekly plan
    st.write("## 🗓 Weekly Study Plan")
    plan = generate_study_plan(role, ROLE_SKILLS[role], weekly_hours=weekly_hours)

    for week, topics in plan.items():
        st.markdown(f"**{week}:** {', '.join(topics)}")
