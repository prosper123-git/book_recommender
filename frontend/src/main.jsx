import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";


// Show prices in Nigerian naira with no decimal places.
function formatPrice(price) {
  return new Intl.NumberFormat("en-NG", {
    style: "currency",
    currency: "NGN",
    maximumFractionDigits: 0,
  }).format(price);
}


function App() {
  // These values remember the dropdown choices and the current page status.
  const [options, setOptions] = useState({
    departments: [],
    levels: [],
    semesters: [],
  });
  const [department, setDepartment] = useState("");
  const [level, setLevel] = useState("");
  const [semester, setSemester] = useState("");
  const [resultCount, setResultCount] = useState(5);
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [hasSearched, setHasSearched] = useState(false);

  // Load the dropdown choices once when the page first opens.
  useEffect(() => {
    fetch("/api/options")
      .then((response) => response.json())
      .then((data) => {
        setOptions(data);

        // Start with the first choice available in each dropdown.
        setDepartment(data.departments[0] || "");
        setLevel(String(data.levels[0] || ""));
        setSemester(String(data.semesters[0] || ""));
      })
      .catch(() => {
        setError("Could not load the course catalog.");
      });
  }, []);

  // Send the selected department and term to Flask and get book suggestions.
  async function getRecommendations(event) {
    event?.preventDefault();
    setLoading(true);
    setError("");
    setHasSearched(true);

    try {
      const response = await fetch("/api/recommendations", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          department,
          level: Number(level),
          semester: Number(semester),
          k: Number(resultCount),
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.error || "Unable to fetch recommendations.",
        );
      }

      setRecommendations(data.recommendations);
    } catch (requestError) {
      setError(requestError.message);
      setRecommendations([]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main>
      <nav className="nav">
        <button
          className="brand"
          onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}
        >
          <span className="brand-mark">c</span>
          <span>courseShelf</span>
        </button>
        <a href="#recommendations">Recommendations</a>
      </nav>

      <section className="hero">
        <div className="hero-copy">
          <p className="eyebrow">Curated for your course</p>
          <h1>
            Find the right books for <em>your next class.</em>
          </h1>
          <p className="subtitle">
            Choose your department and academic term to discover recommended
            texts.
          </p>
        </div>

        <form className="search-panel" onSubmit={getRecommendations}>
          <div className="field field-wide">
            <label htmlFor="department">Department</label>
            <select
              id="department"
              value={department}
              onChange={(event) => setDepartment(event.target.value)}
            >
              {options.departments.map((departmentOption) => (
                <option key={departmentOption}>{departmentOption}</option>
              ))}
            </select>
          </div>

          <div className="field">
            <label htmlFor="level">Level</label>
            <select
              id="level"
              value={level}
              onChange={(event) => setLevel(event.target.value)}
            >
              {options.levels.map((levelOption) => (
                <option key={levelOption} value={levelOption}>
                  {levelOption}
                </option>
              ))}
            </select>
          </div>

          <div className="field">
            <label htmlFor="semester">Semester</label>
            <select
              id="semester"
              value={semester}
              onChange={(event) => setSemester(event.target.value)}
            >
              {options.semesters.map((semesterOption) => (
                <option key={semesterOption} value={semesterOption}>
                  Semester {semesterOption}
                </option>
              ))}
            </select>
          </div>

          <div className="field">
            <label htmlFor="count">Results</label>
            <select
              id="count"
              value={resultCount}
              onChange={(event) => setResultCount(event.target.value)}
            >
              {[3, 5, 8, 10].map((numberOfBooks) => (
                <option key={numberOfBooks} value={numberOfBooks}>
                  {numberOfBooks} books
                </option>
              ))}
            </select>
          </div>

          <button
            className="primary-button"
            type="submit"
            disabled={loading}
          >
            {loading ? "Finding books..." : "Find books"}
            <span aria-hidden="true">→</span>
          </button>
        </form>
      </section>

      <section className="results" id="recommendations">
        <div className="results-heading">
          <div>
            <p className="eyebrow">Your reading list</p>
            <h2>
              {hasSearched ? "Recommended for you" : "Popular this term"}
            </h2>
          </div>

          {hasSearched && !loading && recommendations.length > 0 && (
            <p className="result-count">
              {recommendations.length} results
            </p>
          )}
        </div>

        {error && <div className="message error">{error}</div>}

        {loading && (
          <div className="book-grid">
            {[1, 2, 3].map((placeholder) => (
              <div className="skeleton" key={placeholder} />
            ))}
          </div>
        )}

        {!loading && recommendations.length > 0 && (
          <div className="book-grid">
            {recommendations.map((book, index) => (
              <article className="book-card" key={book.book_id}>
                <div className="card-top">
                  <span className="rank">
                    {String(index + 1).padStart(2, "0")}
                  </span>
                  {/* Turn the model's 0-to-1 score into a percentage. */}
                  <span className="match">
                    {Math.round(book.score * 100)}% match
                  </span>
                </div>

                <div className="book-cover">
                  <span className="cover-course">{book.course_code}</span>
                  <h3>{book.title}</h3>
                  <span className="cover-author">{book.department}</span>
                </div>

                <div className="book-details">
                  <div>
                    <span>Course code</span>
                    <strong>{book.course_code}</strong>
                  </div>
                  <div>
                    <span>Price</span>
                    <strong>{formatPrice(book.price)}</strong>
                  </div>
                </div>
              </article>
            ))}
          </div>
        )}

        {!loading &&
          hasSearched &&
          !error &&
          recommendations.length === 0 && (
            <div className="message">
              No matching books were found for this selection.
            </div>
          )}
      </section>
    </main>
  );
}


createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
