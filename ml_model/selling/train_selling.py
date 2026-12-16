
import pandas as pd
import joblib
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.neighbors import KNeighborsRegressor

from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = BASE_DIR / "data" / "processed" / "selling_model_data.csv"
MODEL_DIR = BASE_DIR / "models" / "selling"


def train_selling_models():

    df = pd.read_csv(DATA_PATH, low_memory=False)

    df["Bedrooms"] = pd.to_numeric(
        df["Title"].str.extract(r"(\d+(?:\.\d+)?)\s*BHK", flags=2)[0],
        errors="coerce"
    )

    df["Carpet_Area_Sqft"] = pd.to_numeric(
        df["Carpet Area"].astype(str).str.extract(r"([\d.]+)")[0],
        errors="coerce"
    )

    for column in ["Bathroom", "Balcony"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    features = [
        "Bedrooms", "Carpet_Area_Sqft", "Bathroom", "Balcony",
        "location", "Furnishing", "Car Parking", "Ownership",
        "Status", "Transaction", "facing", "overlooking"
    ]

    X = df[features]
    y = df["Amount(in rupees)"]

    numeric_features = [
        "Bedrooms", "Carpet_Area_Sqft", "Bathroom", "Balcony"
    ]

    categorical_features = [
        "location", "Furnishing", "Car Parking", "Ownership",
        "Status", "Transaction", "facing", "overlooking"
    ]

    numeric_transformer = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])

    categorical_transformer = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(
            handle_unknown="ignore",
            min_frequency=10
        ))
    ])

    preprocessor = ColumnTransformer([
        ("numeric", numeric_transformer, numeric_features),
        ("categorical", categorical_transformer, categorical_features)
    ])

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    algorithms = {
        "Linear Regression": LinearRegression(),
        "Decision Tree": DecisionTreeRegressor(random_state=42),
        "Random Forest": RandomForestRegressor(
            n_estimators=100,
            random_state=42,
            n_jobs=-1
        ),
        "KNN": KNeighborsRegressor(n_neighbors=5)
    }

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    results = []

    for name, algorithm in algorithms.items():

        print(f"\nTraining {name}...")

        model_pipeline = Pipeline([
            ("preprocessor", preprocessor),
            ("model", algorithm)
        ])

        model_pipeline.fit(X_train, y_train)

        predictions = model_pipeline.predict(X_test)

        mae = mean_absolute_error(y_test, predictions)
        mse = mean_squared_error(y_test, predictions)
        rmse = mse ** 0.5
        r2 = r2_score(y_test, predictions)

        results.append({
            "Algorithm": name,
            "MAE": mae,
            "MSE": mse,
            "RMSE": rmse,
            "R2 Score": r2
        })

        filename = name.lower().replace(" ", "_") + ".pkl"

        joblib.dump(
            model_pipeline,
            MODEL_DIR / filename
        )

        print(f"{name} saved successfully!")

    results_df = pd.DataFrame(results)

    results_df.to_csv(
        MODEL_DIR / "selling_model_results.csv",
        index=False
    )

    print("\n========== SELLING MODEL COMPARISON ==========")
    print(results_df.to_string(index=False))
    print("\nAll selling models trained and saved!")


if __name__ == "__main__":
    train_selling_models()
