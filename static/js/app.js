
const movieSelect = document.getElementById("movieSelect");
const numberSelect = document.getElementById("numberSelect");

let latestMovie = "";

// =========================================
// HTML SECURITY
// =========================================

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}

// =========================================
// MOVIE POSTER URL
// =========================================

function getPosterUrl(movie) {
    if (movie.poster_url) {
        return movie.poster_url;
    }

    if (movie.poster_path) {
        return `https://image.tmdb.org/t/p/w500${movie.poster_path}`;
    }

    return "";
}

function moviePosterHTML(movie) {
    const posterUrl = getPosterUrl(movie);

    if (posterUrl) {
        return `
            <img
                src="${escapeHTML(posterUrl)}"
                alt="${escapeHTML(movie.title)} poster"
                class="movie-poster"
                loading="lazy"
                onerror="this.onerror=null; this.src='/static/images/no-poster.png';"
            >
        `;
    }

    return `
        <div class="movie-poster-placeholder">
            <span>🎬</span>
            <small>Poster unavailable</small>
        </div>
    `;
}

// =========================================
// SAFE MARKDOWN FORMATTING
// =========================================

function formatInlineMarkdown(text) {
    let safeText = escapeHTML(text);

    safeText = safeText.replace(
        /\*\*(.*?)\*\*/g,
        "<strong>$1</strong>"
    );

    safeText = safeText.replace(
        /(?<!\*)\*([^*\n]+)\*(?!\*)/g,
        "<em>$1</em>"
    );

    safeText = safeText.replace(
        /`([^`]+)`/g,
        "<code>$1</code>"
    );

    return safeText;
}

function renderAIExplanation(text) {
    if (!text) {
        return "<p>No explanation available.</p>";
    }

    const lines = String(text).split(/\r?\n/);

    let html = "";
    let listOpen = false;

    function closeList() {
        if (listOpen) {
            html += "</ul>";
            listOpen = false;
        }
    }

    lines.forEach(line => {
        const trimmed = line.trim();

        if (!trimmed) {
            closeList();
            return;
        }

        const bulletMatch = trimmed.match(/^[-*]\s+(.+)$/);

        if (bulletMatch) {
            if (!listOpen) {
                html += '<ul class="ai-insight-list">';
                listOpen = true;
            }

            html += `<li>${formatInlineMarkdown(bulletMatch[1])}</li>`;
            return;
        }

        closeList();

        const headingMatch = trimmed.match(/^#{1,3}\s+(.+)$/);

        if (headingMatch) {
            html += `
                <h6 class="ai-insight-heading">
                    ${formatInlineMarkdown(headingMatch[1])}
                </h6>
            `;
            return;
        }

        html += `
            <p class="ai-insight-paragraph">
                ${formatInlineMarkdown(trimmed)}
            </p>
        `;
    });

    closeList();

    return html;
}

// =========================================
// API HELPER
// =========================================

async function apiRequest(url, options = {}) {
    const response = await fetch(url, options);

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(
            data.error || "Something went wrong. Please try again."
        );
    }

    return data;
}

// =========================================
// LOADING UI
// =========================================

function showLoading(message) {
    return `
        <div class="loading-spinner">
            <div class="spinner-border" role="status"
                 aria-label="Loading"></div>
            <span class="ms-3">${escapeHTML(message)}</span>
        </div>
    `;
}

// =========================================
// MOVIE RECOMMENDATIONS
// =========================================

async function recommendMovies() {
    const button = document.getElementById("recommendBtn");
    const results = document.getElementById("results");

    if (!movieSelect?.value) {
        results.textContent = "Please select a movie.";
        return;
    }

    button.disabled = true;
    latestMovie = "";

    results.innerHTML = showLoading(
        "Finding similar movies..."
    );

    try {
        const movieId = await getMovieId(movieSelect.value);

        const data = await apiRequest("/api/recommend", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                movie_id: movieId,
                number: Number(numberSelect.value)
            })
        });

        const recommendations = data.recommendations || [];

        if (!recommendations.length) {
            results.textContent = "No recommendations found.";
            return;
        }

        latestMovie = movieSelect.value;

        results.innerHTML = `
            <div class="row g-4">
                ${recommendations.map((movie, index) => {
                    const score = Number(movie.similarity_score);

                    const percentage = Number.isFinite(score)
                        ? (score * 100).toFixed(1)
                        : "0.0";

                    const safePercentage = Math.min(
                        100,
                        Math.max(0, Number(percentage))
                    );

                    return `
                        <div class="col-6 col-md-4 col-lg-3">
                            <div class="movie-result movie-poster-card">

                                <div class="movie-card-image">
                                    ${moviePosterHTML(movie)}

                                    <span class="movie-rank">
                                        ${String(index + 1).padStart(2, "0")}
                                    </span>

                                    <span class="similarity-score">
                                        ${percentage}% Match
                                    </span>
                                </div>

                                <div class="movie-card-content">

                                    <h5>
                                        ${escapeHTML(movie.title)}
                                    </h5>

                                    <p class="movie-genres">
                                        ${escapeHTML(
                                            movie.genres || "Genre unavailable"
                                        )}
                                    </p>

                                    <div class="similarity-track">
                                        <div
                                            class="similarity-progress"
                                            style="width: ${safePercentage}%">
                                        </div>
                                    </div>

                                </div>

                            </div>
                        </div>
                    `;
                }).join("")}
            </div>
        `;

    } catch (error) {
        results.textContent = error.message;
    } finally {
        button.disabled = false;
    }
}

// =========================================
// GET MOVIE ID
// =========================================

async function getMovieId(title) {
    const data = await apiRequest("/api/movie-id", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ title })
    });

    return data.movie_id;
}

// =========================================
// MOVIE ANALYTICS
// =========================================

async function loadAnalytics() {
    const button = document.getElementById("analyticsBtn");
    const output = document.getElementById("analyticsResults");

    button.disabled = true;

    output.innerHTML = showLoading(
        "Loading movie analytics..."
    );

    try {
        const data = await apiRequest("/api/analytics");

        const database = data.database || {};
        const genres = data.genres || {};

        const genreHTML = Object.entries(genres)
            .map(([genre, count]) => `
                <div class="movie-result genre-result">
                    <strong>${escapeHTML(genre)}</strong>
                    <span>${escapeHTML(count)}</span>
                </div>
            `).join("");

        output.innerHTML = `
            <h5 class="analytics-title">
                Database Summary
            </h5>

            <div class="row g-3">
                ${Object.entries(database).map(([key, value]) => `
                    <div class="col-md-6">
                        <div class="stat-card analytics-card">
                            <h3>${escapeHTML(value)}</h3>
                            <p>
                                ${escapeHTML(
                                    key.replaceAll("_", " ")
                                )}
                            </p>
                        </div>
                    </div>
                `).join("")}
            </div>

            <h5 class="analytics-title mt-4">
                Popular Genres
            </h5>

            <div class="genre-list">
                ${genreHTML || "<p>No genre data available.</p>"}
            </div>
        `;

    } catch (error) {
        output.textContent = error.message;
    } finally {
        button.disabled = false;
    }
}

// =========================================
// GEMINI AI EXPLANATION
// =========================================

async function loadExplanation() {
    const button = document.getElementById("explainBtn");
    const output = document.getElementById("explanation");

    if (!latestMovie) {
        output.textContent =
            "First generate movie recommendations.";
        return;
    }

    button.disabled = true;

    output.innerHTML = showLoading(
        "Generating AI insights..."
    );

    try {
        const data = await apiRequest("/api/explain", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                movie_title: latestMovie
            })
        });

        output.innerHTML = `
            <div class="ai-insight-content">
                <div class="ai-insight-header">
                    <span class="ai-insight-icon">🤖</span>
                    <div>
                        <h5>AI Recommendation Insights</h5>
                        <small>Powered by Gemini AI</small>
                    </div>
                </div>

                <div class="ai-insight-body">
                    ${renderAIExplanation(data.explanation)}
                </div>
            </div>
        `;

    } catch (error) {
        output.textContent = error.message;
    } finally {
        button.disabled = false;
    }
}

// =========================================
// EVENT LISTENERS
// =========================================

document.getElementById("recommendBtn")?.addEventListener(
    "click",
    recommendMovies
);

document.getElementById("analyticsBtn")?.addEventListener(
    "click",
    loadAnalytics
);

document.getElementById("explainBtn")?.addEventListener(
    "click",
    loadExplanation
);
