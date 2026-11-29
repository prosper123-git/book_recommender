"""Train, test, and save the book recommendation model."""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier

from core import FEATURES, build_stats, candidates, make_features


DATA_FOLDER = Path(__file__).parent / "data"
TOP_BOOK_COUNT = 5


def make_student_rows(
    students: pd.DataFrame,
    purchases: pd.DataFrame,
    stats: dict,
    books: pd.DataFrame,
    is_training: bool,
) -> pd.DataFrame:
    """Make one row per student and eligible book for training or testing."""
    # Build a lookup of the books each student purchased.
    purchases_by_student = (
        purchases.groupby("student_id")["book_id"].apply(set).to_dict()
    )
    rows_for_all_students = []

    for student in students.itertuples():
        possible_books = candidates(
            books,
            student.department,
            student.level,
            student.semester,
        )

        if possible_books.empty:
            continue

        student_purchases = purchases_by_student.get(student.student_id, set())

        # During training, remove this student's own purchase from the
        # popularity features. Test rows only use training-set statistics.
        purchases_to_use = student_purchases if is_training else None
        student_features = make_features(
            possible_books,
            student.department,
            student.level,
            student.semester,
            stats,
            bought=purchases_to_use,
        )

        # The label tells the model whether this student bought each book.
        student_features["student_id"] = student.student_id
        student_features["label"] = (
            student_features["book_id"]
            .isin(student_purchases)
            .astype(int)
        )

        rows_for_all_students.append(student_features)

    return pd.concat(rows_for_all_students, ignore_index=True)


def evaluate(
    test_rows: pd.DataFrame,
    score_column: str,
    test_purchases: pd.DataFrame,
    number_to_recommend: int = TOP_BOOK_COUNT,
) -> dict:
    """Measure how often the top recommendations match actual purchases."""
    purchases_per_student = (
        test_purchases.groupby("student_id").size().to_dict()
    )

    precision_scores = []
    recall_scores = []
    hit_scores = []

    for student_id, student_rows in test_rows.groupby("student_id"):
        top_books = student_rows.sort_values(
            score_column,
            ascending=False,
        ).head(number_to_recommend)

        purchased_books_in_top = top_books["label"].sum()
        precision_scores.append(
            purchased_books_in_top / number_to_recommend
        )
        hit_scores.append(int(purchased_books_in_top > 0))

        total_student_purchases = purchases_per_student.get(student_id, 0)
        if total_student_purchases > 0:
            recall_scores.append(
                purchased_books_in_top / total_student_purchases
            )

    return {
        f"precision@{number_to_recommend}": np.mean(precision_scores),
        f"recall@{number_to_recommend}": np.mean(recall_scores),
        f"hit_rate@{number_to_recommend}": np.mean(hit_scores),
    }


def main():
    # Step 1: read the three datasets.
    books = pd.read_csv(DATA_FOLDER / "books.csv")
    students = pd.read_csv(DATA_FOLDER / "students.csv")
    purchases = pd.read_csv(DATA_FOLDER / "purchases.csv")

    # Step 2: shuffle student IDs and reserve 20% for testing.
    # Keeping students separate prevents the model seeing test students at train time.
    random_generator = np.random.default_rng(0)
    student_ids = students["student_id"].to_numpy().copy()
    random_generator.shuffle(student_ids)

    split_point = int(len(student_ids) * 0.8)
    training_student_ids = set(student_ids[:split_point])
    testing_student_ids = set(student_ids[split_point:])

    training_students = students[
        students["student_id"].isin(training_student_ids)
    ]
    testing_students = students[
        students["student_id"].isin(testing_student_ids)
    ]
    training_purchases = purchases[
        purchases["student_id"].isin(training_student_ids)
    ]
    testing_purchases = purchases[
        purchases["student_id"].isin(testing_student_ids)
    ]

    # Step 3: make examples for the model using only training data.
    training_stats = build_stats(training_students, training_purchases)
    training_rows = make_student_rows(
        training_students,
        training_purchases,
        training_stats,
        books,
        is_training=True,
    )
    testing_rows = make_student_rows(
        testing_students,
        testing_purchases,
        training_stats,
        books,
        is_training=False,
    )

    positive_labels = training_rows["label"].mean()
    print(
        f"Training rows: {len(training_rows)} "
        f"(purchased: {positive_labels:.1%})"
    )
    print(f"Testing rows: {len(testing_rows)}")

    # Step 4: teach a classifier to estimate purchase likelihood.
    model = HistGradientBoostingClassifier(
        max_depth=4,
        learning_rate=0.1,
        max_iter=200,
        random_state=0,
    )
    model.fit(training_rows[FEATURES], training_rows["label"])

    testing_rows["model_score"] = model.predict_proba(
        testing_rows[FEATURES]
    )[:, 1]

    # Compare the model with a simple rule that favors current-term,
    # non-supplementary books.
    testing_rows["rule_score"] = (
        1 / (1 + testing_rows["term_gap"].abs())
        - 0.1 * testing_rows["is_supplementary"]
    )

    rule_results = evaluate(
        testing_rows,
        "rule_score",
        testing_purchases,
    )
    model_results = evaluate(
        testing_rows,
        "model_score",
        testing_purchases,
    )

    print(f"\n{'Metric':<16}{'Rules only':>12}{'Model':>12}")
    for metric_name, rule_score in rule_results.items():
        model_score = model_results[metric_name]
        print(
            f"{metric_name:<16}"
            f"{rule_score:>12.3f}"
            f"{model_score:>12.3f}"
        )

    # Step 5: retrain using all students, then save the model for the app.
    all_data_stats = build_stats(students, purchases)
    all_training_rows = make_student_rows(
        students,
        purchases,
        all_data_stats,
        books,
        is_training=True,
    )
    model.fit(all_training_rows[FEATURES], all_training_rows["label"])

    model_file = Path(__file__).parent / "model.joblib"
    joblib.dump(
        {
            "model": model,
            "stats": all_data_stats,
            "books": books,
        },
        model_file,
    )
    print("\nSaved model.joblib")


if __name__ == "__main__":
    main()
