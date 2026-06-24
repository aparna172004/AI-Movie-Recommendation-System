# ==========================

# IMPORTS

# ==========================

import streamlit as st
import pandas as pd
import sqlite3
import ast

from streamlit_mic_recorder import mic_recorder
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# PAGE CONFIG

# ==========================================

st.set_page_config(
page_title="AI Movie Recommendation System",
page_icon="🎬",
layout="wide"
)


# CUSTOM CSS

# ==========================

st.markdown("""

<style>

.main {
    padding-top: 1rem;
}

.stButton > button {
    width: 100%;
    border-radius: 10px;
    height: 3em;
}

.metric-container {
    text-align:center;
}

.movie-card {
    background-color:#262730;
    padding:15px;
    border-radius:10px;
    margin-bottom:10px;
}

.footer {
    text-align:center;
    color:gray;
    font-size:14px;
}

</style>

""", unsafe_allow_html=True)

# ==========================

# DATABASE SETUP

def init_db():

 conn = sqlite3.connect("users.db")
 c = conn.cursor()
 c.execute("""
            CREATE TABLE IF NOT EXISTS users
           ( username TEXT PRIMARY KEY, password TEXT
 )
 """)
 conn.commit()
 conn.close()

init_db()



# AUTH FUNCTIONS

# ==========================

def register_user(username, password):

  conn = sqlite3.connect("users.db")
  c = conn.cursor()

  try:
    c.execute(
        "INSERT INTO users VALUES (?, ?)",
        (username, password)
    )
    conn.commit()
    return True

  except Exception as e:
    print(e)
    return False

  finally:
    conn.close()


def login_user(username, password):
 conn = sqlite3.connect("users.db")
 c = conn.cursor()

 c.execute(
    "SELECT * FROM users WHERE username=? AND password=?",
    (username, password)
 )
 user = c.fetchone()

 conn.close()

 return user is not None



# ==========================

# LOAD DATASET

# ==========================

movies = pd.read_csv(
"tmdb_5000_movies.csv"
)

# ==========================

# CLEAN GENRES

# ==========================

def extract_genres(text):

  try:
        data = ast.literal_eval(text)

        return " ".join(
            item["name"] for item in data
        )

  except Exception:
        return ""

movies["genres_clean"] = movies["genres"].apply(
    extract_genres
)

# ==========================

# CLEAN KEYWORDS

# ==========================

def extract_keywords(text):
    try:
        data = ast.literal_eval(text)

        return " ".join(
            item["name"] for item in data
        )

    except Exception:
        return ""

movies["keywords_clean"] = movies[
    "keywords"
].apply(
    extract_keywords
)

# ==========================

# FEATURE CREATION

# ==========================

movies["features"] = (
movies["genres_clean"]
+ " "
+ movies["keywords_clean"]
+ " "
+ movies["overview"].fillna("")
)

# ==========================

# TF-IDF MODEL

# ==========================

tfidf = TfidfVectorizer(
stop_words="english"
)

tfidf_matrix = tfidf.fit_transform(
movies["features"]
)

similarity = cosine_similarity(
tfidf_matrix
)

# ==========================

# RECOMMEND FUNCTION

# ==========================

def recommend(movie_name):
    movie_name = movie_name.lower()

    matches = movies[
        movies["title"]
        .str.lower()
        .str.contains(movie_name, na=False, regex=False)
    ]

    if matches.empty:
        return []

    idx = matches.index[0]

    scores = list(enumerate(similarity[idx]))
    scores = sorted(scores, key=lambda x: x[1], reverse=True)

    top_movies = scores[1:6]

    recommendations = []
    for movie in top_movies:
        recommendations.append(
            movies.iloc[movie[0]]["title"]
        )

    return recommendations





# ==========================

# SESSION STATE

# ==========================

if "logged_in" not in st.session_state:
 st.session_state.logged_in = False

if "user" not in st.session_state:
 st.session_state.user = None

if "watch_history" not in st.session_state:
 st.session_state.watch_history = []
# ==========================

# APP TITLE

# ==========================

st.markdown("""

# 🎬 AI Movie Recommendation System

### Discover Your Next Favorite Movie with AI

""")

# ==========================

# LOGIN / SIGNUP

# ==========================

if not st.session_state.logged_in:


 st.subheader("🔐 Login / Signup")

tab1, tab2 = st.tabs(
    ["Login", "Sign Up"]
)

with tab1:

    username = st.text_input(
        "Username"
    )

    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Login"):

        if login_user(
            username,
            password
        ):

            st.session_state.logged_in = True
            st.session_state.user = username

            st.success(
                f"Welcome {username}"
            )

            st.rerun()

        else:
            st.error(
                "Invalid Credentials"
            )

with tab2:

    new_user = st.text_input(
        "New Username"
    )

    new_pass = st.text_input(
        "New Password",
        type="password"
    )

    if st.button(
        "Create Account"
    ):

        if register_user(
            new_user,
            new_pass
        ):

            st.success(
                "Account Created 🎉"
            )

        else:
            st.error(
                "User already exists"
            )




# ======================
# SIDEBAR
# ======================

st.sidebar.title("🎬 Navigation")

st.sidebar.success(
    f"Welcome {st.session_state.user}"
)

menu = st.sidebar.radio(
    "Go To",
    [
        "Home",
        "Recommendations",
        "Trending",
        "Top Rated"
    ]
)

# ======================
# DASHBOARD METRICS
# ======================
st.success(
    f"Logged in as {st.session_state.user}"
)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "🎥 Movies",
        len(movies)
    )

with col2:
    st.metric(
        "🌎 Languages",
        movies[
            "original_language"
        ].nunique()
    )

with col3:
    st.metric(
        "📜 History",
        len(
            st.session_state.watch_history
        )
    )

# ======================
# VOICE SEARCH
# ======================
st.subheader(
    "🎤 Voice Search"
)

audio = mic_recorder(
    start_prompt="🎙️ Start",
    stop_prompt="⏹ Stop"
)

if audio:
    st.audio(
        audio["bytes"]
    )

# ======================
# MOVIE SELECT
# ======================
selected_movie = st.selectbox(
    "🎬 Select a Movie",
    movies["title"]
    .dropna()
    .unique()
)

# ======================
# WATCH HISTORY
# ======================
st.sidebar.header(
    "📜 Watch History"
)

if st.button(
    "Add to Watch History"
):

    st.session_state.watch_history.append(
        selected_movie
    )

for movie in st.session_state.watch_history:

    st.sidebar.write(
        f"🎥 {movie}"
    )

# ======================
# SEARCH
# ======================
st.subheader(
    "🔍 Smart Search"
)

search = st.text_input(
    "Search Movie"
)

if search:

    results = movies[
        movies["title"]
        .str.contains(
            search,
            case=False,
            na=False
        )
    ]

    st.dataframe(
        results[
            ["title"]
        ].head(10)
    )

# ======================
# LANGUAGE FILTER
# ======================
st.subheader(
    "🌎 Language Filter"
)

lang = st.selectbox(
    "Select Language",
    sorted(
        movies[
            "original_language"
        ]
        .dropna()
        .unique()
    )
)

st.dataframe(
    movies[
        movies["original_language"] == lang
    ][["title"]].head(10)
)

# ======================
# MOOD RECOMMENDATION
# ======================
st.subheader(
    "😊 Mood Based Recommendation"
)

mood = st.selectbox(
    "Select Mood",
    [
        "Happy",
        "Sad",
        "Excited",
        "Romantic",
        "Adventurous"
    ]
)

mood_mapping = {
    "Happy": "Comedy",
    "Sad": "Drama",
    "Excited": "Action",
    "Romantic": "Romance",
    "Adventurous": "Adventure"
}

genre = mood_mapping[mood]

st.write(
    f"Suggested Genre: **{genre}**"
)

filtered = movies[
    movies["genres_clean"]
    .str.contains(
        genre,
        case=False,
        na=False
    )
]

st.dataframe(
    filtered[
        ["title"]
    ].head(10)
)

# ======================
# RECOMMENDATIONS
# ======================
st.subheader(
    "🎯 Movie Recommendations"
)

if st.button(
    "Recommend Movies"
):

    recommendations = recommend(
        selected_movie
    )

    if recommendations:

        cols = st.columns(2)

        for idx, movie in enumerate(
            recommendations
        ):

            with cols[idx % 2]:

                st.success(
                    f"🎥 {movie}"
                )

        # ==================
        # EXPLAINABLE AI
        # ==================
        st.subheader(
            "🧠 Explainable AI"
        )

        st.info(
            f"""


These recommendations were generated because **{selected_movie}** shares:

✅ Similar Genres

✅ Similar Keywords

✅ Similar Storyline

✅ Similar Text Features (TF-IDF)

with the recommended movies.
"""
)


    else:

        st.warning(
            "No recommendations found."
        )

# ======================
# TRAILER SECTION
# ======================
st.subheader(
    "🎬 Watch Trailer"
)

trailer_url = (
    "https://www.youtube.com/results?search_query="
    + selected_movie.replace(
        " ",
        "+"
    )
    + "+official+trailer"
)

st.markdown(
    f"[▶ Watch Official Trailer]({trailer_url})"
)

# ======================
# TABS
# ======================
tab1, tab2 = st.tabs(
    [
  "⭐ Top Rated",
        "🔥 Trending"
    ]
)

with tab1:

    st.dataframe(
        movies.sort_values(
            by="vote_average",
            ascending=False
        )[[
            "title",
            "vote_average"
        ]].head(10)
    )

with tab2:

    st.dataframe(
        movies.sort_values(
            by="popularity",
            ascending=False
        )[[
            "title",
            "popularity"
        ]].head(10)
    )



# ======================
# FOOTER
# ======================
st.markdown("---")

st.markdown(
   """
     <div class='footer'>
     🎬 AI Movie Recommendation System<br>
     Built using Streamlit, Machine Learning, TF-IDF and Cosine Similarity
     </div>
     """,
     unsafe_allow_html=True
)

