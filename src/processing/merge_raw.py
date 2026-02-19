import os
import pandas as pd


def safe_read_csv(path):
    # Missing file
    if not os.path.exists(path):
        print(f"[SKIP] Missing: {path}")
        return None

    # Empty file
    if os.path.getsize(path) == 0:
        print(f"[SKIP] Empty: {path}")
        return None

    try:
        df = pd.read_csv(path)

        # No columns
        if df.shape[1] == 0:
            print(f"[SKIP] No columns: {path}")
            return None

        # Empty dataframe
        if df.empty:
            print(f"[SKIP] No rows: {path}")
            return None

        return df

    except pd.errors.EmptyDataError:
        print(f"[SKIP] EmptyDataError: {path}")
        return None


def merge():
    os.makedirs("data/raw/combined", exist_ok=True)

    coursera = safe_read_csv("data/raw/coursera/coursera_raw.csv")
    edx = safe_read_csv("data/raw/edx/edx_raw.csv")
    
    dfs = []
    if coursera is not None:
        dfs.append(coursera)
    if edx is not None:
        dfs.append(edx)

    if not dfs:
        print("No datasets available to merge.")
        return

    master = pd.concat(dfs, ignore_index=True)
    master.to_csv("data/raw/combined/courses_raw.csv", index=False)

    print("Saved: data/raw/combined/courses_raw.csv")
    print("Final shape:", master.shape)


if __name__ == "__main__":
    merge()
