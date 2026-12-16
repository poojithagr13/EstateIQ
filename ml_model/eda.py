
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs" / "graphs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")


def rental_analysis():

    df = pd.read_csv(DATA_DIR / "cleaned_rental_data.csv")

    print("\n========== RENTAL DATA ANALYSIS ==========")
    print("Dataset shape:", df.shape)
    print("\nRental price statistics:")
    print(df["Rent"].describe())

    plt.figure(figsize=(10, 5))
    sns.histplot(df["Rent"], bins=50, kde=True)
    plt.title("Rental Price Distribution")
    plt.xlabel("Monthly Rent (₹)")
    plt.ylabel("Number of Properties")
    plt.savefig(OUTPUT_DIR / "rental_price_distribution.png")
    plt.close()

    plt.figure(figsize=(10, 5))
    sns.boxplot(x=df["Rent"])
    plt.title("Rental Price Outlier Analysis")
    plt.savefig(OUTPUT_DIR / "rental_price_outliers.png")
    plt.close()

    plt.figure(figsize=(10, 5))
    sns.barplot(data=df, x="City", y="Rent", errorbar=None)
    plt.title("Average Rent by City")
    plt.xticks(rotation=30)
    plt.savefig(OUTPUT_DIR / "rent_by_city.png")
    plt.close()

    print("Rental analysis graphs saved!")


def selling_analysis():

    df = pd.read_csv(DATA_DIR / "cleaned_selling_data.csv")

    print("\n========== SELLING DATA ANALYSIS ==========")
    print("Dataset shape:", df.shape)
    print("\nSelling price statistics:")
    print(df["Amount(in rupees)"].describe())

    plt.figure(figsize=(10, 5))
    sns.histplot(df["Amount(in rupees)"], bins=50, kde=True)
    plt.title("Selling Price Distribution")
    plt.xlabel("Selling Price (₹)")
    plt.ylabel("Number of Properties")
    plt.savefig(OUTPUT_DIR / "selling_price_distribution.png")
    plt.close()

    plt.figure(figsize=(10, 5))
    sns.boxplot(x=df["Amount(in rupees)"])
    plt.title("Selling Price Outlier Analysis")
    plt.savefig(OUTPUT_DIR / "selling_price_outliers.png")
    plt.close()

    plt.figure(figsize=(10, 5))
    top_locations = df["location"].value_counts().head(10).index
    location_data = df[df["location"].isin(top_locations)]

    sns.barplot(
        data=location_data,
        x="location",
        y="Amount(in rupees)",
        errorbar=None
    )

    plt.title("Average Selling Price by Top Locations")
    plt.xticks(rotation=45)
    plt.savefig(OUTPUT_DIR / "selling_price_by_location.png")
    plt.close()

    print("Selling analysis graphs saved!")


if __name__ == "__main__":

    rental_analysis()
    selling_analysis()

    print("\nEDA COMPLETED SUCCESSFULLY!")
    print("Graphs saved in:", OUTPUT_DIR)
