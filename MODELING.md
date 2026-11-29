# How the Recommendation Model Works

This note explains the model in plain language. The project follows this path:

**student choices → suitable books → book details → model scores → ranked list**

## The data

The model uses three CSV files in `book_recommender/data/`:

- `books.csv`: details about each book.
- `students.csv`: each student's department, level, and semester.
- `purchases.csv`: which books each student bought.

The included data is generated for practice. It does not describe real students
or real purchase behavior.

## Step 1: Find suitable books

The recommender first removes books that do not fit the student's choices.
Books are kept if they belong to the student's department or are general
university books. Books from a later academic term are removed.

The code converts a level and semester into a term number so it can compare
terms. For example:

| Academic term | Term number |
| --- | ---: |
| 100 level, semester 1 | 1 |
| 100 level, semester 2 | 2 |
| 200 level, semester 1 | 3 |
| 300 level, semester 1 | 5 |

Earlier-term books remain eligible. The project assumes they might still be
useful to the student.

## Step 2: Describe each book with numbers

The model cannot work directly with a book title or a student's choices. The
code makes a row of numeric details, called **features**, for every possible
student-book pair:

| Feature | Plain meaning |
| --- | --- |
| `same_dept` | Is this book for the student's department? |
| `is_general` | Is it a general university book? |
| `term_gap` | How far is the book's term from the student's term? |
| `exact_term` | Is this book from the student's exact term? |
| `is_supplementary` | Is it a study guide instead of a core text? |
| `price` | How much does it cost? |
| `book_rate` | What share of all students bought it? |
| `peer_rate` | What share of similar students bought it? |

For this project, “similar students” means students in the same department,
level, and semester.

## Step 3: Teach the model from purchase examples

For each suitable student-book pair, the training code adds a label:

- `1` means the student bought the book.
- `0` means the student did not buy it.

The model looks for patterns between the features and these labels. For example,
it might learn that books from the student's current term or books popular with
similar students are more likely to be purchased.

The project uses a scikit-learn
`HistGradientBoostingClassifier`. You can think of it as a model that combines
many small decision steps to make a score.

When calculating popularity during training, the code removes the current
student's own purchase from the counts. This helps prevent the model from seeing
the answer inside its input features.

## Step 4: Check the model

The training program shuffles the students and sets aside 20% for testing. The
other 80% are used to teach the model. The same student is not placed in both
groups.

The program compares the model with a simple rule-based score. For each test
student, it checks the top five books:

- **Precision@5:** how many of the five suggestions were purchased, on average.
- **Recall@5:** how many of the student's purchases appeared among the five
  suggestions, on average.
- **Hit rate@5:** how often at least one purchased book appeared in the five.

These scores measure how well the model matches the example purchase data.
Because that data is generated, the scores should not be treated as proof of
real-world performance.

After checking the model, the program trains it again using all students and
saves it to `book_recommender/model.joblib`.

## Step 5: Make recommendations

When the website asks for recommendations, the backend:

1. Loads the saved model and book catalog.
2. Finds books suitable for the selected department and term.
3. Makes the eight features for each book.
4. Asks the model for a purchase-likelihood score.
5. Sorts the books from highest score to lowest.
6. Returns the requested number of books.

The website shows the score as a percentage. For example, `0.80` is displayed
as `80% match`. It is a model score based on the training data, not a guarantee
or a personalized promise.

## Where to look in the code

- `book_recommender/core.py`: term comparison, book filtering, and features.
- `book_recommender/train.py`: training examples, model training, and evaluation.
- `book_recommender/recommend.py`: ranking books for a website request.
- `book_recommender/api.py`: the routes used by the website.
- `frontend/src/main.jsx`: the form and recommendation cards.

## Limitations

- The model only considers the department, term, book information, and purchase
  counts included in the data.
- Books from future terms are excluded.
- The generated purchase data is fictional, so recommendations are for learning
  and demonstration.
- Real use would require suitable, carefully prepared real data and new model
  evaluation.
