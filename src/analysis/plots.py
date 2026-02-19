import os
import matplotlib.pyplot as plt
import pandas as pd


def save_plot(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    plt.tight_layout()
    plt.savefig(path, dpi=200)
    plt.close()


def plot_top_skills(skill_trending_df, top_n=15, save_path="reports/plots/top_skills.png"):
    top = skill_trending_df.head(top_n).sort_values("total_trending_score")

    plt.figure(figsize=(10, 6))
    plt.barh(top["skills_extracted"], top["total_trending_score"])
    plt.title(f"Top {top_n} Trending Skills (by Trending Score)")
    plt.xlabel("Total Trending Score")
    plt.ylabel("Skill")

    save_plot(save_path)


def plot_platform_comparison(platform_df):
    # If expected column doesn't exist, try alternatives
    if "total_learners" not in platform_df.columns:
        if "learners" in platform_df.columns:
            platform_df = platform_df.rename(columns={"learners": "total_learners"})
        else:
            # If no learners column exists, create one
            platform_df["total_learners"] = 0

    # Convert to numeric safely
    platform_df["total_learners"] = (
        platform_df["total_learners"]
        .astype(str)
        .str.replace(",", "", regex=False)
    )

    platform_df["total_learners"] = pd.to_numeric(platform_df["total_learners"], errors="coerce").fillna(0)

    platform_df = platform_df.sort_values("total_learners")



def plot_certification_popularity(cert_df, save_path="reports/plots/cert_popularity.png"):
    # Keep only certificate True/False
    cert_df["certificate"] = cert_df["certificate"].astype(str)

    pivot = cert_df.pivot(index="platform", columns="certificate", values="avg_learners").fillna(0)

    pivot.plot(kind="bar", figsize=(10, 6))
    plt.title("Average Learners: Certificate vs Non-Certificate")
    plt.xlabel("Platform")
    plt.ylabel("Average Learners")

    save_plot(save_path)
