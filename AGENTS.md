# Repository guide

- Setup: create a Python 3.11 virtual environment and run `pip install -r requirements.txt`.
- Index: `python -m src.run_indexing`.
- Run: `streamlit run app.py` or `uvicorn src.api:app --host 0.0.0.0 --port 8000`.
- Test: `python -m pytest tests/ -v`.
- Lint: install the development extras (`pip install -e ".[dev]"`), then run `python -m ruff check .`.
- Build: `docker build -f Dockerfile.vercel -t regulatory-compliance-rag .`.
- The above commands were identified from project files; a clean installation and build have not been verified.

## Directory map

- `src/`: API, configuration, ingestion, indexing, retrieval, and generation.
- `eval/`: benchmark dataset, metrics, runner, and saved reports.
- `tests/`: automated tests; `app.py`: Streamlit interface.
- `data/`: local corpus and index artifacts; `screenshots/`: README images.

## Conventions

- Follow the existing Python and Pydantic conventions and add tests for behavior changes.
- Treat generated corpus documents and evaluation claims according to their actual provenance and implementation.
- Keep credentials out of version control; use environment configuration.
