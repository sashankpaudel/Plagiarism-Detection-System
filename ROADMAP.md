# Roadmap

Each item is sized for one focused session (30–90 min) and one commit or small PR.
Tick the box in the same commit that completes it.

## Week 1: code quality
- [ ] Rename `ConsineSim.py` to `cosine_similarity.py` and update imports
- [ ] Convert camelCase functions to snake_case (`findSimilarity` → `find_similarity`, etc.) and enable ruff's `N` rules
- [ ] Rename `url.py` to `urls.py` (Django convention) and give the view functions descriptive names (`test` → `web_check_text`, …)
- [ ] Add type hints to `algorithm/` and run `mypy` in CI
- [ ] Replace the hard-coded form `action="/test/"` URLs in templates with `{% url %}` tags
- [ ] Add a `max_length` limit and file size limit (e.g. 5 MB) for uploads, with a friendly error
- [ ] Add a test for PDF extraction (generate a small PDF in the test with `pypdf`)

## Week 2: better algorithm
- [ ] Explain the scoring formula in `main.findSimilarity` with docstrings, then simplify it
- [ ] Use TF-IDF (`scikit-learn`'s `TfidfVectorizer`) for document comparison and compare against the current TF-only result
- [ ] Add stemming/lemmatization (NLTK `WordNetLemmatizer`) as an option
- [ ] Add n-gram shingling + Jaccard similarity as a second metric (catches reordered copying)
- [ ] Highlight the matching sentences between two documents in the compare view
- [ ] Cache web search results per query (Django cache) to save API quota
- [ ] Run the web searches concurrently (`concurrent.futures.ThreadPoolExecutor`)

## Week 3: product features
- [ ] Show per-source percentages as a bar chart (Chart.js is already loaded)
- [ ] Add a "Download report" button that exports the results as PDF or CSV
- [ ] Save each check to the database (model + migration) and add a history page
- [ ] Compare one document against many uploaded documents (class assignment use case)
- [ ] Add a REST API endpoint (`/api/compare/`) with Django REST Framework, plus tests
- [ ] Support multilingual stop words (detect language with `langdetect`)

## Week 4: UI and deployment
- [ ] Upgrade the templates from Bootstrap 4 + MDB to Bootstrap 5 and fix the mobile layout
- [ ] Add a base template so the two pages share the navbar and scripts
- [ ] Add a Dockerfile and `docker compose up` instructions
- [ ] Serve static files with WhiteNoise and add production security settings (`SECURE_*`, HSTS)
- [ ] Deploy to a free host (Render, Railway or Fly.io) and add the live link to the README
- [ ] Add screenshots/GIF of the app to the README

## Ongoing
- [ ] Keep dependencies updated (enable Dependabot in `.github/dependabot.yml`)
- [ ] Raise test coverage above 90% (`pytest --cov`) and add a coverage badge
- [ ] Write a short blog post / LinkedIn article on how the algorithm works
