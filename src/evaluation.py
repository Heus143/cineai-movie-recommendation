
def evaluate_recommendations(recommender, ratings, k=10):
    """
    Evaluate the recommendation system using Hit Rate@K.

    For each user:
    - Use the second-last rated movie as the query.
    - Use the last rated movie as the test target.
    - Check whether the target appears in top-K recommendations.
    """

    if ratings is None or ratings.empty:
        raise ValueError("Ratings dataset is empty.")

    if k <= 0:
        raise ValueError("k must be greater than zero.")

    required_columns = {"userId", "movieId", "timestamp"}
    missing_columns = required_columns - set(ratings.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    hits = 0
    evaluated = 0
    skipped = 0

    for user_id, group in ratings.groupby("userId"):

        group = group.dropna(
            subset=["movieId", "timestamp"]
        )

        if len(group) < 2:
            skipped += 1
            continue

        group = group.sort_values("timestamp")

        query_movie = int(group.iloc[-2]["movieId"])
        target_movie = int(group.iloc[-1]["movieId"])

        if query_movie not in recommender.movie_indices:
            skipped += 1
            continue

        if target_movie not in recommender.movie_indices:
            skipped += 1
            continue

        recommendations = recommender.recommend(
            query_movie,
            number=k
        )

        if recommendations is None or recommendations.empty:
            skipped += 1
            continue

        recommended_ids = set(
            recommendations["movieId"].astype(int)
        )

        if target_movie in recommended_ids:
            hits += 1

        evaluated += 1

    hit_rate = hits / evaluated if evaluated > 0 else 0

    return {
        "users_evaluated": evaluated,
        "hits": hits,
        "skipped_users": skipped,
        "hit_rate_at_k": round(hit_rate, 4),
        "hit_rate_percentage": round(hit_rate * 100, 2)
    }
