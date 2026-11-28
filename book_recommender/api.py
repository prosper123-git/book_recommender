from pathlib import Path

import pandas as pd
from flask import Flask, jsonify, request

from recommend import recommend

app = Flask(__name__)
books = pd.read_csv(Path(__file__).parent / "data" / "books.csv")


@app.get("/api/options")
def options():
    return jsonify({
        "departments": sorted(books["department"].unique().tolist()),
        "levels": sorted(books["level"].unique().tolist()),
        "semesters": sorted(books["semester"].unique().tolist()),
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
