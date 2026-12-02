# Zì Xí v4
Upload the contents (not the ZIP) to the existing GitHub repository root, including the core folder. Keep app.py as the Streamlit entry point. Preserve your own sample_characters.csv if customized.

Local: python -m pip install -r requirements.txt; python -m streamlit run app.py

Development API (separate, optional): python -m pip install -r requirements-api.txt; python -m uvicorn api:app --reload. Open http://127.0.0.1:8000/docs. This API exposes sample answer keys and is NOT suitable for public tests or production. No authentication or database integration yet. schema.sql is a proposed PostgreSQL schema, not a migration applied to a live database. Streamlit still uses temporary session state. React Native is a future step.

Tests: python -m pip install pytest; python -m pytest -q

Version 4 increases top padding on desktop and mobile and extracts reusable character, quiz, review and session functions. Existing modes and dataset import remain. Browser testing is still required.
