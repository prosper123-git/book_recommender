import sys
from pathlib import Path

from flask import send_from_directory

ROOT = Path(__file__).resolve().parent
BACKEND_DIR = ROOT / "book_recommender"
sys.path.insert(0, str(BACKEND_DIR))

from api import app

app.static_folder = str(ROOT / "frontend" / "dist")
app.static_url_path = ""


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/<path:path>")
def static_files(path):
    file_path = Path(app.static_folder) / path
    if file_path.is_file():
        return send_from_directory(app.static_folder, path)
    return send_from_directory(app.static_folder, "index.html")


if __name__ == "__main__":
    app.run(debug=True, port=5000)
