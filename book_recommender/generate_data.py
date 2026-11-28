import random
from pathlib import Path

import pandas as pd

random.seed(42)
OUT = Path(__file__).parent / "data"
OUT.mkdir(exist_ok=True)
MAX_BOOKS = 100

SLOTS = [(l, s) for l in (100, 200, 300, 400) for s in (1, 2)]
COURSES = {
    "Computer Science": [
        "Introduction to Computer Science", "Programming Fundamentals I",
        "Programming Fundamentals II", "Discrete Mathematics",
        "Data Structures", "Computer Architecture",
        "Object-Oriented Programming", "Database Systems",
        "Operating Systems", "Algorithm Analysis",
        "Computer Networks", "Software Engineering",
        "Artificial Intelligence", "Compiler Construction",
        "Machine Learning", "Cybersecurity Fundamentals",
    ],
    "Accounting": [
        "Principles of Accounting I", "Business Mathematics",
        "Principles of Accounting II", "Introduction to Business",
        "Financial Accounting I", "Cost Accounting",
        "Financial Accounting II", "Business Law",
        "Management Accounting", "Taxation I",
        "Auditing and Assurance", "Corporate Finance",
        "Advanced Financial Reporting", "Taxation II",
        "Forensic Accounting", "Strategic Management",
    ],
    "Economics": [
        "Principles of Economics I", "Mathematics for Economists",
        "Principles of Economics II", "Introduction to Statistics",
        "Microeconomic Theory I", "Macroeconomic Theory I",
        "Microeconomic Theory II", "Macroeconomic Theory II",
        "Econometrics I", "Public Finance",
        "International Economics", "Development Economics",
        "Econometrics II", "Monetary Economics",
        "Economic Policy Analysis", "Research Methods in Economics",
    ],
    "Mass Communication": [
        "Introduction to Mass Communication", "Writing for the Media",
        "Principles of Journalism", "Communication Theory",
        "News Reporting", "Broadcast Writing",
        "Public Relations Principles", "Media Law and Ethics",
        "Feature Writing", "Advertising Principles",
        "Media Research Methods", "Digital Media Production",
        "Media Management", "Development Communication",
        "International Communication", "Project in Mass Communication",
    ],
    "Nursing Science": [
        "Anatomy and Physiology I", "Fundamentals of Nursing",
        "Anatomy and Physiology II", "Biochemistry for Nurses",
        "Medical-Surgical Nursing I", "Pharmacology I",
        "Medical-Surgical Nursing II", "Microbiology",
        "Maternal and Child Health Nursing", "Community Health Nursing",
        "Mental Health Nursing", "Nursing Research",
        "Nursing Management", "Advanced Pharmacology",
        "Critical Care Nursing", "Nursing Ethics",
    ],
}
GENERAL = [
    ("Use of English I", 100, 1), ("Use of English II", 100, 2),
    ("Philosophy and Logic", 100, 2), ("Peace and Conflict Studies", 200, 1),
    ("Entrepreneurship", 300, 1),
]


def build_books() -> pd.DataFrame:
    rows, n = [], 1
    entries = []
    for dept, names in COURSES.items():
        for i, name in enumerate(names):
            level, sem = SLOTS[i // 2]
            entries.append((dept, name, level, sem))
    entries += [("General", name, l, s) for name, l, s in GENERAL]

    for dept, name, level, sem in entries:
        code_prefix = "".join(w[0] for w in dept.split()).upper() if dept != "General" else "GNS"
        code = f"{code_prefix}{level + sem}"
        variants = [("Core Text", False)]
        if random.random() < 0.4:
            variants.append(("Study Guide", True))
        for label, supp in variants:
            rows.append({
                "book_id": f"B{n:03d}",
                "title": f"{name}: {label}",
                "author": f"Author {n:03d}",
                "department": dept,
                "level": level,
                "semester": sem,
                "course_code": code,
                "is_supplementary": int(supp),
                "price": random.choice([3000, 3500, 4500, 5000, 6000, 7500, 9000]),
                "description": f"{label} for {name} ({dept}, level {level}, semester {sem}).",
            })
            n += 1
    books = pd.DataFrame(rows)
    if len(books) > MAX_BOOKS:
        core = books[books.is_supplementary == 0]
        supplementary = books[books.is_supplementary == 1]
        selected = []
        departments = [*COURSES, "General"]

        while len(core) + len(selected) < MAX_BOOKS:
            added = False
            for dept in departments:
                available = supplementary[
                    (supplementary.department == dept)
                    & ~supplementary.index.isin(selected)
                ]
                if not available.empty:
                    selected.append(available.index[0])
                    added = True
                    if len(core) + len(selected) == MAX_BOOKS:
                        break
            if not added:
                break

        books = books.loc[sorted([*core.index, *selected])].reset_index(drop=True)
        books["book_id"] = [f"B{i:03d}" for i in range(1, len(books) + 1)]
        books["author"] = [f"Author {i:03d}" for i in range(1, len(books) + 1)]
    return books


def p_buy(student, book, pop) -> float:
    same_dept = book.department == student["department"]
    general = book.department == "General"
    if not (same_dept or general):
        return 0.008
    gap = ((student["level"] - book.level) // 100) * 2 + (student["semester"] - book.semester)
    if gap < 0:
        p = 0.03
    elif gap == 0:
        p = 0.70
    elif gap <= 2:
        p = 0.10
    else:
        p = 0.03
    if general:
        p *= 0.7
    if book.is_supplementary:
        p *= 0.45
    return min(p * pop, 0.95)


def main(n_students: int = 500):
    books = build_books()
    pop = {b: random.uniform(0.7, 1.3) for b in books.book_id}

    depts = list(COURSES)
    students = pd.DataFrame({
        "student_id": [f"24/{i:04d}" for i in range(1, n_students + 1)],
        "department": [random.choice(depts) for _ in range(n_students)],
        "level": [random.choice([100, 200, 300, 400]) for _ in range(n_students)],
        "semester": [random.choice([1, 2]) for _ in range(n_students)],
    })

    purchases = []
    for s in students.to_dict("records"):
        for b in books.itertuples():
            if random.random() < p_buy(s, b, pop[b.book_id]):
                purchases.append({"student_id": s["student_id"], "book_id": b.book_id})
    purchases = pd.DataFrame(purchases)

    books.to_csv(OUT / "books.csv", index=False)
    students.to_csv(OUT / "students.csv", index=False)
    purchases.to_csv(OUT / "purchases.csv", index=False)
    print(f"books={len(books)} students={len(students)} purchases={len(purchases)}")


if __name__ == "__main__":
    main()
