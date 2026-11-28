from collections import Counter

import pandas as pd

FEATURES = [
    "same_dept", "is_general", "term_gap", "exact_term", "is_supplementary",
    "price", "book_rate", "peer_rate",
]


def term_index(level: int, semester: int) -> int:
    return (level // 100 - 1) * 2 + semester


def candidates(books: pd.DataFrame, dept: str, level: int, semester: int) -> pd.DataFrame:
    now = term_index(level, semester)
    book_terms = books.apply(lambda b: term_index(b.level, b.semester), axis=1)
    mask = books.department.isin([dept, "General"]) & (book_terms <= now)
    return books[mask].copy()


def build_stats(students: pd.DataFrame, purchases: pd.DataFrame) -> dict:
    p = purchases.merge(students, on="student_id")
    return {
        "n_students": len(students),
        "book_counts": Counter(purchases.book_id),
        "group_sizes": Counter(zip(students.department, students.level, students.semester)),
        "peer_counts": Counter(zip(p.department, p.level, p.semester, p.book_id)),
    }


def make_features(books_c: pd.DataFrame, dept: str, level: int, semester: int,
                  stats: dict, bought: set | None = None) -> pd.DataFrame:
    now = term_index(level, semester)
    group = (dept, level, semester)
    rows = []
    for b in books_c.itertuples():
        y = 1 if (bought and b.book_id in bought) else 0
        n_all = stats["n_students"] - (1 if bought is not None else 0)
        n_grp = stats["group_sizes"].get(group, 0) - (1 if bought is not None else 0)
        book_cnt = stats["book_counts"].get(b.book_id, 0) - y
        peer_cnt = stats["peer_counts"].get((dept, level, semester, b.book_id), 0) - y
        gap = now - term_index(b.level, b.semester)
        rows.append({
            "book_id": b.book_id,
            "same_dept": int(b.department == dept),
            "is_general": int(b.department == "General"),
            "term_gap": gap,
            "exact_term": int(gap == 0),
            "is_supplementary": b.is_supplementary,
            "price": b.price,
            "book_rate": book_cnt / n_all if n_all > 0 else 0.0,
            "peer_rate": peer_cnt / n_grp if n_grp > 0 else 0.0,
        })
    return pd.DataFrame(rows)
