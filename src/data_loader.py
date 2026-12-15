
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "raw"


def load_datasets():
    """
    Load and validate MovieLens datasets.
    """

    required_files = {
        "movies": DATA_PATH / "movies.csv",
        "ratings": DATA_PATH / "ratings.csv",
        "tags": DATA_PATH / "tags.csv",
        "links": DATA_PATH / "links.csv"
    }

    # Check dataset files
    for name, file_path in required_files.items():
        if not file_path.exists():
            raise FileNotFoundError(
                f"Required dataset not found: {file_path}"
            )

    # Load CSV files
    movies = pd.read_csv(required_files["movies"])
    ratings = pd.read_csv(required_files["ratings"])
    tags = pd.read_csv(required_files["tags"])
    links = pd.read_csv(required_files["links"])

    # Validate required columns
    expected_columns = {
        "movies": ["movieId", "title", "genres"],
        "ratings": ["userId", "movieId", "rating"],
        "tags": ["userId", "movieId", "tag"],
        "links": ["movieId", "imdbId", "tmdbId"]
    }

    datasets = {
        "movies": movies,
        "ratings": ratings,
        "tags": tags,
        "links": links
    }

    for name, df in datasets.items():
        missing = set(expected_columns[name]) - set(df.columns)

        if missing:
            raise ValueError(
                f"{name}.csv is missing columns: {missing}"
            )

    # Clean movie IDs
    movies["movieId"] = pd.to_numeric(
        movies["movieId"], errors="coerce"
    )

    ratings["movieId"] = pd.to_numeric(
        ratings["movieId"], errors="coerce"
    )

    tags["movieId"] = pd.to_numeric(
        tags["movieId"], errors="coerce"
    )

    links["movieId"] = pd.to_numeric(
        links["movieId"], errors="coerce"
    )

    # Clean TMDB IDs
    links["tmdbId"] = pd.to_numeric(
        links["tmdbId"], errors="coerce"
    ).astype("Int64")

    # Remove invalid essential records
    movies = movies.dropna(
        subset=["movieId", "title"]
    ).copy()

    ratings = ratings.dropna(
        subset=["userId", "movieId", "rating"]
    ).copy()

    tags = tags.dropna(
        subset=["movieId", "tag"]
    ).copy()

    links = links.dropna(
        subset=["movieId"]
    ).copy()

    # Remove duplicate movie links
    links = links.drop_duplicates(
        subset=["movieId"]
    ).reset_index(drop=True)

    # Reset indexes
    movies = movies.reset_index(drop=True)
    ratings = ratings.reset_index(drop=True)
    tags = tags.reset_index(drop=True)

    print("\nDATASETS LOADED SUCCESSFULLY!")
    print("--------------------------------")
    print("Movies:", movies.shape)
    print("Ratings:", ratings.shape)
    print("Tags:", tags.shape)
    print("Links:", links.shape)
    print(
        "Movies with TMDB IDs:",
        links["tmdbId"].notna().sum()
    )
    print("--------------------------------")

    return movies, ratings, tags, links


if __name__ == "__main__":

    try:
        movies, ratings, tags, links = load_datasets()

    except (FileNotFoundError, ValueError) as error:
        print("Dataset Loading Error:", error)
