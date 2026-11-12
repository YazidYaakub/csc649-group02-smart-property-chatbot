from pathlib import Path

import pandas as pd

# store FAQ CSV into project's shared data directory
FAQ_PATH = Path(__file__).resolve().parent.parent / "data" / "faq.csv"

# load FAQ CSV and validate required question and answer columns
def load_faq() -> pd.DataFrame:

    # missing dataset error message
    try:
        df = pd.read_csv(FAQ_PATH, encoding="utf-8-sig")
    except FileNotFoundError as error:
        raise ValueError(
            "FAQ CSV not found. Expected data/faq.csv."
        ) from error

    # empty or malformed CSV error message
    except (pd.errors.EmptyDataError, pd.errors.ParserError) as error:
        raise ValueError(
            "FAQ CSV is empty or malformed. Check its headers and rows."
        ) from error

    # incorrect encoding error message
    except UnicodeDecodeError as error:
        raise ValueError("FAQ CSV must use UTF-8 encoding.") from error
    required_columns = {"Question", "Answer"}
    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {', '.join(sorted(missing_columns))}"
        )
    # missing/empty content error message
    for column in ("Question", "Answer"):
        if df[column].isna().any():
            raise ValueError(f"{column} contains missing values.")

        # blank content error message
        df[column] = df[column].astype(str).str.strip()

        if df[column].eq("").any():
            raise ValueError(f"{column} contains blank values.")

    # repeated QnA pair error message
    duplicates = df.duplicated(subset=["Question", "Answer"])
    if duplicates.any():
        raise ValueError("FAQ contains duplicate question-answer pairs.")

    # insufficient QnA pairs (min 30) error message
    if len(df) < 30:
        raise ValueError(
            f"FAQ requires at least 30 valid Q&A pairs; found {len(df)}."
        )
    return df