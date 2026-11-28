from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier

from core import FEATURES, build_stats, candidates, make_features

HERE = Path(__file__).parent
K = 5


def student_frame(students, purchases, stats, books, train: bool) -> pd.DataFrame:
    bought_by = purchases.groupby("student_id").book_id.apply(set).to_dict()
    frames = []
    for s in students.itertuples():
        cand = candidates(books, s.department, s.level, s.semester)
        if cand.empty:
            continue
        bought = bought_by.get(s.student_id, set())
        f = make_features(cand, s.department, s.level, s.semester, stats,
                          bought=bought if train else None)
        f["student_id"] = s.student_id
        f["label"] = f.book_id.isin(bought).astype(int)
        frames.append(f)
    return pd.concat(frames, ignore_index=True)


def evaluate(df: pd.DataFrame, score_col: str, purchases: pd.DataFrame, k: int = K) -> dict:
    total_bought = purchases.groupby("student_id").size().to_dict()
    prec, rec, hit = [], [], []
    for sid, g in df.groupby("student_id"):
        top = g.sort_values(score_col, ascending=False).head(k)
        tp = top.label.sum()
        prec.append(tp / k)
        hit.append(int(tp > 0))
        if total_bought.get(sid, 0) > 0:
            rec.append(tp / total_bought[sid])
    return {f"precision@{k}": np.mean(prec), f"recall@{k}": np.mean(rec), f"hit_rate@{k}": np.mean(hit)}


def main():
    books = pd.read_csv(HERE / "data/books.csv")
    students = pd.read_csv(HERE / "data/students.csv")
    purchases = pd.read_csv(HERE / "data/purchases.csv")

    rng = np.random.default_rng(0)
    ids = students.student_id.to_numpy().copy()
    rng.shuffle(ids)
    cut = int(len(ids) * 0.8)
    train_ids, test_ids = set(ids[:cut]), set(ids[cut:])
    tr_s, te_s = students[students.student_id.isin(train_ids)], students[students.student_id.isin(test_ids)]
    tr_p, te_p = purchases[purchases.student_id.isin(train_ids)], purchases[purchases.student_id.isin(test_ids)]

    stats = build_stats(tr_s, tr_p)
    train_df = student_frame(tr_s, tr_p, stats, books, train=True)
    test_df = student_frame(te_s, te_p, stats, books, train=False)
    print(f"train rows={len(train_df)} (positives {train_df.label.mean():.1%}), test rows={len(test_df)}")

    model = HistGradientBoostingClassifier(max_depth=4, learning_rate=0.1, max_iter=200, random_state=0)
    model.fit(train_df[FEATURES], train_df.label)
    test_df["model_score"] = model.predict_proba(test_df[FEATURES])[:, 1]

    test_df["rule_score"] = 1 / (1 + test_df.term_gap.abs()) - 0.1 * test_df.is_supplementary

    base = evaluate(test_df, "rule_score", te_p)
    ours = evaluate(test_df, "model_score", te_p)
    print(f"\n{'metric':<16}{'rules only':>12}{'rules + model':>15}")
    for m in base:
        print(f"{m:<16}{base[m]:>12.3f}{ours[m]:>15.3f}")

    stats_all = build_stats(students, purchases)
    full_df = student_frame(students, purchases, stats_all, books, train=True)
    model.fit(full_df[FEATURES], full_df.label)
    joblib.dump({"model": model, "stats": stats_all, "books": books}, HERE / "model.joblib")
    print("\nSaved model.joblib")


if __name__ == "__main__":
    main()
