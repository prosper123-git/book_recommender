"""Load the trained model and use it to rank books for a student."""

import sys
from pathlib import Path

import joblib
import pandas as pd

from core import FEATURES, candidates, make_features


# The file contains the trained model, book catalog, and purchase statistics.
MODEL_FILE = Path(__file__).parent / "model.joblib"
saved_model = joblib.load(MODEL_FILE)


def recommend(
    department: str,
    level: int,
    semester: int,
    k: int = 5,
    exclude: set | None = None,
) -> pd.DataFrame:
    """Return up to k eligible books, ranked by predicted purchase chance."""
    books = saved_model["books"]

    # Step 1: remove books that do not fit the student's department or term.
    possible_books = candidates(books, department, level, semester)

    # Optionally remove books the student already owns.
    if exclude:
        not_excluded = ~possible_books["book_id"].isin(exclude)
        possible_books = possible_books[not_excluded]

    if possible_books.empty:
        return possible_books

    # Step 2: describe each book using the same features used during training.
    features = make_features(
        possible_books,
        department,
        level,
        semester,
        saved_model["stats"],
    )

    # Step 3: ask the model for the purchase probability of every book.
    features["score"] = saved_model["model"].predict_proba(
        features[FEATURES]
    )[:, 1]

    # Step 4: put the highest-scoring books first and keep only k.
    highest_scores = features.sort_values("score", ascending=False).head(k)

    # Add the book titles and other display details to the scores.
    results = highest_scores[["book_id", "score"]].merge(
        books,
        on="book_id",
    )

    columns_to_return = [
        "book_id",
        "title",
        "course_code",
        "level",
        "semester",
        "price",
        "score",
    ]

    return (
        results[columns_to_return]
        .sort_values("score", ascending=False)
        .reset_index(drop=True)
    )


if __name__ == "__main__":
    # Example: python recommend.py "Computer Science" 300 1
    selected_department = sys.argv[1]
    selected_level = int(sys.argv[2])
    selected_semester = int(sys.argv[3])

    recommendations = recommend(
        selected_department,
        selected_level,
        selected_semester,
    )
    print(recommendations.to_string(index=False))
