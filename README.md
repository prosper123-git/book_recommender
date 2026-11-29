# CourseShelf Book Recommender

CourseShelf is a small website that suggests course books based on a student's
department, level, and semester.

## How it works

1. The website asks the student for their department and academic term.
2. Flask removes books that do not fit those choices.
3. The model gives each remaining book a score.
4. The website displays the highest-scoring books first.

The score is an estimate based on the sample purchase data. It is not a promise
that a student will buy a particular book.

## Project map

Start with these files:

| File | What it does |
| --- | --- |
| `frontend/src/main.jsx` | Shows the website and sends the student's choices |
| `app.py` | Starts Flask and serves the built website |
| `book_recommender/api.py` | Receives website requests and returns data |
| `book_recommender/core.py` | Filters books and prepares information for the model |
| `book_recommender/recommend.py` | Uses the saved model to rank books |
| `book_recommender/train.py` | Trains and checks the recommendation model |
| `book_recommender/generate_data.py` | Creates fictional example data |
| `book_recommender/data/` | Stores the book, student, and purchase CSV files |

For a detailed, beginner-level explanation of the model, read
[MODELING.md](MODELING.md).

## Run the website on Windows

You need Python 3.12 and Node.js installed.

### 1. Install Python packages

Run these commands from the project folder:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Build the website

```powershell
cd frontend
npm install
npm run build
cd ..
```

### 3. Start the app

```powershell
python app.py
```

Open `http://localhost:5000` in a browser.

## Train the model again

The project includes sample CSV data and a saved model. To recreate them, run
these commands from the project folder:

```powershell
python book_recommender/generate_data.py
python book_recommender/train.py
```

The first command creates fictional books, students, and purchases. The second
command trains the model, prints a few evaluation scores, and saves
`book_recommender/model.joblib`.

## API routes

- `GET /api/options` returns the departments, levels, and semesters for the
  website's dropdowns.
- `POST /api/recommendations` accepts a department, level, semester, and number
  of books to return.

Example request:

```json
{
  "department": "Computer Science",
  "level": 300,
  "semester": 1,
  "k": 5
}
```

The API also accepts an optional `exclude` list of book IDs.

## Important note about the data

The included purchase history is computer-generated example data. It is useful
for learning how the project works, but its results do not prove that the model
will make good recommendations for real students.
