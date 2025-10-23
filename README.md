# 🧾 Tax Audit Copilot

### Intelligent Pre-Filing Assistant for Nonresidents and International Students

**Tax Audit Copilot** helps F-1 and J-1 visa holders quickly audit their U.S. tax filings before submission.  
By combining deterministic rule checks, document parsing, and agentic AI reasoning, the app flags potential errors in minutes — not days.

---

## 🚀 Features

- **Upload PDFs** — Sprintax or Glacier tax reports and W-2/1042-S forms  
- **Residency Classification** — Automatically checks visa and entry-year logic per IRS Pub 519  
- **FICA Refund Detection** — Flags withheld SS/Medicare taxes that may be refundable  
- **Treaty Lookup via RAG** — Retrieves relevant student treaty clauses from IRS Pub 901 using embeddings  
- **Explainable Output** — Generates JSON + readable summary with action-level flags  
- **Privacy First** — All data processed in memory, no storage or external logging  

---

## 🧠 Tech Stack

| Component | Description |
|------------|--------------|
| **Frontend** | Streamlit app for file uploads and inputs |
| **Backend** | FastAPI with Pydantic schemas |
| **Reasoning** | GPT-4o-mini / Claude Haiku for structured analysis |
| **Retrieval (RAG)** | ChromaDB or FAISS + `text-embedding-3-small` for treaty retrieval |
| **PDF Parsing** | `pdfplumber`, `pypdf`, and regex |
| **Evaluation** | Synthetic W-2 and Sprintax pairs with precision metrics |

---

## ⚙️ Installation

```bash
# 1. Clone the repository
git clone https://github.com/tzuri120-cloud/tax-audit-copilot.git
cd tax-audit-copilot

# 2. Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate   # on macOS/Linux
# .venv\Scripts\activate     # on Windows

# 3. Install dependencies
pip install -r requirements.txt
▶️ Running Locally
Start the backend (FastAPI):

bash
Copy code
uvicorn app.main:app --reload --port 8000
Start the frontend (Streamlit):

bash
Copy code
streamlit run web/app.py
Then open http://localhost:8501 in your browser.






⚖️ Disclaimer
This project is a research prototype and not a tax advisory service.
All checks are informational and should be reviewed by a qualified tax professional before filing.

