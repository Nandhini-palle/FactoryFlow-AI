# FactoryFlow AI — Manufacturing Intelligence & OpenAI RAG Prototype

## Features
- **Production KPI Dashboard:** Achievement %, production gap, defect rate %, downtime rate %.
- **Machine Screening:** Transparent rules-based risk scoring (M001–M006).
- **Material Variance:** Batch-level actual vs. expected consumption analysis.
- **Recovery Simulator:** Hypothetical unit recovery slider.
- **OpenAI RAG Assistant (Tasks A–H):** FAISS vector search + OpenAI API (`gpt-4o-mini` / `gpt-4o`, `text-embedding-3-small`) indexing all PDFs, Markdown docs, and CSVs in `docs/` and `data/`.
- **FastAPI OpenAPI Server (`api.py`):** REST endpoints (`/ask`, `/tasks`, `/rebuild-index`, `/health`) with interactive Swagger docs at `/docs`.

## Run Locally
1. Install Python 3.10+.
2. Open a terminal inside this project folder.
3. Create and activate a virtual environment:
   - **Windows PowerShell:**
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Configure your OpenAI API key:
   - Copy `.env.example` to `.env` and replace `sk-your-openai-api-key-here` with your real OpenAI API key (or enter it directly in the Streamlit sidebar).
6. Run the Streamlit app:
   ```bash
   streamlit run app.py
   ```
7. *(Optional)* Run the FastAPI (OpenAPI) server:
   ```bash
   uvicorn api:app --reload
   ```
   Then open `http://127.0.0.1:8000/docs` in your browser to test the `/ask` endpoint interactively.

## Sample Data & Disclaimer
All CSV files are illustrative case-study data, not live factory records. The machine score is a screening heuristic—not a failure probability or diagnosis. No autonomous machine control is implemented.
