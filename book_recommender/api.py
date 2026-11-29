"""Flask routes used by the website to get options and recommendations."""

from pathlib import Path

import pandas as pd
from flask import Flask, jsonify, request

from recommend import recommend


app = Flask(__name__)

# Load the catalog once when the server starts.
BOOKS_FILE = Path(__file__).parent / "data" / "books.csv"
books = pd.read_csv(BOOKS_FILE)


@app.get("/api/options")
def options():
    """Give the website the values to show in its dropdown menus."""
    return jsonify({
        "departments": sorted(books["department"].unique().tolist()),
        "levels": sorted(books["level"].unique().tolist()),
        "semesters": sorted(books["semester"].unique().tolist()),
    })


@app.post("/api/recommendations")
def recommendations():
    """Read the user's choices and return matching books as JSON."""
    request_data = request.get_json(silent=True) or {}

    # Convert the incoming values to the types expected by the recommender.
    try:
        department = str(request_data["department"]).strip()
        level = int(request_data["level"])
        semester = int(request_data["semester"])
        result_count = int(request_data.get("k", 5))

        # Keep the requested result count between 1 and 20.
        result_count = min(max(result_count, 1), 20)
    except (KeyError, TypeError, ValueError):
        return jsonify({
            "error": "Department, level, semester, and k must be valid."
        }), 400

    excluded_book_ids = set(request_data.get("exclude", []))
    matching_books = recommend(
        department,
        level,
        semester,
        k=result_count,
        exclude=excluded_book_ids,
    )

    return jsonify({
        "count": len(matching_books),
        "recommendations": matching_books.to_dict(orient="records"),
    })
