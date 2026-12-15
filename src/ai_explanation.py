
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()


def generate_explanation(movie, recommendations):
    """
    Generate an AI-based explanation for movie recommendations.
    """

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return (
            "Gemini API key is not configured. "
            "Recommendations are based on movie genres and tags."
        )

    if recommendations is None or recommendations.empty:
        return "No recommendations available to explain."

    try:
        client = genai.Client(api_key=api_key)

        titles = recommendations["title"].dropna().tolist()

        if not titles:
            return "No valid movie titles available for explanation."

        prompt = f"""
        Explain the following movie recommendations.

        Selected Movie: {movie}

        Recommended Movies: {titles}

        Provide exactly 3 short, professional bullet points.
        Focus on genre similarity and tag similarity.
        Use only the information provided.
        Do not invent movie details.
        """

        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
            contents=prompt
        )

        if response.text:
            return response.text.strip()

        return "AI explanation could not be generated."

    except Exception as error:
        print(f"Gemini API Error: {error}")
        return (
            "AI explanation is temporarily unavailable. "
            "Movie recommendations are still available."
        )
