
import optuna

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def optimize_tfidf(movies, trials=10):
    """
    Optimize TF-IDF hyperparameters using Optuna.

    Objective:
    Maximize average nearest-neighbor similarity
    across a sample of movies.
    """

    if movies is None or movies.empty:
        raise ValueError("Movies dataset is empty.")

    if "genres" not in movies.columns:
        raise ValueError("Movies dataset must contain genres column.")

    if trials <= 0:
        raise ValueError("Number of trials must be positive.")

    documents = (
        movies["genres"]
        .fillna("")
        .astype(str)
        .str.replace("|", " ", regex=False)
    )

    def objective(trial):

        min_df = trial.suggest_int("min_df", 1, 3)
        ngram_max = trial.suggest_int("ngram_max", 1, 2)

        vectorizer = TfidfVectorizer(
            stop_words="english",
            min_df=min_df,
            ngram_range=(1, ngram_max)
        )

        try:
            matrix = vectorizer.fit_transform(documents)

        except ValueError:
            return 0.0

        if matrix.shape[1] == 0:
            return 0.0

        similarity = cosine_similarity(
            matrix,
            dense_output=False
        )

        scores = []

        sample_size = min(100, similarity.shape[0])

        for i in range(sample_size):

            row = similarity.getrow(i)

            # Exclude the movie itself
            valid_scores = row.data[
                row.indices != i
            ]

            if len(valid_scores) > 0:
                scores.append(valid_scores.max())
            else:
                scores.append(0.0)

        return sum(scores) / len(scores) if scores else 0.0

    study = optuna.create_study(
        direction="maximize"
    )

    study.optimize(
        objective,
        n_trials=trials
    )

    print("\nOPTIMIZATION RESULTS")
    print("--------------------")
    print("Best Parameters:", study.best_params)
    print("Best Similarity Score:", round(study.best_value, 4))

    return study.best_params
