import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def preprocess_rental_data():

    file_path = RAW_DIR / "House_Rent_Dataset.csv"

    if not file_path.exists():
        raise FileNotFoundError("Rental dataset not found!")

    df = pd.read_csv(file_path)

    print("Original dataset:", df.shape)

    df.columns = df.columns.str.strip()

    df = df.drop_duplicates()
    df = df.dropna(subset=["Rent"])
    df = df[df["Rent"] > 0]

    for column in df.select_dtypes(include="object").columns:
        df[column] = df[column].str.strip()

    output_path = PROCESSED_DIR / "cleaned_rental_data.csv"

    df.to_csv(output_path, index=False)

    print("Cleaned dataset:", df.shape)
    print("Saved to:", output_path)

def prepare_rental_features():

    file_path = PROCESSED_DIR / "cleaned_rental_data.csv"

    df = pd.read_csv(file_path)

    target = "Rent"

    features = [
        "BHK",
        "Size",
        "Area Type",
        "City",
        "Furnishing Status",
        "Bathroom"
    ]

    X = df[features]
    y = df[target]

    print("FEATURES:")
    print(X.head())

    print("\nTARGET:")
    print(y.head())

    print("\nFEATURE COUNT:", len(features))
    print("TOTAL RECORDS:", len(df))
if __name__ == "__main__":
    preprocess_rental_data()