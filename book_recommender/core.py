"""Shared steps used by both model training and book recommendations."""

from collections import Counter

import pandas as pd


# These are the book details the model uses to make its prediction.
FEATURES = [
    "same_dept",
    "is_general",
    "term_gap",
    "exact_term",
    "is_supplementary",
    "price",
    "book_rate",
    "peer_rate",
]


def term_index(level: int, semester: int) -> int:
    """Turn a level and semester into one number for easy comparison."""
    # Example: 100 level, semester 1 becomes term 1.
    # 200 level, semester 1 becomes term 3.
    terms_before_this_level = (level // 100 - 1) * 2
    return terms_before_this_level + semester


def candidates(
    books: pd.DataFrame,
    department: str,
    level: int,
    semester: int,
) -> pd.DataFrame:
    """Return books for this department that are not from a future term."""
    student_term = term_index(level, semester)

    book_terms = pd.Series(
        [
            term_index(book.level, book.semester)
            for book in books.itertuples()
        ],
        index=books.index,
    )

    is_relevant_department = books["department"].isin([department, "General"])
    is_not_from_the_future = book_terms <= student_term
    matching_books = books[is_relevant_department & is_not_from_the_future]

    # copy() gives us a separate table to work with.
    return matching_books.copy()


def build_stats(students: pd.DataFrame, purchases: pd.DataFrame) -> dict:
    """Count purchases so we can calculate overall and group popularity."""
    purchases_with_student_info = purchases.merge(students, on="student_id")

    # Count students in each department, level, and semester.
    students_in_each_group = Counter(
        zip(students["department"], students["level"], students["semester"])
    )

    # Count purchases in each department, level, semester, and book.
    purchases_in_each_group = Counter(
        zip(
            purchases_with_student_info["department"],
            purchases_with_student_info["level"],
            purchases_with_student_info["semester"],
            purchases_with_student_info["book_id"],
        )
    )

    return {
        "n_students": len(students),
        "book_counts": Counter(purchases["book_id"]),
        "group_sizes": students_in_each_group,
        "peer_counts": purchases_in_each_group,
    }


def make_features(
    books_to_score: pd.DataFrame,
    department: str,
    level: int,
    semester: int,
    stats: dict,
    bought: set | None = None,
) -> pd.DataFrame:
    """Make one row of numeric model inputs for each candidate book."""
    student_term = term_index(level, semester)
    student_group = (department, level, semester)
    feature_rows = []

    for book in books_to_score.itertuples():
        # During training, do not let a student's own purchase affect the
        # popularity numbers used to describe that student's book row.
        student_bought_this_book = bought is not None and book.book_id in bought
        bought_count_to_remove = int(student_bought_this_book)

        number_of_students = stats["n_students"]
        number_of_group_students = stats["group_sizes"].get(student_group, 0)

        if bought is not None:
            number_of_students -= 1
            number_of_group_students -= 1

        total_book_purchases = (
            stats["book_counts"].get(book.book_id, 0) - bought_count_to_remove
        )
        group_book_purchases = (
            stats["peer_counts"].get(
                (department, level, semester, book.book_id), 0
            )
            - bought_count_to_remove
        )

        book_term = term_index(book.level, book.semester)
        term_gap = student_term - book_term

        if number_of_students > 0:
            book_purchase_rate = total_book_purchases / number_of_students
        else:
            book_purchase_rate = 0.0

        if number_of_group_students > 0:
            peer_purchase_rate = (
                group_book_purchases / number_of_group_students
            )
        else:
            peer_purchase_rate = 0.0

        feature_rows.append({
            "book_id": book.book_id,
            "same_dept": int(book.department == department),
            "is_general": int(book.department == "General"),
            "term_gap": term_gap,
            "exact_term": int(term_gap == 0),
            "is_supplementary": book.is_supplementary,
            "price": book.price,
            "book_rate": book_purchase_rate,
            "peer_rate": peer_purchase_rate,
        })

    return pd.DataFrame(feature_rows)
