"""Create a small, fictional catalog and purchase history for experiments."""

import random
from pathlib import Path

import pandas as pd

# Use a fixed seed so the same sample data is created each time.
random.seed(42)
DATA_FOLDER = Path(__file__).parent / "data"
DATA_FOLDER.mkdir(exist_ok=True)
MAX_BOOKS = 100

# The sample catalog has two semesters for each of four academic levels.
ACADEMIC_TERMS = [
    (level, semester)
    for level in (100, 200, 300, 400)
    for semester in (1, 2)
]

# Course titles are fictional examples used to build the sample catalog.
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
    """Create the book catalog, including some optional study guides."""
    book_rows = []
    next_book_number = 1
    course_entries = []

    # Assign every department course to a level and semester.
    for department, course_names in COURSES.items():
        for course_index, course_name in enumerate(course_names):
            level, semester = ACADEMIC_TERMS[course_index // 2]
            course_entries.append(
                (department, course_name, level, semester)
            )

    # General courses can be recommended to students from any department.
    for course_name, level, semester in GENERAL:
        course_entries.append(("General", course_name, level, semester))

    for department, course_name, level, semester in course_entries:
        if department == "General":
            code_prefix = "GNS"
        else:
            department_initials = [
                word[0] for word in department.split()
            ]
            code_prefix = "".join(department_initials).upper()

        course_code = f"{code_prefix}{level + semester}"

        # Every course gets a core text. Some also get a study guide.
        book_types = [("Core Text", False)]
        if random.random() < 0.4:
            book_types.append(("Study Guide", True))

        for book_type, is_supplementary in book_types:
            book_rows.append({
                "book_id": f"B{next_book_number:03d}",
                "title": f"{course_name}: {book_type}",
                "author": f"Author {next_book_number:03d}",
                "department": department,
                "level": level,
                "semester": semester,
                "course_code": course_code,
                "is_supplementary": int(is_supplementary),
                "price": random.choice([3000, 3500, 4500, 5000, 6000, 7500, 9000]),
                "description": (
                    f"{book_type} for {course_name} ({department}, "
                    f"level {level}, semester {semester})."
                ),
            })
            next_book_number += 1

    books = pd.DataFrame(book_rows)
    if len(books) > MAX_BOOKS:
        # Keep all core texts, then add study guides fairly across departments
        # until the catalog reaches its maximum size.
        core_books = books[books.is_supplementary == 0]
        supplementary = books[books.is_supplementary == 1]
        selected_supplementary_indexes = []
        departments = [*COURSES, "General"]

        while (
            len(core_books) + len(selected_supplementary_indexes)
            < MAX_BOOKS
        ):
            added_a_book = False
            for department in departments:
                available_books = supplementary[
                    (supplementary.department == department)
                    & ~supplementary.index.isin(
                        selected_supplementary_indexes
                    )
                ]
                if not available_books.empty:
                    selected_supplementary_indexes.append(
                        available_books.index[0]
                    )
                    added_a_book = True
                    if (
                        len(core_books)
                        + len(selected_supplementary_indexes)
                        == MAX_BOOKS
                    ):
                        break
            if not added_a_book:
                break

        selected_indexes = [
            *core_books.index,
            *selected_supplementary_indexes,
        ]
        books = books.loc[sorted(selected_indexes)].reset_index(drop=True)
        books["book_id"] = [f"B{i:03d}" for i in range(1, len(books) + 1)]
        books["author"] = [f"Author {i:03d}" for i in range(1, len(books) + 1)]
    return books


def purchase_probability(student, book, popularity) -> float:
    """Estimate a fictional chance that a student buys a particular book."""
    is_same_department = book.department == student["department"]
    is_general_course = book.department == "General"

    if not (is_same_department or is_general_course):
        return 0.008

    term_gap = (
        ((student["level"] - book.level) // 100) * 2
        + student["semester"]
        - book.semester
    )

    if term_gap < 0:
        chance = 0.03
    elif term_gap == 0:
        chance = 0.70
    elif term_gap <= 2:
        chance = 0.10
    else:
        chance = 0.03

    if is_general_course:
        chance *= 0.7
    if book.is_supplementary:
        chance *= 0.45

    return min(chance * popularity, 0.95)


def main(n_students: int = 500):
    """Create the catalog, fictional students, and their simulated purchases."""
    books = build_books()
    popularity_by_book_id = {
        book_id: random.uniform(0.7, 1.3)
        for book_id in books.book_id
    }

    departments = list(COURSES)
    # Give every sample student a department, level, and semester.
    students = pd.DataFrame({
        "student_id": [f"24/{i:04d}" for i in range(1, n_students + 1)],
        "department": [
            random.choice(departments) for _ in range(n_students)
        ],
        "level": [random.choice([100, 200, 300, 400]) for _ in range(n_students)],
        "semester": [random.choice([1, 2]) for _ in range(n_students)],
    })

    # Simulate each student's purchase of each book.
    purchases = []
    for student in students.to_dict("records"):
        for book in books.itertuples():
            chance_of_purchase = purchase_probability(
                student,
                book,
                popularity_by_book_id[book.book_id],
            )
            if random.random() < chance_of_purchase:
                purchases.append({
                    "student_id": student["student_id"],
                    "book_id": book.book_id,
                })
    purchases = pd.DataFrame(purchases)

    # Save the three tables as CSV files for training and app use.
    books.to_csv(DATA_FOLDER / "books.csv", index=False)
    students.to_csv(DATA_FOLDER / "students.csv", index=False)
    purchases.to_csv(DATA_FOLDER / "purchases.csv", index=False)
    print(f"books={len(books)} students={len(students)} purchases={len(purchases)}")


if __name__ == "__main__":
    main()
