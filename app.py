
import os
import requests

from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

from src.data_loader import load_datasets
from src.data_cleaning import clean_data
from src.recommendation import MovieRecommendation
from src.database import create_database
from src.evaluation import evaluate_recommendations
from src.ai_explanation import generate_explanation

load_dotenv()

app = Flask(__name__)

# =========================================
# APPLICATION CONFIGURATION
# =========================================

movies = None
ratings = None
tags = None
links = None
recommender = None

DATA_READY = False
DATA_ERROR = None

TMDB_API_KEY = os.getenv("TMDB_API_KEY")
TMDB_BASE_URL = "https://api.themoviedb.org/3"
TMDB_IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"

# Cache poster URLs to avoid repeated API calls
poster_cache = {}


# =========================================
# TMDB POSTER HELPER
# =========================================

def get_movie_poster(tmdb_id):
    """
    Fetch movie poster URL using TMDB movie ID.
    """

    if not tmdb_id:
        return None

    try:
        tmdb_id = int(tmdb_id)
    except (ValueError, TypeError):
        return None

    if tmdb_id in poster_cache:
        return poster_cache[tmdb_id]

    if not TMDB_API_KEY:
        return None

    try:
        response = requests.get(
            f"{TMDB_BASE_URL}/movie/{tmdb_id}",
            params={"api_key": TMDB_API_KEY},
            timeout=5
        )

        if response.status_code != 200:
            poster_cache[tmdb_id] = None
            return None

        data = response.json()
        poster_path = data.get("poster_path")

        poster_url = (
            f"{TMDB_IMAGE_BASE_URL}{poster_path}"
            if poster_path else None
        )

        poster_cache[tmdb_id] = poster_url

        return poster_url

    except requests.RequestException as error:
        app.logger.warning(
            "TMDB poster request failed for %s: %s",
            tmdb_id,
            error
        )
        return None


# =========================================
# INITIALIZE APPLICATION
# =========================================

def initialize_application():
    global movies, ratings, tags, links
    global recommender, DATA_READY, DATA_ERROR

    try:
        print("\nInitializing CineAI...")

        movies, ratings, tags, links = load_datasets()

        movies, ratings, tags = clean_data(
            movies,
            ratings,
            tags
        )

        if movies.empty or ratings.empty:
            raise ValueError(
                "Movies or ratings dataset is empty."
            )

        # Optional Optuna optimization
        best_params = None

        if os.getenv(
            "ENABLE_OPTUNA", "false"
        ).lower() == "true":

            from src.optimization import optimize_tfidf

            best_params = optimize_tfidf(
                movies,
                trials=10
            )

        # Train recommendation model with TMDB IDs
        recommender = MovieRecommendation(
            best_params=best_params
        )

        recommender.train(
            movies,
            tags,
            links
        )

        DATA_READY = True
        DATA_ERROR = None

        print("\nCineAI initialized successfully!")
        print("Movies:", len(movies))
        print("Ratings:", len(ratings))
        print("Tags:", len(tags))
        print("TMDB API configured:", bool(TMDB_API_KEY))
        print("Model training completed!")

    except Exception as error:
        DATA_READY = False
        DATA_ERROR = str(error)

        app.logger.exception(
            "Application initialization failed"
        )


initialize_application()


# =========================================
# HELPER FUNCTION
# =========================================

def check_data():

    if not DATA_READY:
        return jsonify({
            "success": False,
            "error": DATA_ERROR or "Dataset unavailable"
        }), 503

    return None


# =========================================
# HOME PAGE
# =========================================

@app.route("/")
def home():

    if not DATA_READY:
        return render_template(
            "index.html",
            error=DATA_ERROR,
            stats=None,
            movie_titles=[]
        )

    stats = {
        "movies": int(len(movies)),
        "ratings": int(len(ratings)),
        "users": int(ratings["userId"].nunique()),
        "average": round(
            float(ratings["rating"].mean()), 2
        )
    }

    return render_template(
        "index.html",
        error=None,
        stats=stats,
        movie_titles=movies["title"].tolist()
    )


# =========================================
# GET MOVIE ID
# =========================================

@app.route("/api/movie-id", methods=["POST"])
def get_movie_id():

    unavailable = check_data()

    if unavailable:
        return unavailable

    data = request.get_json(silent=True) or {}
    title = data.get("title")

    if not isinstance(title, str) or not title.strip():
        return jsonify({
            "success": False,
            "error": "Valid movie title is required."
        }), 400

    match = movies[movies["title"] == title.strip()]

    if match.empty:
        return jsonify({
            "success": False,
            "error": "Movie not found."
        }), 404

    return jsonify({
        "success": True,
        "movie_id": int(match.iloc[0]["movieId"])
    })


# =========================================
# MOVIE RECOMMENDATIONS WITH POSTERS
# =========================================

@app.route("/api/recommend", methods=["POST"])
def recommend():

    unavailable = check_data()

    if unavailable:
        return unavailable

    data = request.get_json(silent=True) or {}

    try:
        movie_id = int(data.get("movie_id"))
        number = int(data.get("number", 10))

        if not 1 <= number <= 20:
            raise ValueError(
                "Number must be between 1 and 20."
            )

        results = recommender.recommend(
            movie_id,
            number
        )

        recommendations = []

        for _, row in results.iterrows():

            tmdb_id = row.get("tmdbId")

            if tmdb_id is not None:
                try:
                    if not __import__("pandas").isna(tmdb_id):
                        tmdb_id = int(tmdb_id)
                    else:
                        tmdb_id = None
                except (ValueError, TypeError):
                    tmdb_id = None

            poster_url = get_movie_poster(tmdb_id)

            recommendations.append({
                "movieId": int(row["movieId"]),
                "title": str(row["title"]),
                "genres": str(row["genres"]),
                "tmdbId": tmdb_id,
                "poster_url": poster_url,
                "similarity_score": float(
                    row["similarity_score"]
                )
            })

        return jsonify({
            "success": True,
            "recommendations": recommendations
        })

    except (ValueError, TypeError) as error:

        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception:

        app.logger.exception(
            "Movie recommendation failed"
        )

        return jsonify({
            "success": False,
            "error": "Recommendations could not be generated."
        }), 500

    
# =========================================
# MOVIE DETAILS - TMDB API
# =========================================

@app.route("/api/movie-details/<int:tmdb_id>", methods=["GET"])
def movie_details(tmdb_id):

    if not TMDB_API_KEY:
        return jsonify({
            "success": False,
            "error": "TMDB API key is not configured."
        }), 500

    try:
        response = requests.get(
            f"{TMDB_BASE_URL}/movie/{tmdb_id}",
            params={
                "api_key": TMDB_API_KEY
            },
            timeout=10
        )

        if response.status_code == 404:
            return jsonify({
                "success": False,
                "error": "Movie details not found."
            }), 404

        response.raise_for_status()

        movie = response.json()

        poster_path = movie.get("poster_path")

        return jsonify({
            "success": True,
            "title": movie.get("title"),
            "overview": movie.get("overview"),
            "poster": (
                f"{TMDB_IMAGE_BASE_URL}{poster_path}"
                if poster_path else None
            ),
            "release_date": movie.get("release_date"),
            "rating": movie.get("vote_average"),
            "runtime": movie.get("runtime"),
            "genres": [
                genre.get("name")
                for genre in movie.get("genres", [])
            ],
            "language": movie.get("original_language"),
            "status": movie.get("status")
        })

    except requests.RequestException:
        app.logger.exception("TMDB movie details request failed")

        return jsonify({
            "success": False,
            "error": "Unable to fetch movie details. Please try again."
        }), 503

# =========================================
# DATA ANALYTICS
# =========================================

@app.route("/api/analytics", methods=["GET"])
def analytics():

    unavailable = check_data()

    if unavailable:
        return unavailable

    try:
        genre_counts = (
            movies["genres"]
            .fillna("")
            .str.split("|")
            .explode()
        )

        genre_counts = (
            genre_counts[
                (genre_counts != "") &
                (genre_counts != "(no genres listed)")
            ]
            .value_counts()
            .head(10)
        )

        database_summary = create_database(ratings)
        database_data = database_summary.iloc[0].to_dict()

        database_data = {
            "total_ratings": int(database_data["total_ratings"]),
            "total_users": int(database_data["total_users"]),
            "total_movies": int(database_data["total_movies"]),
            "average_rating": float(database_data["average_rating"])
        }

        genres_data = {
            str(name): int(count)
            for name, count in genre_counts.items()
        }

        return jsonify({
            "success": True,
            "database": database_data,
            "genres": genres_data
        })

    except Exception:

        app.logger.exception("Analytics failed")

        return jsonify({
            "success": False,
            "error": "Analytics could not be generated."
        }), 500


# =========================================
# MODEL EVALUATION
# =========================================

@app.route("/api/evaluate", methods=["GET"])
def evaluate():

    unavailable = check_data()

    if unavailable:
        return unavailable

    try:
        result = evaluate_recommendations(
            recommender,
            ratings,
            k=10
        )

        return jsonify({
            "success": True,
            **result
        })

    except Exception:

        app.logger.exception(
            "Model evaluation failed"
        )

        return jsonify({
            "success": False,
            "error": "Model evaluation failed."
        }), 500


# =========================================
# GEMINI AI EXPLANATION
# =========================================

@app.route("/api/explain", methods=["POST"])
def explain():

    unavailable = check_data()

    if unavailable:
        return unavailable

    data = request.get_json(silent=True) or {}
    movie_title = data.get("movie_title")

    if not isinstance(movie_title, str) or not movie_title.strip():
        return jsonify({
            "success": False,
            "error": "Movie title is required."
        }), 400

    movie_title = movie_title.strip()

    movie = movies[movies["title"] == movie_title]

    if movie.empty:
        return jsonify({
            "success": False,
            "error": "Movie not found."
        }), 404

    try:
        movie_id = int(movie.iloc[0]["movieId"])

        results = recommender.recommend(
            movie_id,
            10
        )

        explanation = generate_explanation(
            movie_title,
            results
        )

        return jsonify({
            "success": True,
            "explanation": explanation
        })

    except Exception:

        app.logger.exception(
            "AI explanation failed"
        )

        return jsonify({
            "success": False,
            "error": "AI explanation could not be generated."
        }), 500


# =========================================
# HEALTH CHECK
# =========================================

@app.route("/api/health", methods=["GET"])
def health():

    return jsonify({
        "status": "healthy" if DATA_READY else "unavailable",
        "dataset_ready": DATA_READY
    }), 200 if DATA_READY else 503


# =========================================
# ERROR HANDLERS
# =========================================

@app.errorhandler(404)
def not_found(error):

    return jsonify({
        "success": False,
        "error": "Requested resource not found."
    }), 404


@app.errorhandler(405)
def method_not_allowed(error):

    return jsonify({
        "success": False,
        "error": "HTTP method not allowed."
    }), 405


# =========================================
# APPLICATION ENTRY POINT
# =========================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
