
import pandas as pd
import joblib
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

BASE_DIR = Path(__file__).resolve().parents[1]


def validate_model(data_path, model_path, features, target, name):
    print(f"\n--- {name} ---")

    df = pd.read_csv(data_path, low_memory=False)

    X = df[features]
    y = df[target]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = joblib.load(model_path)

    train_predictions = model.predict(X_train)
    test_predictions = model.predict(X_test)

    print("Training MAE:", round(mean_absolute_error(y_train, train_predictions), 2))
    print("Testing MAE:", round(mean_absolute_error(y_test, test_predictions), 2))
    print("Training R2:", round(r2_score(y_train, train_predictions), 4))
    print("Testing R2:", round(r2_score(y_test, test_predictions), 4))


# RENTAL MODEL VALIDATION
validate_model(
    BASE_DIR / "data/processed/cleaned_rental_data.csv",
    BASE_DIR / "models/rental/linear_regression.pkl",
    ["BHK", "Size", "Area Type", "City", "Furnishing Status", "Bathroom"],
    "Rent",
    "Rental Price - Linear Regression"
)


# SELLING MODEL VALIDATION
selling_df = pd.read_csv(
    BASE_DIR / "data/processed/selling_model_data.csv",
    low_memory=False
)

# Reproduce the exact feature engineering from training
selling_df["Bedrooms"] = pd.to_numeric(
    selling_df["Title"].str.extract(
        r"(\d+(?:\.\d+)?)\s*BHK", flags=2
    )[0],
    errors="coerce"
)

selling_df["Carpet_Area_Sqft"] = pd.to_numeric(
    selling_df["Carpet Area"].astype(str).str.extract(
        r"([\d.]+)"
    )[0],
    errors="coerce"
)

for column in ["Bathroom", "Balcony"]:
    selling_df[column] = pd.to_numeric(
        selling_df[column], errors="coerce"
    )

selling_features = [
    "Bedrooms", "Carpet_Area_Sqft", "Bathroom", "Balcony",
    "location", "Furnishing", "Car Parking", "Ownership",
    "Status", "Transaction", "facing", "overlooking"
]

X = selling_df[selling_features]
y = selling_df["Amount(in rupees)"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

selling_model = joblib.load(
    BASE_DIR / "models/selling/random_forest.pkl"
)

train_predictions = selling_model.predict(X_train)
test_predictions = selling_model.predict(X_test)

print("\n--- Selling Price - Random Forest ---")
print("Training MAE:", round(mean_absolute_error(y_train, train_predictions), 2))
print("Testing MAE:", round(mean_absolute_error(y_test, test_predictions), 2))
print("Training R2:", round(r2_score(y_train, train_predictions), 4))
print("Testing R2:", round(r2_score(y_test, test_predictions), 4))

print("\n===================================")
print("MODEL VALIDATION COMPLETED!")
print("===================================")
