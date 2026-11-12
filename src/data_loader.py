from pathlib import Path

import pandas as pd

# Store FAQ CSV into project's shared data directory
FAQ_PATH = Path(__file__).resolve().parent.parent / "data" / "faq.csv"

# Load FAQ CSV and validate required question and answer columns
def load_faq() -> pd.DataFrame:
    df = pd.read_csv(FAQ_PATH, encoding="utf-8-sig")

    required_columns = {"Question", "Answer"}
    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {', '.join(sorted(missing_columns))}"
        )
    # Check both columns for missing/empty content
    for column in ("Question", "Answer"):
        if df[column].isna().any():
            raise ValueError(f"{column} contains missing values.")

        # Trim spaces without changing original CSV
        df[column] = df[column].astype(str).str.strip()

        if df[column].eq("").any():
            raise ValueError(f"{column} contains blank values.")
    return df