
# 🎬 CineAI – AI-Powered Movie Recommendation System

CineAI is an AI-powered movie recommendation platform that suggests similar movies based on genres and user-generated tags using Machine Learning and Natural Language Processing.

The application combines TF-IDF Vectorization, Cosine Similarity, DuckDB Analytics, Optuna Optimization, and Google Gemini AI to deliver intelligent movie recommendations and explanations.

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
- AI-Generated Explanations using Gemini API
- Interactive Flask Web Application
- Responsive Dark-Themed User Interface
- Render Cloud Deployment Support

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend | Flask, REST API |
| Frontend | HTML, CSS, JavaScript, Bootstrap |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| NLP | TF-IDF |
| Similarity Algorithm | Cosine Similarity |
| Database / SQL | DuckDB |
| Visualization | Matplotlib, Seaborn, Plotly |
| Statistical Analysis | SciPy, Statsmodels |
| Hyperparameter Optimization | Optuna |
| Generative AI | Google Gemini API |
| Deployment | Render |
| Server | Gunicorn |

## 📂 Project Structure

```text
ai-movie-recommendation/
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
├── render.yaml
├── .env
├── .gitignore
└── README.md
```

## 📊 Dataset

This project uses the MovieLens Latest Small dataset.

Dataset source:

https://grouplens.org/datasets/movielens/latest/

Download the ZIP file and extract the following CSV files into `data/raw/`:

- movies.csv
- ratings.csv
- tags.csv
- links.csv

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd ai-movie-recommendation
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows:

```bash
venv\Scripts\activate
```

Mac/Linux:

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
ENABLE_OPTUNA=false
```

Gemini API key is optional. Without it, the application provides a fallback explanation.

Never upload `.env` to GitHub.

### 6. Run the application

```bash
python app.py
```

Open your browser:

http://127.0.0.1:5000

## 🧠 Recommendation Methodology

CineAI uses a content-based filtering approach.

### Step 1: Data Preparation

Movie genres and user-generated tags are cleaned and combined into a single text feature.

### Step 2: TF-IDF Vectorization

TF-IDF converts movie descriptions into numerical feature vectors.

### Step 3: Cosine Similarity

Cosine Similarity measures the similarity between movie feature vectors.

### Step 4: Recommendation Generation

The system identifies the most similar movies and returns the Top-K recommendations.

## 📈 Analytics

DuckDB is used to generate:

- Total number of ratings
- Total number of users
- Total number of movies rated
- Average movie rating

Additional analysis includes genre distribution and rating statistics.

## 🤖 Generative AI Integration

Google Gemini API generates short explanations for movie recommendations.

The explanation focuses on genre and tag similarities using the information supplied by the recommendation engine.

## 🧪 Model Evaluation

The project includes a Hit Rate@K evaluation function.

It checks whether a user's selected test movie appears in the Top-K recommendations generated from a previous movie.

Note: The current evaluation implementation is a simplified experiment and does not yet use a separate chronological training and test split. Its score should not be interpreted as unbiased unseen-data performance.

## ☁️ Deployment on Render

1. Push the project to GitHub.
2. Open https://render.com/
3. Select New → Blueprint.
4. Connect your GitHub repository.
5. Render reads the `render.yaml` configuration.
6. Add your `GEMINI_API_KEY` as an environment variable.
7. Deploy the application.

The application uses Gunicorn as its production WSGI server.

## 🔐 Environment Variables

| Variable | Description |
|---|---|
| GEMINI_API_KEY | Google Gemini API key |
| GEMINI_MODEL | Gemini model name |
| ENABLE_OPTUNA | Enable or disable Optuna optimization |

## 👨‍💻 Author

Developed as an AI and Data Analytics portfolio project.

## 📄 License

This project is intended for educational and portfolio purposes.
