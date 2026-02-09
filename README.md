# GPT_DB

GPT_DB is a simple Python Streamlit app that lets you:

1. Configure OpenAI (ChatGPT) connection settings.
2. Configure Databricks SQL API connection settings.
3. Enter a natural-language prompt.
4. Generate SQL with ChatGPT (`gpt-5.2` by default).
5. Execute the generated SQL in Databricks and view results.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Then open the URL shown by Streamlit (usually `http://localhost:8501`).

## Notes

- Settings can be saved to `.gpt_db_config.json` from the app.
- API keys and tokens are sensitive; avoid committing config files with real credentials.
- The OpenAI model is configurable in the UI. Default is set to `gpt-5.2` to match your requirement.
