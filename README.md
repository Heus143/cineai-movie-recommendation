
# 🎬 CineAI – AI-Powered Movie Recommendation System

CineAI is an AI-powered movie recommendation platform that recommends similar movies based on genres and user-generated tags using Machine Learning and Natural Language Processing.

The platform combines **TF-IDF Vectorization, Cosine Similarity, DuckDB Analytics, Optuna Optimization, and Google Gemini AI** to deliver personalized movie recommendations, data insights, and AI-generated explanations.

## 🚀 Features

- Content-Based Movie Recommendations
- TF-IDF Feature Extraction
- Cosine Similarity Calculation
- Movie Genre and Tag Analysis
- Exploratory Data Analysis (EDA)
- Statistical Analysis using SciPy
- DuckDB SQL Analytics
- Optuna Hyperparameter Optimization
- Recommendation Model Evaluation using Hit Rate@K
- AI-Generated Explanations using Google Gemini API
- Interactive Flask Web Application
- Responsive Dark-Themed User Interface
- Movie Poster Integration using TMDB
- Cloud Deployment using Vercel

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend | Flask, REST API |
| Frontend | HTML, CSS, JavaScript, Bootstrap |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Natural Language Processing | TF-IDF |
| Similarity Algorithm | Cosine Similarity |
| Database & SQL Analytics | DuckDB |
| Data Visualization | Matplotlib, Seaborn, Plotly |
| Statistical Analysis | SciPy, Statsmodels |
| Hyperparameter Optimization | Optuna |
| Generative AI | Google Gemini API |
| Movie Poster API | TMDB API |
| Deployment | Vercel |
| Production Server | Vercel Python Runtime |

## 📂 Project Structure

```text
cineai-movie-recommendation/
│
├── data/
│   ├── raw/
│   │   ├── movies.csv
│   │   ├── ratings.csv
│   │   ├── tags.csv
│   │   └── links.csv
│   │
│   └── processed/
│
├── src/
│   ├── __init__.py
│   ├── ai_explanation.py
│   ├── data_cleaning.py
│   ├── data_loader.py
│   ├── database.py
│   ├── eda.py
│   ├── evaluation.py
│   ├── optimization.py
│   └── recommendation.py
│
├── templates/
│   └── index.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   │
│   └── js/
│       └── app.js
│
├── app.py
├── requirements.txt
├── requirements-analytics.txt
├── vercel.json
├── .env
├── .gitignore
└── README.md
```

## 📊 Dataset

This project uses the **MovieLens Latest Small Dataset**.

Dataset source:  
https://grouplens.org/datasets/movielens/latest/

Download and extract the following CSV files into the `data/raw/` directory:

- `movies.csv`
- `ratings.csv`
- `tags.csv`
- `links.csv`

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Heus143/cineai-movie-recommendation.git

cd cineai-movie-recommendation
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

**Windows:**

```bash
venv\Scripts\activate
```

**Mac/Linux:**

```bash
source venv/bin/activate
```

### 4. Install Dependencies

Install the application dependencies:

```bash
pip install -r requirements.txt
```

Install additional analytics and optimization libraries when required:

```bash
pip install -r requirements-analytics.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root directory.

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
TMDB_API_KEY=your_tmdb_api_key
ENABLE_OPTUNA=false
```

**Environment Variables:**

| Variable | Description |
|---|---|
| `GEMINI_API_KEY` | Google Gemini API key |
| `GEMINI_MODEL` | Gemini model name |
| `TMDB_API_KEY` | TMDB API key for movie posters |
| `ENABLE_OPTUNA` | Enable or disable Optuna optimization |

**Note:** Gemini API integration is optional. The application provides a fallback explanation when the API key is unavailable. TMDB integration requires a valid API key for poster retrieval.

Never commit your `.env` file or expose API keys publicly.

### 6. Run the Application

```bash
python app.py
```

Open the application in your browser:

http://127.0.0.1:5000

## 🧠 Recommendation Methodology

CineAI implements a **Content-Based Filtering** approach using movie genres and user-generated tags.

### Step 1: Data Preparation

Movie genres and user-generated tags are cleaned and combined to create text-based movie features.

### Step 2: TF-IDF Vectorization

TF-IDF (Term Frequency–Inverse Document Frequency) converts movie features into numerical vectors.

### Step 3: Cosine Similarity

Cosine Similarity calculates the similarity between movie feature vectors.

### Step 4: Recommendation Generation

The system identifies movies with the highest similarity scores and generates Top-K recommendations.

## 📈 Data Analytics

DuckDB is used to perform SQL-based analytical operations.

Key metrics include:

- Total number of movies
- Total number of ratings
- Total number of users
- Average movie rating
- Movie genre distribution
- Rating statistics

Additional exploratory and statistical analysis is supported through Pandas, NumPy, Matplotlib, Seaborn, Plotly, SciPy, and Statsmodels.

## ⚡ Hyperparameter Optimization

Optuna is included as an optional optimization component to experiment with recommendation model parameters.

Optimization can be enabled through:

```env
ENABLE_OPTUNA=true
```

Keep it disabled when optimization is not required.

## 🤖 Generative AI Integration

Google Gemini API is integrated to generate explanations for movie recommendations.

The AI explanation uses recommendation information supplied by the recommendation engine to describe relevant genre and tag similarities.

## 🧪 Model Evaluation

The project includes a **Hit Rate@K** evaluation function.

It checks whether a user's selected test movie appears among the Top-K recommendations generated from a previous movie.

**Evaluation limitation:** The current implementation is a simplified experiment and does not use a separate chronological training and test split. Therefore, its score should not be interpreted as unbiased unseen-data performance.

## ☁️ Deployment on Vercel

CineAI is deployed using Vercel with its Python runtime.

Deployment steps:

1. Push the project to GitHub.
2. Open https://vercel.com/
3. Import the GitHub repository.
4. Configure the project for the Python Flask application using `vercel.json`.
5. Add the required environment variables in Vercel Project Settings.
6. Deploy the application.

Required production environment variables:

- `GEMINI_API_KEY`
- `GEMINI_MODEL`
- `TMDB_API_KEY`
- `ENABLE_OPTUNA`

The application uses Vercel's Python runtime for deployment.

## 🔐 Security

- API keys are stored in environment variables.
- Sensitive configuration files are excluded using `.gitignore`.
- The `.env` file must never be pushed to GitHub.
- Production secrets should be configured through Vercel Environment Variables.

## 👨‍💻 Author

Developed as an AI and Data Analytics portfolio project.

**Project:** CineAI – AI-Powered Movie Recommendation System

**GitHub:** https://github.com/Heus143/cineai-movie-recommendation

