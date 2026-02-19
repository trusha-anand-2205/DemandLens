import pandas as pd


def google_trends_to_skill_scores(csv_path):
    df = pd.read_csv(csv_path)

    # first column = date
    skill_cols = df.columns[1:]

    rows = []

    for skill in skill_cols:
        series = pd.to_numeric(df[skill], errors="coerce").fillna(0)

        popularity = series.mean()
        growth = series.iloc[-1] - series.iloc[0]

        rows.append({
            "skill": skill.lower(),
            "google_popularity": popularity,
            "google_growth": growth
        })

    out = pd.DataFrame(rows)

    # Growth is most important for trends
    out = out.sort_values("google_growth", ascending=False)
    return out
