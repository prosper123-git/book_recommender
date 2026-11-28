# CourseShelf Book Recommender

CourseShelf is a full-stack book recommendation app for university course materials. It uses a rule-based stage to select relevant books for a department and academic term, then ranks candidates with a trained machine-learning model.

The React frontend is served by Flask from `frontend/dist`. The Flask API provides catalog options and ranked recommendations.

## Features

- Filter books by department, academic level, semester, and result count
- Rank department-specific and general university books
- Exclude books from a recommendation request
- Compare the machine-learning ranker against a rules-only baseline
- Generate synthetic catalog and purchase data for local experiments

## Tech Stack

- **Frontend:** React, Vite
- **Backend:** Flask, Flask-CORS
- **ML/data:** pandas, NumPy, scikit-learn, joblib

## Project Structure

```text
book_recommender/
├── app.py                         # Flask API and static frontend server
├── requirements.txt               # Python dependencies
├── book_recommender/
│   ├── core.py                    # Candidate filtering and feature engineering
│   ├── recommend.py               # Recommendation logic and CLI
│   ├── train.py                   # Model training and evaluation
│   ├── generate_data.py           # Synthetic data generator
│   ├── model.joblib               # Trained recommendation model
│   └── data/
│       ├── books.csv
│       ├── students.csv
│       └── purchases.csv
└── frontend/
    ├── src/main.jsx               # React application
    ├── src/styles.css
    └── package.json
```

## Prerequisites

- Python 3.10 or newer
- Node.js and npm

## Installation

Create and activate a virtual environment from the project root:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

Install the backend dependencies:

```powershell
pip install -r requirements.txt
```

Install the frontend dependencies:

```powershell
cd frontend
npm install
cd ..
```

## Running the Application

Build the React frontend:

```powershell
cd frontend
npm run build
cd ..
```

Start Flask:

```powershell
python app.py
```

Open `http://localhost:5000`.

For frontend development, run Vite in one terminal:

```powershell
cd frontend
npm run dev
```

Run Flask in another terminal from the project root:

```powershell
python app.py
```

## Deploying to Vercel

**Live app:** [bookrecommender-psi.vercel.app](https://bookrecommender-psi.vercel.app)

The root `vercel.json` configures two services in one Vercel project: the Vite
frontend in `frontend/` and the Flask API in `book_recommender/`. Requests under
`/api/` are routed to Flask; all other requests go to the frontend.

1. Push the repository to GitHub and import it as a Vercel project. Keep the
   project root set to the repository root.
2. Deploy. Vercel builds each service from its own directory using its local
   package or Python dependency manifest.

The backend service pins the Python version and dependencies required to load
the checked-in `model.joblib`. For local Vercel-style development, install the
Vercel CLI and run `vercel dev` from the repository root.

## Command-Line Recommendations

Run the recommendation engine directly:

```powershell
python book_recommender/recommend.py "Computer Science" 300 1
```

Arguments are:

1. Department
2. Academic level, such as `100`, `200`, `300`, or `400`
3. Semester, `1` or `2`

## API

### Get catalog options

```text
GET /api/options
```

Example response:

```json
{
  "departments": ["Accounting", "Computer Science"],
  "levels": [100, 200, 300, 400],
  "semesters": [1, 2]
}
```

### Get recommendations

```text
POST /api/recommendations
Content-Type: application/json
```

Example body:

```json
{
  "department": "Computer Science",
  "level": 300,
  "semester": 1,
  "k": 5,
  "exclude": ["B001"]
}
```

The API returns the ranked books and the number of results.

## Training the Model

Generate the synthetic datasets:

```powershell
python book_recommender/generate_data.py
```

Train and evaluate the ranking model:

```powershell
python book_recommender/train.py
```

Training writes `book_recommender/model.joblib`. It uses an 80/20 student split, compares the model with a rules-only baseline, and then refits on all students for the saved model.

The generated data is synthetic; replace it with real student, catalog, and purchase data before using the system as a production recommender.
