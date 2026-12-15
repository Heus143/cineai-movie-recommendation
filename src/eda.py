
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from scipy import stats
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_PATH = BASE_DIR / "data" / "processed"

OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="darkgrid")


def perform_eda(movies, ratings):
    """
    Perform Exploratory Data Analysis on movie datasets.
    """

    if movies.empty or ratings.empty:
        raise ValueError("Movies or Ratings dataset is empty.")

    print("\n========== EXPLORATORY DATA ANALYSIS ==========")

    # 1. Movie Dataset Analysis
    print("\n1. MOVIE DATASET")
    print("Shape:", movies.shape)
    print("\nDescriptive Statistics:")
    print(movies.describe(include="all"))

    print("\nMissing Values:")
    print(movies.isnull().sum())

    # 2. Ratings Dataset Analysis
    print("\n2. RATINGS DATASET")
    print("Shape:", ratings.shape)
    print("\nDescriptive Statistics:")
    print(ratings.describe())

    print("\nMissing Values:")
    print(ratings.isnull().sum())

    # 3. Rating Distribution
    print("\n3. RATING DISTRIBUTION")

    plt.figure(figsize=(9, 5))

    sns.histplot(
        data=ratings,
        x="rating",
        bins=10,
        kde=True
    )

    plt.title("Movie Rating Distribution")
    plt.xlabel("Rating")
    plt.ylabel("Number of Ratings")
    plt.tight_layout()

    plt.savefig(
        OUTPUT_PATH / "rating_distribution.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    # 4. Genre Analysis
    print("\n4. GENRE ANALYSIS")

    genre_data = (
        movies["genres"]
        .fillna("")
        .str.split("|")
        .explode()
    )

    genre_data = genre_data[genre_data != "(no genres listed)"]
    genre_counts = genre_data.value_counts().head(10)

    print("\nTop 10 Genres:")
    print(genre_counts)

    plt.figure(figsize=(10, 6))

    sns.barplot(
        x=genre_counts.values,
        y=genre_counts.index
    )

    plt.title("Top 10 Movie Genres")
    plt.xlabel("Number of Movies")
    plt.ylabel("Genre")
    plt.tight_layout()

    plt.savefig(
        OUTPUT_PATH / "top_genres.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    # 5. Statistical Analysis
    print("\n5. NORMALITY TEST")

    sample = ratings["rating"].dropna().sample(
        n=min(5000, ratings["rating"].notna().sum()),
        random_state=42
    )

    if len(sample) >= 8:
        result = stats.normaltest(sample)

        print("Test Statistic:", round(result.statistic, 4))
        print("P-value:", round(result.pvalue, 6))

        if result.pvalue < 0.05:
            print("Result: Rating distribution is not normally distributed.")
        else:
            print("Result: No significant evidence against normality.")

    print("\nEDA Completed Successfully!")
    print("Charts saved in:", OUTPUT_PATH)
    print("==============================================")
