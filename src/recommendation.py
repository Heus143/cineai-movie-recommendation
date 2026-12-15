
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class MovieRecommendation:

    def __init__(self, best_params=None):
        self.movies = None
        self.tfidf_matrix = None
        self.vectorizer = None
        self.movie_indices = {}
        self.best_params = best_params or {}

    def train(self, movies, tags, links=None):
        """
        Train content-based movie recommendation model.
        """

        if movies is None or movies.empty:
            raise ValueError("Movies dataset is empty.")

        required_movie_columns = {"movieId", "title", "genres"}
        missing = required_movie_columns - set(movies.columns)

        if missing:
            raise ValueError(
                f"Movies dataset missing columns: {missing}"
            )

        if tags is None:
            tags = pd.DataFrame(columns=["movieId", "tag"])

        required_tag_columns = {"movieId", "tag"}
        missing = required_tag_columns - set(tags.columns)

        if missing:
            raise ValueError(
                f"Tags dataset missing columns: {missing}"
            )

        # Prepare movie data
        self.movies = (
            movies.copy()
            .dropna(subset=["movieId", "title"])
            .drop_duplicates(subset=["movieId"])
            .reset_index(drop=True)
        )

        if self.movies.empty:
            raise ValueError("No valid movies available.")

        # Merge TMDB IDs
        self.movies["tmdbId"] = pd.Series(
            pd.NA, index=self.movies.index, dtype="Int64"
        )

        if links is not None and not links.empty:

            required_link_columns = {"movieId", "tmdbId"}
            missing = required_link_columns - set(links.columns)

            if missing:
                raise ValueError(
                    f"Links dataset missing columns: {missing}"
                )

            tmdb_links = links[
                ["movieId", "tmdbId"]
            ].copy()

            tmdb_links["tmdbId"] = pd.to_numeric(
                tmdb_links["tmdbId"],
                errors="coerce"
            ).astype("Int64")

            tmdb_links = (
                tmdb_links
                .dropna(subset=["movieId"])
                .drop_duplicates(subset=["movieId"])
            )

            self.movies = self.movies.merge(
                tmdb_links,
                on="movieId",
                how="left",
                suffixes=("", "_link")
            )

            self.movies["tmdbId"] = (
                self.movies["tmdbId_link"]
                .combine_first(self.movies["tmdbId"])
                .astype("Int64")
            )

            self.movies.drop(
                columns=["tmdbId_link"],
                inplace=True
            )

        # Prepare tags
        tag_data = (
            tags.dropna(subset=["movieId", "tag"])
            .groupby("movieId")["tag"]
            .apply(
                lambda values: " ".join(
                    values.astype(str).str.strip()
                )
            )
            .to_dict()
        )

        self.movies["tag_text"] = (
            self.movies["movieId"]
            .map(tag_data)
            .fillna("")
        )

        # Clean genres
        self.movies["genres"] = (
            self.movies["genres"]
            .fillna("")
            .astype(str)
            .str.replace("|", " ", regex=False)
        )

        # Combine genres and tags
        self.movies["features"] = (
            self.movies["genres"] + " " +
            self.movies["tag_text"]
        ).str.strip()

        # Handle movies without features
        empty_features = self.movies["features"] == ""

        self.movies.loc[empty_features, "features"] = (
            self.movies.loc[empty_features, "movieId"]
            .apply(lambda movie_id: f"unknownmovie{movie_id}")
        )

        # TF-IDF vectorization
        min_df = self.best_params.get("min_df", 1)
        ngram_max = self.best_params.get("ngram_max", 2)

        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            min_df=min_df,
            ngram_range=(1, ngram_max)
        )

        self.tfidf_matrix = self.vectorizer.fit_transform(
            self.movies["features"]
        )

        # Movie ID to matrix row mapping
        self.movie_indices = {
            int(movie_id): index
            for index, movie_id in enumerate(
                self.movies["movieId"]
            )
        }

        print("Recommendation model trained successfully!")
        print("Total movies:", len(self.movies))
        print("TF-IDF features:", self.tfidf_matrix.shape[1])
        print(
            "Movies with TMDB IDs:",
            self.movies["tmdbId"].notna().sum()
        )

        return self

    def recommend(self, movie_id, number=10):
        """
        Recommend similar movies using cosine similarity.
        """

        movie_id = int(movie_id)

        if number <= 0:
            raise ValueError(
                "Number of recommendations must be positive."
            )

        if movie_id not in self.movie_indices:
            raise ValueError("Movie not found!")

        index = self.movie_indices[movie_id]

        # Calculate cosine similarity
        scores = cosine_similarity(
            self.tfidf_matrix[index],
            self.tfidf_matrix,
            dense_output=True
        ).ravel()

        # Exclude selected movie
        scores[index] = -1

        # Get top similar movies
        top_indices = scores.argsort()[::-1][:number]

        result = self.movies.iloc[top_indices][
            ["movieId", "title", "genres", "tmdbId"]
        ].copy()

        result["similarity_score"] = scores[top_indices]

        result["tmdbId"] = pd.to_numeric(
            result["tmdbId"],
            errors="coerce"
        ).astype("Int64")

        return result.reset_index(drop=True)
