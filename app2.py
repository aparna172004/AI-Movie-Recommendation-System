import streamlit as st
import pandas as pd
import sqlite3
import ast

from streamlit_mic_recorder import mic_recorder
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ==========================================

# PAGE CONFIG

# ==========================================

st.set_page_config(
page_title="AI Movie Recommendation System",
page_icon="🎬",
layout="wide"
)

# ==========================================

# CUSTOM CSS

# ==========================================

st.markdown("""

<style>

.main {
    padding-top: 1rem;
}

.hero {
    background: linear-gradient(90deg,#1f4e79,#0d1117);
    padding: 25px;
    border-radius: 15px;
    color: white;
    margin-bottom: 20px;
}

.card {
    background-color: #262730;
    padding: 15px;
    border-radius: 12px;
    margin-bottom: 12px;
}

.stButton > button {
    width: 100%;
    border-radius: 10px;
    height: 3em;
    font-size: 16px;
}

.footer {
    text-align:center;
    color:gray;
    margin-top:20px;
}

</style>

""", unsafe_allow_html=True)



#DATABASE SETUP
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
#AUTH FUNCTIONS
def register_user(username, password):


 conn = sqlite3.connect("users.db")
 c = conn.cursor()


try:
     c.execute( "INSERT INTO users VALUES (?, ?)",
                (username, password)
                  )
     conn.commit() 
     return True
     except:
     return  False
 
     
     finally: conn.close()




