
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
DATA_PATH = BASE_DIR / "data" / "processed" / "cleaned_rental_data.csv"
MODEL_DIR = BASE_DIR / "models" / "rental"


def train_rental_models():

    df = pd.read_csv(DATA_PATH)

    features = [
        "BHK", "Size", "Area Type", "City",
        "Furnishing Status", "Bathroom"
    ]

    X = df[features]
    y = df["Rent"]

    numeric_features = ["BHK", "Size", "Bathroom"]
    categorical_features = [
        "Area Type", "City", "Furnishing Status"
    ]

    numeric_transformer = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])

    categorical_transformer = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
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
            n_estimators=100, random_state=42, n_jobs=-1
        ),
        "KNN": KNeighborsRegressor(n_neighbors=5)
    }

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    results = []

    for name, algorithm in algorithms.items():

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

        print(f"\n{name} trained and saved.")

    results_df = pd.DataFrame(results)
    results_df.to_csv(
        MODEL_DIR / "rental_model_results.csv",
        index=False
    )

    print("\n========== RENTAL MODEL COMPARISON ==========")
    print(results_df.to_string(index=False))
    print("\nAll rental models saved successfully!")


if __name__ == "__main__":
    train_rental_models()
