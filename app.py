"""Start the website and its Flask API during local development."""

import sys
from pathlib import Path

from flask import send_from_directory


PROJECT_FOLDER = Path(__file__).resolve().parent
BACKEND_FOLDER = PROJECT_FOLDER / "book_recommender"

# Add the backend folder so its API and recommendation modules can be imported.
sys.path.insert(0, str(BACKEND_FOLDER))

from api import app


# Serve the built React website from the same Flask server.
FRONTEND_BUILD_FOLDER = PROJECT_FOLDER / "frontend" / "dist"
app.static_folder = str(FRONTEND_BUILD_FOLDER)
app.static_url_path = ""


@app.get("/")
def home_page():
    """Show the React application's main HTML page."""
    return send_from_directory(app.static_folder, "index.html")


@app.get("/<path:path>")
def website_files(path):
    """Serve a frontend file, or return the app page for a frontend route."""
    requested_file = Path(app.static_folder) / path

    if requested_file.is_file():
        return send_from_directory(app.static_folder, path)

    return send_from_directory(app.static_folder, "index.html")


if __name__ == "__main__":
    app.run(debug=True, port=5000)
