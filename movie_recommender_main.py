import pickle
import streamlit as st
import requests
import pandas as pd
from html import escape
from background import set_background

# ---------------------------
# PAGE SETTINGS
# ---------------------------
st.set_page_config(
    page_title="Movie Recommender App",
    page_icon="🎬",
    layout="wide"
)


# ---------------------------
# TMDB API CONFIGURATION
# ---------------------------
TMDB_API_KEY = st.secrets["TMDB_API_KEY"]


# ---------------------------
# FETCH POSTER FROM TMDB
# ---------------------------
@st.cache_data(ttl=86400, show_spinner=False)
def fetch_poster(movie_id):

    movie_id = int(movie_id)

    url = f"https://api.themoviedb.org/3/movie/{movie_id}"

    params = {
        "api_key": TMDB_API_KEY,
        "language": "en-US"
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        poster_path = data.get("poster_path")

        if poster_path:
            return f"https://image.tmdb.org/t/p/w500{poster_path}"

        return None

    except requests.exceptions.RequestException as e:

        print("Poster error:", movie_id, type(e).__name__)

        return None

#

# ---------------------------
# LOAD DATA
# ---------------------------
movies = pd.read_pickle("movie_list.pkl")

if "id" in movies.columns and "movie_id_x" not in movies.columns:
    movies = movies.rename(columns={"id": "movie_id_x"})

with open("similarity.pkl", "rb") as file:
    similarity = pickle.load(file)

#  ---------------------------
# RECOMMEND MOVIES
# ---------------------------
def recommend(movie):

    index = next(i for i, title in enumerate(movies["title"]) if title == movie)

    distances = sorted(
        list(enumerate(similarity[index])),
        reverse=True,
        key=lambda x: x[1]
    )

    recommended_movie_names = []
    recommended_movie_posters = []
    recommended_movie_overviews = []
    recommended_movie_release_dates = []

    for i in [item for item in distances if item[0] != index][:10]:

        movie_data = movies.iloc[i[0]]
        movie_id = movie_data["movie_id_x"]
        movie_name = movie_data["title"]
        overview = movie_data["overview"]

        # Release date
        release_date = movie_data["release_date"]

        if isinstance(release_date, list):
            release_date = " ".join(map(str, release_date))

        recommended_movie_release_dates.append(str(release_date))

        # Convert overview list into one string
        if isinstance(overview, list):
            overview = " ".join(map(str, overview))

        poster = fetch_poster(movie_id)

        recommended_movie_names.append(movie_name)
        recommended_movie_posters.append(poster)
        recommended_movie_overviews.append(str(overview))

    return (
        recommended_movie_names,
        recommended_movie_posters,
        recommended_movie_overviews,
        recommended_movie_release_dates)


# ---------------------------
# INTERACTIVE LIGHT BACKGROUND
# ---------------------------
set_background()

st.markdown('<div class="main-title">🎬 Movie Recommender App</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">A universe of stories. Personalized for you.</div>', unsafe_allow_html=True)

selected_movie = st.selectbox("Choose a movie you like", movies["title"].values)


def display_movie(name, poster, overview, release_date, number=None):
    """Render a real Streamlit container for each movie card."""
    with st.container(border=True):
        if number is not None:
            st.markdown(f'<div class="movie-number">Recommendation {number}</div>', unsafe_allow_html=True)
        poster_col, details_col = st.columns([1, 3], gap="large")
        with poster_col:
            if poster:
                st.image(poster, use_container_width=True)
            else:
                st.caption("Poster not available")
        with details_col:
            st.markdown(f'<div class="movie-title">{escape(str(name))}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="release-date">Release Date: {escape(str(release_date))}</div>', unsafe_allow_html=True)
            st.markdown('<div class="overview-title">Overview</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="overview-text">{escape(str(overview))}</div>', unsafe_allow_html=True)


def as_text(value):
    return " ".join(map(str, value)) if isinstance(value, list) else str(value)


# Keep the selected view visible across Streamlit reruns.
if "movie_view" not in st.session_state:
    st.session_state.movie_view = None

left, right = st.columns(2)
with left:
    if st.button("Show Movie Details"):
        st.session_state.movie_view = "details"
with right:
    if st.button("🎥 Show Recommendations"):
        st.session_state.movie_view = "recommendations"

if st.session_state.movie_view == "details":
    movie = movies[movies["title"] == selected_movie].iloc[0]
    display_movie(movie["title"], fetch_poster(movie["movie_id_x"]),
                  as_text(movie["overview"]), as_text(movie["release_date"]))

elif st.session_state.movie_view == "recommendations":
    with st.spinner("Finding similar movies..."):
        names, posters, overviews, dates = recommend(selected_movie)
    st.markdown('<div class="recommendation-heading">Recommended Movies For You</div>', unsafe_allow_html=True)
    for i, (name, poster, overview, date) in enumerate(zip(names, posters, overviews, dates), 1):
        display_movie(name, poster, overview, date, number=i)
