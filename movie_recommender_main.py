# from hashlib import new
import pickle
import streamlit as st
import requests
import pandas as pd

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

print(movies.columns.tolist())
similarity = pickle.load(
    open("similarity.pkl", "rb")
)

#  ---------------------------
# RECOMMEND MOVIES
# ---------------------------
def recommend(movie):

    index = movies[movies["title"] == movie].index[0]

    distances = sorted(
        list(enumerate(similarity[index])),
        reverse=True,
        key=lambda x: x[1]
    )

    recommended_movie_names = []
    recommended_movie_posters = []
    recommended_movie_overviews = []
    recommended_movie_release_dates = []

    for i in distances[1:11]:

        movie_data = movies.iloc[i[0]]
        movie_id = movie_data["movie_id_x"]
        movie_name = movie_data["title"]
        overview = movie_data["overview"]

        # Release date
        release_date = movie_data["release_date"]

        if isinstance(release_date, list):
            release_date = " ".join(release_date)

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
# BACKGROUND + CSS
# ---------------------------
st.markdown(
    """
    <style>

    /* Main webpage background */
    .stApp {
        background:
            linear-gradient(
                rgba(5, 5, 10, 0.40),
                rgba(5, 5, 10, 0.40)
            ),
            url("https://images.unsplash.com/photo-1489599849927-2ee91cede3ba");

        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }


    /* Main title */
    .main-title {
        text-align: center;
        font-size: 50px;
        font-weight: 800;
        color: white;
        margin-top: 10px;
        margin-bottom: 30px;
        text-shadow: 2px 2px 10px black;
    }


    /* Recommendation heading */
    .recommendation-heading {
        font-size: 32px;
        font-weight: 700;
        color: white;
        margin-top: 25px;
        margin-bottom: 20px;
    }


    /* Movie card */
    .movie-card {
        background: rgba(20, 20, 30, 0.82);
        border-radius: 18px;
        padding: 25px;
        margin-top: 15px;
        margin-bottom: 20px;
        border: 1px solid rgba(255, 255, 255, 0.12);

        box-shadow:
            0 8px 25px rgba(0, 0, 0, 0.5);
    }


    /* Movie number */
    .movie-number {
        color: #bbbbbb;
        font-size: 16px;
        font-weight: 600;
        margin-bottom: 5px;
    }


    /* Movie title */
    .movie-title {
        color: white;
        font-size: 32px;
        font-weight: 800;
        margin-bottom: 20px;
        text-shadow: 1px 1px 5px black;
    }


    /* Overview heading */
    .overview-title {
        color: #ffcc70;
        font-size: 21px;
        font-weight: 700;
        margin-bottom: 10px;
    }


    /* Overview */
    .overview-text {
        color: #eeeeee;
        font-size: 18px;
        line-height: 1.7;
        text-align: justify;
    }


    /* Select box label */
    label {
        color: white !important;
        font-size: 18px !important;
        font-weight: 600 !important;
    }


    /* Selectbox */
    div[data-baseweb="select"] > div {
        background-color: rgba(30, 30, 40, 0.9);
        color: white;
        border-radius: 10px;
    }


    /* Button */
    div.stButton > button {
        width: 100%;
        height: 52px;
        border-radius: 12px;
        border: none;

        background:
            linear-gradient(
                90deg,
                #e50914,
                #b20710
            );

        color: white;
        font-size: 18px;
        font-weight: bold;

        transition: 0.3s;
    }


    div.stButton > button:hover {
        transform: scale(1.01);
        border: none;
        color: white;
    }


    /* Remove Streamlit top whitespace */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1200px;
    }


    </style>
    """,
    unsafe_allow_html=True
)


# ---------------------------
# MAIN TITLE
# ---------------------------
st.markdown(
    """
    <div class="main-title">
        🎬 Movie Recommender App
    </div>
    """,
    unsafe_allow_html=True
)


# ---------------------------
# MOVIE SELECTBOX
# ---------------------------
movie_list = movies["title"].values

selected_movie = st.selectbox(
    "Choose a movie you like",
    movie_list
)


if st.button("Show Movie Details"):

    movie = movies[movies["title"] == selected_movie].iloc[0]

    movie_id = movie["movie_id_x"]
    movie_name = movie["title"]
    release_date = movie["release_date"]
    overview = movie["overview"]

    # Convert list to string if necessary
    if isinstance(overview, list):
        overview = " ".join(map(str, overview))

    if isinstance(release_date, list):
        release_date = " ".join(map(str, release_date))

    poster = fetch_poster(movie_id)

    # Show poster
    if poster:
        st.image(poster, width=900)


    st.markdown(
        f"""
        <h2 style="color:white;">{movie_name}</h2>

        <p style="color:white;">
        <b>Release Date:</b> <b>{release_date}</b>
        </p>

        <p style="color:white;">
        <b>Overview:</b><br>
        {overview}
        </p>
        """,
        unsafe_allow_html=True
    )




# ---------------------------
# BUTTON
# ---------------------------
if st.button("🎥 Show Recommendations"):

    (
        recommended_movie_names,
        recommended_movie_posters,
        recommended_movie_overviews,
        recommended_movie_release_dates
    ) = recommend(selected_movie)


    st.markdown(
        """
        <div class="recommendation-heading">
            Recommended Movies For You
        </div>
        """,
        unsafe_allow_html=True
    )


    # ---------------------------
    # DISPLAY MOVIES
    # ---------------------------
    for i in range(10):

        # Start movie card
        st.markdown(
            """
            <div class="movie-card">
            """,
            unsafe_allow_html=True
        )


        st.markdown(
            f"""
            <div class="movie-number">
                Recommendation {i + 1}
            </div>
            """,
            unsafe_allow_html=True
        )


        poster_col, details_col = st.columns(
            [1, 3],
            gap="large"
        )


        # POSTER
        with poster_col:

            if recommended_movie_posters[i]:

                st.image(
                    recommended_movie_posters[i],
                    use_container_width=True
                )

            else:

                st.write(
                    "Poster not available"
                )


        # DETAILS
        with details_col:

            st.markdown(
                f"""
                <div class="movie-title">
                    {recommended_movie_names[i]}
                </div>
                """,
                unsafe_allow_html=True
            )

            st.markdown(
    f"""
    <div style="color:white; font-weight:bold; font-size:18px;">
        Release Date: {recommended_movie_release_dates[i]}
    </div>
    """,
    unsafe_allow_html=True
)
            

            st.markdown(
                """
                <div class="overview-title">
                    Overview
                </div>
                """,
                unsafe_allow_html=True
            )


            st.markdown(
                f"""
                <div class="overview-text">
                    {recommended_movie_overviews[i]}
                </div>
                """,
                unsafe_allow_html=True
            )


        # Close card
        st.markdown(
            """
            </div>
            """,
            unsafe_allow_html=True
        )