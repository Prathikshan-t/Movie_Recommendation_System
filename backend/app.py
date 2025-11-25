from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import difflib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import random

app = Flask(__name__)
CORS(app)

data = pd.read_csv('../model/movies.csv')
features = ['genres','keywords','overview','tagline','title','cast','director']
for f in features:
    data[f] = data[f].fillna('')

combined = data['genres'] + ' ' + data['keywords'] + ' ' + data['overview'] + ' ' + data['tagline'] + ' ' + data['title'] + ' ' + data['cast'] + ' ' + data['director']
tfidf = TfidfVectorizer()
vectors = tfidf.fit_transform(combined)
similarity = cosine_similarity(vectors)
titles = data['title'].tolist()

import requests

OMDB_API = "a69248fd"

def generate_poster(title):
    url = f"https://www.omdbapi.com/?t={title}&apikey={OMDB_API}"
    r = requests.get(url).json()
    poster = r.get("Poster")
    if poster and poster != "N/A":
        return poster
    return "https://via.placeholder.com/300x450.png?text=No+Image"


def generate_overview(title):
    return f"{title} is a popular movie similar to your search. This film appears in the top recommendations based on genre, keywords and storyline similarity."

def generate_rating():
    return round(random.uniform(6.0, 9.5), 1)

@app.route('/recommend', methods=['POST'])
def recommend():
    movie = request.json['movie']
    match = difflib.get_close_matches(movie, titles)
    if not match:
        return jsonify({"movies": []})

    chosen = match[0]
    idx = data[data.title == chosen].index.values[0]
    scores = list(enumerate(similarity[idx]))
    sorted_scores = sorted(scores, key=lambda x: x[1], reverse=True)

    movies = []
    for i, s in sorted_scores[1:11]:
        title = data.iloc[i].title
        movies.append({
            "title": title,
            "poster": generate_poster(title),
            "rating": generate_rating(),
            "overview": generate_overview(title)
        })

    return jsonify({"movies": movies})

@app.route('/')
def home():
    return "Movie Recommendation Backend Running"

if __name__ == "__main__":
    app.run(debug=True)
