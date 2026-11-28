import sys
from pathlib import Path

import pandas as pd
from flask import Flask, jsonify, request, send_from_directory  
from flask_cors import CORS

ROOT = Path(__file__).resolve().parent
BACKEND_DIR = ROOT / "book_recommender"
sys.path.insert(0, str(BACKEND_DIR))

from recommend import recommend

app = Flask(__name__, static_folder="frontend/dist", static_url_path="")
CORS(app)

BOOKS = pd.read_csv(BACKEND_DIR / "data" / "books.csv")


@app.get("/api/options")
def options():
    return jsonify({
        "departments": sorted(BOOKS["department"].unique().tolist()),
        "levels": sorted(BOOKS["level"].unique().tolist()),
        "semesters": sorted(BOOKS["semester"].unique().tolist()),
    })


@app.post("/api/recommendations")
def recommendations():
    data = request.get_json(silent=True) or {}

    try:
        department = str(data["department"]).strip()
        level = int(data["level"])
        semester = int(data["semester"])
        k = min(max(int(data.get("k", 5)), 1), 20)
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "Department, level, semester, and k must be valid."}), 400

    exclude = set(data.get("exclude", []))
    results = recommend(department, level, semester, k=k, exclude=exclude)
    return jsonify({
        "count": len(results),
        "recommendations": results.to_dict(orient="records"),
    })


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/<path:path>")
def static_files(path):
    file_path = Path(app.static_folder) / path
    if file_path.is_file():
        return send_from_directory(app.static_folder, path)
    return send_from_directory(app.static_folder, "index.html")


if __name__ == "__main__":
    app.run(debug=True, port=5000)
