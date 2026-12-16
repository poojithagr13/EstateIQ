
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from sklearn.cluster import KMeans, DBSCAN
from sklearn.metrics import silhouette_score
import joblib

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = BASE_DIR / "data" / "processed" / "selling_clustering_data.csv"
MODEL_DIR = BASE_DIR / "models" / "selling"
OUTPUT_DIR = BASE_DIR / "outputs" / "graphs"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load prepared dataset
df = pd.read_csv(DATA_PATH)

print("Dataset loaded:", df.shape)

# ---------------- K-MEANS ----------------

print("\nTraining K-Means...")

kmeans = KMeans(
    n_clusters=3,
    random_state=42,
    n_init=10
)

df["KMeans_Cluster"] = kmeans.fit_predict(df)

joblib.dump(kmeans, MODEL_DIR / "kmeans_model.pkl")

# Calculate silhouette score on a sample
kmeans_sample = df.sample(
    n=min(5000, len(df)),
    random_state=42
)

kmeans_score = silhouette_score(
    kmeans_sample.drop(columns=["KMeans_Cluster"]),
    kmeans_sample["KMeans_Cluster"]
)

print("K-Means completed!")
print("Number of clusters:", 3)
print("Silhouette Score:", round(kmeans_score, 4))

# Save K-Means results
df.to_csv(
    BASE_DIR / "data" / "processed" / "kmeans_clustered_data.csv",
    index=False
)

# ---------------- DBSCAN ----------------

print("\nTraining DBSCAN on a representative sample...")

# DBSCAN is run on a smaller sample to control memory usage
sample = df.drop(columns=["KMeans_Cluster"]).sample(
    n=min(3000, len(df)),
    random_state=42
).copy()

dbscan = DBSCAN(
    eps=0.5,
    min_samples=10
)

sample["DBSCAN_Cluster"] = dbscan.fit_predict(
    sample.drop(columns=[], errors="ignore")
)

# Save DBSCAN model and results
joblib.dump(dbscan, MODEL_DIR / "dbscan_model.pkl")

sample.to_csv(
    BASE_DIR / "data" / "processed" / "dbscan_clustered_sample.csv",
    index=False
)

clusters = set(sample["DBSCAN_Cluster"])
number_of_clusters = len(clusters - {-1})
noise_count = (sample["DBSCAN_Cluster"] == -1).sum()

print("DBSCAN completed!")
print("Clusters found:", number_of_clusters)
print("Noise records:", noise_count)

# Silhouette score only when at least two valid clusters exist
valid = sample["DBSCAN_Cluster"] != -1
labels = sample.loc[valid, "DBSCAN_Cluster"]
values = sample.loc[valid].drop(columns=["DBSCAN_Cluster"])

if labels.nunique() >= 2:
    dbscan_score = silhouette_score(values, labels)
    print("DBSCAN Silhouette Score:", round(dbscan_score, 4))
else:
    print("DBSCAN Silhouette Score: Not available (fewer than 2 non-noise clusters).")

print("\nALL CLUSTERING EXPERIMENTS COMPLETED!")
print("K-Means model:", MODEL_DIR / "kmeans_model.pkl")
print("DBSCAN model:", MODEL_DIR / "dbscan_model.pkl")
