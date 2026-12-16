
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_PATH = BASE_DIR / "data" / "processed" / "cleaned_selling_data.csv"
OUTPUT_PATH = BASE_DIR / "data" / "processed" / "selling_model_data.csv"


def create_model_dataset():

    df = pd.read_csv(INPUT_PATH, low_memory=False)

    price_per_sqft = pd.to_numeric(
        df["Price (in rupees)"],
        errors="coerce"
    )

    suspicious = price_per_sqft > 100000

    print("Original records:", len(df))
    print("Records flagged:", suspicious.sum())

    model_df = df.loc[~suspicious].copy()

    model_df.to_csv(OUTPUT_PATH, index=False)

    print("Model dataset records:", len(model_df))
    print("Saved to:", OUTPUT_PATH)


if __name__ == "__main__":
    create_model_dataset()
