
import joblib
import pandas as pd
import math
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

RENTAL_MODEL_PATH = (
    BASE_DIR / "models" / "rental" / "linear_regression.pkl"
)

SELLING_MODEL_PATH = (
    BASE_DIR / "models" / "selling" / "random_forest_compressed.pkl"
)

rental_model = None
selling_model = None

RENTAL_FEATURES = [
    "BHK",
    "Size",
    "Area Type",
    "City",
    "Furnishing Status",
    "Bathroom"
]

SELLING_FEATURES = [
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


def load_rental_model():
    global rental_model

    if rental_model is None:
        if not RENTAL_MODEL_PATH.exists():
            raise FileNotFoundError("Rental model not found.")

        rental_model = joblib.load(RENTAL_MODEL_PATH)

    return rental_model


def load_selling_model():
    global selling_model

    if selling_model is None:
        if not SELLING_MODEL_PATH.exists():
            raise FileNotFoundError("Selling model not found.")

        selling_model = joblib.load(SELLING_MODEL_PATH)

    return selling_model


def predict_rent(property_data):
    model = load_rental_model()

    data = pd.DataFrame(
        [property_data],
        columns=RENTAL_FEATURES
    )

    prediction = float(model.predict(data)[0])

    if not math.isfinite(prediction):
        raise ValueError("Invalid rental prediction.")

    return max(0, round(prediction, 2))


def predict_selling_price(property_data):
    model = load_selling_model()

    data = pd.DataFrame(
        [property_data],
        columns=SELLING_FEATURES
    )

    prediction = float(model.predict(data)[0])

    if not math.isfinite(prediction):
        raise ValueError("Invalid selling prediction.")

    return max(0, round(prediction, 2))
