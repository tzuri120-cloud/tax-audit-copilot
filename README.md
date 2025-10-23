# Tax Audit Copilot (MVP)

Agentic reviewer for nonresident U.S. tax filings. **Not tax advice.**

## Quickstart
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
In another terminal:
```bash
streamlit run web/app.py
```
Set backend URL in the UI to `http://localhost:8000/analyze`.

### Eval
With backend running:
```bash
python eval/run_eval.py
```
