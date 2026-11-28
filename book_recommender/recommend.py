import sys
from pathlib import Path

import joblib
import pandas as pd

from core import FEATURES, candidates, make_features

_bundle = joblib.load(Path(__file__).parent / "model.joblib")


def recommend(department: str, level: int, semester: int, k: int = 5,
              exclude: set | None = None) -> pd.DataFrame:
    books = _bundle["books"]
    cand = candidates(books, department, level, semester)
    if exclude:
        cand = cand[~cand.book_id.isin(exclude)]
    if cand.empty:
        return cand
    feats = make_features(cand, department, level, semester, _bundle["stats"])
    feats["score"] = _bundle["model"].predict_proba(feats[FEATURES])[:, 1]
    top = feats.sort_values("score", ascending=False).head(k)
    out = top[["book_id", "score"]].merge(books, on="book_id")
    return out[["book_id", "title", "course_code", "level", "semester", "price", "score"]] \
        .sort_values("score", ascending=False).reset_index(drop=True)


if __name__ == "__main__":
    dept, level, sem = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    print(recommend(dept, level, sem).to_string(index=False))
