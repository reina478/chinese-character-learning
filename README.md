# 字習 · Zì Xí — Streamlit prototype

## Run locally

1. Install Python 3.10 or later.
2. Open a terminal in this folder.
3. Run:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

On Windows activate with `.venv\Scripts\activate` instead.

4. Open `http://localhost:8501` if it does not open automatically.

## Features
- Learning mode: self-report Know / Don't know, then optionally reveal answers.
- Test mode: answers remain hidden until the session ends.
- Progress counts, session summary, CSV export, and review of missed characters.
- Import CSV or XLSX using the sidebar.

## Dataset columns
`Character`, `Zhuyin`, `Pinyin`, `Meaning`, `Phrase`, `Sentence Example`.

## Limitations
This MVP stores responses in Streamlit session state. Refreshing or closing the session may reset progress; export results before leaving. For multi-user persistence, add SQLite or PostgreSQL in a future phase.
