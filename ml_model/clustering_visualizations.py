
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs" / "graphs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

features = [
    "Amount(in rupees)",
    "Bathroom",
    "Balcony"
]

# K-Means visualization
kmeans = pd.read_csv(DATA_DIR / "kmeans_clustered_data.csv")
kmeans_sample = kmeans.sample(
    n=min(5000, len(kmeans)),
    random_state=42
)

fig = plt.figure(figsize=(10, 7))
ax = fig.add_subplot(111, projection="3d")

scatter = ax.scatter(
    kmeans_sample[features[0]],
    kmeans_sample[features[1]],
    kmeans_sample[features[2]],
    c=kmeans_sample["KMeans_Cluster"],
    cmap="viridis",
    alpha=0.5,
    s=8
)

ax.set_title("K-Means Property Clustering")
ax.set_xlabel("Selling Price (Standardized)")
ax.set_ylabel("Bathrooms (Standardized)")
ax.set_zlabel("Balconies (Standardized)")

fig.colorbar(scatter, ax=ax, label="Cluster")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "kmeans_clustering.png", dpi=300)
plt.close()

# DBSCAN visualization
dbscan = pd.read_csv(DATA_DIR / "dbscan_clustered_sample.csv")

fig = plt.figure(figsize=(10, 7))
ax = fig.add_subplot(111, projection="3d")

scatter = ax.scatter(
    dbscan[features[0]],
    dbscan[features[1]],
    dbscan[features[2]],
    c=dbscan["DBSCAN_Cluster"],
    cmap="tab20",
    alpha=0.6,
    s=10
)

ax.set_title("DBSCAN Property Clustering")
ax.set_xlabel("Selling Price (Standardized)")
ax.set_ylabel("Bathrooms (Standardized)")
ax.set_zlabel("Balconies (Standardized)")

fig.colorbar(scatter, ax=ax, label="Cluster (-1 = Noise)")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "dbscan_clustering.png", dpi=300)
plt.close()

print("Clustering graphs generated successfully!")
print("Saved:")
print(OUTPUT_DIR / "kmeans_clustering.png")
print(OUTPUT_DIR / "dbscan_clustering.png")
