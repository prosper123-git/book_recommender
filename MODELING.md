# Modeling and Recommendation Logic

This project uses a two-stage recommendation process:

1. Filter the catalog to a smaller set of relevant books.
2. Rank those candidates with a machine-learning model.

The recommendation model is designed for tabular student and purchase data rather than text similarity.

## Data

The system uses three CSV files:

- `books.csv` contains the book catalog.
- `students.csv` contains one row per student.
- `purchases.csv` contains student-book purchase relationships.

### Student fields

- `student_id`: unique student identifier
- `department`: student's academic department
- `level`: academic level, such as 100 or 300
- `semester`: academic semester, normally 1 or 2

### Book fields

- `book_id`: unique book identifier
- `title`: title of the book
- `department`: department that uses the book
- `level`: academic level for the book
- `semester`: semester for the book
- `course_code`: associated course code
- `is_supplementary`: whether the book is a supplementary study guide
- `price`: book price

In `is_supplementary`, `0` means a core text and `1` means a supplementary study guide.

## Stage 1: Candidate Filtering

The candidate stage removes books that are unlikely to fit the student's current academic position.

A candidate must meet all of these rules:

- The book is assigned to the student's department.
- The book is marked as `General`.
- The book's academic position is not ahead of the student's current position.

General books are included because they may apply across multiple departments.

Academic terms are converted to an ordered index:

| Level | Semester | Term index |
| --- | --- | --- |
| 100 | 1 | 1 |
| 100 | 2 | 2 |
| 200 | 1 | 3 |
| 200 | 2 | 4 |
| 300 | 1 | 5 |
| 300 | 2 | 6 |
| 400 | 1 | 7 |
| 400 | 2 | 8 |

The formula is:

```text
term_index = ((level / 100) - 1) * 2 + semester
```

For integer levels, this means:

```text
term_index = ((level // 100) - 1) * 2 + semester
```

This stage may include earlier-term books so that students can find carry-over or resit materials.

## Stage 2: Candidate Ranking

A HistGradientBoostingClassifier ranks the candidates remaining after stage 1.

The model predicts whether a student is likely to purchase a candidate book. It uses the following features.

| Feature | Meaning |
| --- | --- |
| `same_dept` | 1 when the book belongs to the student's department |
| `is_general` | 1 when the book is a general university text |
| `term_gap` | Difference between the student's term and the book's term |
| `exact_term` | 1 when the book is from the student's exact term |
| `is_supplementary` | 1 for a supplementary guide |
| `price` | Book price |
| `book_rate` | Fraction of students who purchased this book |
| `peer_rate` | Fraction of students in the same department, level, and semester who purchased this book |

### Purchase rates

The overall book purchase rate is calculated as:

```text
book_rate = purchases of the book / number of students
```

The peer purchase rate is calculated as:

```text
peer_rate = purchases by students in the matching group / number of students in the matching group
```

The matching group consists of students with the same department, level, and semester.

During training, the current student's purchase is removed from the relevant counts. This leave-one-out calculation prevents the model from using the row's own label as an obvious feature.

## Training Labels

For a student and candidate book pair:

- `label = 1` if the student purchased the book.
- `label = 0` if the student did not purchase the book.

The model therefore learns from one student-book row for every candidate generated for each student.

## Training and Evaluation

The training data is split by student, not by individual student-book row:

- 80% of students are used for training.
- 20% of students are held out for testing.

Splitting by student ensures that the test set contains students the model has not encountered during training.

Purchase statistics for training are calculated only from the training students. Their test-set purchases are not used when computing feature rates.

The model is configured with:

- `max_depth = 4`
- `learning_rate = 0.1`
- `max_iter = 200`
- `random_state = 0`

### Baseline

A rule-only baseline is included for comparison. It favors:

- Books from the student's current term
- Then more recent earlier-term books
- Core texts over supplementary guides

### Metrics

For each held-out student, the top five recommendations are evaluated using:

- `precision@5`: purchased books in the top five divided by five
- `recall@5`: purchased books in the top five divided by all purchased books
- `hit_rate@5`: 1 if at least one purchased book appears in the top five

After evaluation, the model is retrained on all available students and saved to `book_recommender/model.joblib`.

## Request Exclusions

The API accepts an optional `exclude` list of book IDs. Excluded books are removed from the candidate set before ranking.

This is useful when a student already owns a book and should not receive it again.

## Result Count

The API accepts a value called `k`, then limits it to the range 1–20:

```text
k = minimum(maximum(requested_k, 1), 20)
```

The frontend currently offers 3, 5, 8, or 10 results.

## Frontend Process

The frontend is a React application built with Vite. It collects the user's academic choices and displays the ranked books returned by the Flask API.

### Loading catalog options

When the application loads, React sends:

```text
GET /api/options
```

The response contains the available departments, academic levels, and semesters. React stores these values in the `options` state and selects the first department, level, and semester as the initial form values.

### Managing form state

The frontend keeps the user's selections in separate React state variables:

- `department`
- `level`
- `semester`
- `count`

Selecting a dropdown option updates the corresponding state value. The result-count dropdown offers 3, 5, 8, or 10 books.

Other state variables control the interface:

- `books` stores the returned recommendations.
- `loading` indicates that a request is in progress.
- `error` stores a catalog or recommendation error.
- `searched` records whether the user has submitted the form.

### Submitting a recommendation request

When the form is submitted, the frontend sends:

```text
POST /api/recommendations
Content-Type: application/json
```

The request body contains:

```json
{
  "department": "Computer Science",
  "level": 300,
  "semester": 1,
  "k": 5
}
```

The frontend does not currently send an `exclude` list. The backend supports this optional field for students or API callers that need to omit books already owned.

### Loading, success, and error states

Before sending the request, the frontend clears the previous error and sets `loading` to true. While loading, the results section displays placeholder skeleton cards.

On success, the returned recommendations are stored in `books`, and the loading state is cleared.

On failure, the frontend:

- Uses an error message returned by the API or a default request message.
- Stores the message in `error`.
- Clears any previous recommendations.

The interface displays the error and does not show stale results.

### Rendering recommendations

Each recommendation is displayed as a card containing:

- Ranking position
- Model match percentage
- Book title
- Course code
- Price

The match percentage is calculated in React with:

```javascript
Math.round(book.score * 100)
```

For example, a model score of `0.804091` is displayed as 80% match. This is a display conversion of the purchase probability returned by the model.

If a successful search returns no books, the frontend displays a no-results message.

## Synthetic Data

`generate_data.py` creates simulated catalog, student, and purchase data. Purchase probabilities favor:

- The student's current term
- More recent earlier terms
- Books from the student's department or the General category
- Core texts more than supplementary guides

The synthetic data demonstrates the recommendation pipeline, but it should not be treated as evidence of real-world model quality.

## Important Limitations

- The model currently recommends only books that are from the student's department or marked General.
- Future-term books are excluded.
- Cold-start behavior is limited because ranking depends on purchase statistics.
- Synthetic purchase patterns can make model performance misleading.
- Real data should be cleaned and retrained before production use.
