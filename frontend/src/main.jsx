import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";

function formatPrice(price) {
  return new Intl.NumberFormat("en-NG", {
    style: "currency",
    currency: "NGN",
    maximumFractionDigits: 0,
  }).format(price);
}

function App() {
  const [options, setOptions] = useState({ departments: [], levels: [], semesters: [] });
  const [department, setDepartment] = useState("");
  const [level, setLevel] = useState("");
  const [semester, setSemester] = useState("");
  const [count, setCount] = useState(5);
  const [books, setBooks] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [searched, setSearched] = useState(false);

  useEffect(() => {
    fetch("/api/options")
      .then((response) => response.json())
      .then((data) => {
        setOptions(data);
        setDepartment(data.departments[0] || "");
        setLevel(String(data.levels[0] || ""));
        setSemester(String(data.semesters[0] || ""));
      })
      .catch(() => setError("Could not load the course catalog."));
  }, []);

  async function getRecommendations(event) {
    event?.preventDefault();
    setLoading(true);
    setError("");
    setSearched(true);

    try {
      const response = await fetch("/api/recommendations", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          department,
          level: Number(level),
          semester: Number(semester),
          k: Number(count),
        }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Unable to fetch recommendations.");
      setBooks(data.recommendations);
    } catch (requestError) {
      setError(requestError.message);
      setBooks([]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main>
      <nav className="nav">
        <button className="brand" onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}>
          <span className="brand-mark">c</span>
          <span>courseShelf</span>
        </button>
        <a href="#recommendations">Recommendations</a>
      </nav>

      <section className="hero">
        <div className="hero-copy">
          <p className="eyebrow">Curated for your course</p>
          <h1>Find the right books for <em>your next class.</em></h1>
          <p className="subtitle">
            Choose your department and academic term to discover recommended texts.
          </p>
        </div>

        <form className="search-panel" onSubmit={getRecommendations}>
          <div className="field field-wide">
            <label htmlFor="department">Department</label>
            <select id="department" value={department} onChange={(e) => setDepartment(e.target.value)}>
              {options.departments.map((item) => <option key={item}>{item}</option>)}
            </select>
          </div>
          <div className="field">
            <label htmlFor="level">Level</label>
            <select id="level" value={level} onChange={(e) => setLevel(e.target.value)}>
              {options.levels.map((item) => <option key={item} value={item}>{item}</option>)}
            </select>
          </div>
          <div className="field">
            <label htmlFor="semester">Semester</label>
            <select id="semester" value={semester} onChange={(e) => setSemester(e.target.value)}>
              {options.semesters.map((item) => <option key={item} value={item}>Semester {item}</option>)}
            </select>
          </div>
          <div className="field">
            <label htmlFor="count">Results</label>
            <select id="count" value={count} onChange={(e) => setCount(e.target.value)}>
              {[3, 5, 8, 10].map((item) => <option key={item} value={item}>{item} books</option>)}
            </select>
          </div>
          <button className="primary-button" type="submit" disabled={loading}>
            {loading ? "Finding books..." : "Find books"}
            <span aria-hidden="true">→</span>
          </button>
        </form>
      </section>

      <section className="results" id="recommendations">
        <div className="results-heading">
          <div>
            <p className="eyebrow">Your reading list</p>
            <h2>{searched ? "Recommended for you" : "Popular this term"}</h2>
          </div>
          {searched && !loading && books.length > 0 && (
            <p className="result-count">{books.length} results</p>
          )}
        </div>

        {error && <div className="message error">{error}</div>}

        {loading && (
          <div className="book-grid">
            {[1, 2, 3].map((item) => <div className="skeleton" key={item} />)}
          </div>
        )}

        {!loading && books.length > 0 && (
          <div className="book-grid">
            {books.map((book, index) => (
              <article className="book-card" key={book.book_id}>
                <div className="card-top">
                  <span className="rank">{String(index + 1).padStart(2, "0")}</span>
                  <span className="match">{Math.round(book.score * 100)}% match</span>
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

        {!loading && searched && !error && books.length === 0 && (
          <div className="message">No matching books were found for this selection.</div>
        )}
      </section>
    </main>
  );
}

createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
