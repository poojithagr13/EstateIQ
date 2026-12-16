
import pandas as pd
from pathlib import Path
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_PATH = BASE_DIR / "data" / "processed" / "selling_model_data.csv"
OUTPUT_PATH = BASE_DIR / "data" / "processed" / "selling_clustering_data.csv"

# Load dataset
df = pd.read_csv(INPUT_PATH, low_memory=False)

# Candidate numerical features
features = [
    "Amount(in rupees)",
    "Bathroom",
    "Balcony",
    "Carpet Area",
    "Super Area"
]

# Keep only columns that exist
features = [col for col in features if col in df.columns]
data = df[features].copy()

# Convert values to numeric
for col in features:
    data[col] = pd.to_numeric(data[col], errors="coerce")

# Replace infinite values
data = data.replace([float("inf"), float("-inf")], float("nan"))

# Remove columns with no usable values
data = data.dropna(axis=1, how="all")

if data.shape[1] < 2:
    raise ValueError("Not enough valid numerical features for clustering.")

# Fill missing values
imputer = SimpleImputer(strategy="median")
imputed = imputer.fit_transform(data)

# Standardize features
scaler = StandardScaler()
scaled = scaler.fit_transform(imputed)

# Save separate clustering dataset
result = pd.DataFrame(scaled, columns=data.columns)
result.to_csv(OUTPUT_PATH, index=False)

print("\nCLUSTERING PREPROCESSING COMPLETED!")
print("Original records:", len(df))
print("Processed records:", len(result))
print("Features used:", data.columns.tolist())
print("Final dataset shape:", result.shape)
print("Saved to:", OUTPUT_PATH)
