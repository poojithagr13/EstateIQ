import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

RENTAL_PATH = BASE_DIR / "models" / "rental" / "rental_model_results.csv"
SELLING_PATH = BASE_DIR / "models" / "selling" / "selling_model_results.csv"

OUTPUT_DIR = BASE_DIR / "outputs" / "reports"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

rental = pd.read_csv(RENTAL_PATH)
selling = pd.read_csv(SELLING_PATH)

rental["Prediction Type"] = "Rental Price"
selling["Prediction Type"] = "Selling Price"

combined = pd.concat([rental, selling], ignore_index=True)

combined = combined[
    ["Prediction Type", "Algorithm", "MAE", "MSE", "RMSE", "R2 Score"]
]

combined.to_csv(
    OUTPUT_DIR / "ml_evaluation_report.csv",
    index=False
)

print("\n========== ESTATEIQ ML EVALUATION REPORT ==========")
print(combined.to_string(index=False))

print("\nReport saved successfully!")
print(OUTPUT_DIR / "ml_evaluation_report.csv")