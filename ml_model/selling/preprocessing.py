
import pandas as pd
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def convert_price(value):
    if pd.isna(value):
        return None

    value = str(value).strip().lower().replace(",", "")
    match = re.match(r"^([0-9]*\.?[0-9]+)\s*(.*)$", value)

    if not match:
        return None

    amount = float(match.group(1))
    unit = match.group(2).strip()

    if unit in ("lac", "lakh", "lakhs"):
        return amount * 100000

    if unit in ("cr", "crore", "crores"):
        return amount * 10000000

    return amount


def preprocess_selling_data():

    files = [
        f for f in RAW_DIR.glob("*.csv")
        if "House_Rent_Dataset" not in f.name
    ]

    if not files:
        raise FileNotFoundError("Selling dataset not found!")

    df = pd.read_csv(files[0], low_memory=False)
    print("Original dataset:", df.shape)

    df.columns = df.columns.str.strip()
    df = df.drop_duplicates()

    df["Amount(in rupees)"] = df["Amount(in rupees)"].apply(convert_price)

    df = df.dropna(subset=["Amount(in rupees)"])
    df = df[df["Amount(in rupees)"] > 0]

    output_path = PROCESSED_DIR / "cleaned_selling_data.csv"
    df.to_csv(output_path, index=False)

    print("Cleaned dataset:", df.shape)
    print("Saved to:", output_path)


def prepare_selling_features():

    file_path = PROCESSED_DIR / "cleaned_selling_data.csv"
    df = pd.read_csv(file_path, low_memory=False)

    # Extract BHK from property title
    df["Bedrooms"] = pd.to_numeric(
        df["Title"].str.extract(r"(\d+(?:\.\d+)?)\s*BHK", flags=re.IGNORECASE)[0],
        errors="coerce"
    )

    # Extract numerical carpet area
    df["Carpet_Area_Sqft"] = pd.to_numeric(
        df["Carpet Area"].astype(str).str.extract(r"([\d.]+)")[0],
        errors="coerce"
    )

    # Convert numeric fields
    for column in ["Bathroom", "Balcony"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    features = [
        "Bedrooms",
        "Carpet_Area_Sqft",
        "Bathroom",
        "Balcony",
        "location",
        "Furnishing",
        "Car Parking",
        "Ownership",
        "Status",
        "Transaction",
        "facing",
        "overlooking"
    ]

    X = df[features]
    y = df["Amount(in rupees)"]

    print("\nFEATURE DATA TYPES:")
    print(X.dtypes)

    print("\nFEATURE SAMPLE:")
    print(X.head().to_string(index=False))

    print("\nMISSING VALUES:")
    print(X.isnull().sum())

    print("\nTOTAL RECORDS:", len(df))


if __name__ == "__main__":
    preprocess_selling_data()
    prepare_selling_features()
