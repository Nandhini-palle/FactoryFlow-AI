import csv
import json
import math
import os
import urllib.error
import urllib.request
from pathlib import Path

from dotenv import load_dotenv
from pypdf import PdfReader

load_dotenv()

ROOT = Path(__file__).parent
DOCS_DIR = ROOT / "docs"
DATA_DIR = ROOT / "data"
INDEX_PATH = ROOT / "rag_index.json"

# Nested dictionary: Task -> Individual Internal Questions (Challenge B: Smart Manufacturing)
TASK_QUESTIONS = {
    "Task A: Understand the Problem": {
        "All Task A Questions": (
            "Answer all of Task A for Precision Works Industries: (1) What are the three most important operational issues? "
            "(2) Which production line should be investigated first? (3) What additional data is needed? "
            "(4) What assumptions are required to calculate manufacturing performance?"
        ),
        "A1. Three most important operational issues": (
            "For Task A1: What are the three most important operational issues facing Precision Works Industries?"
        ),
        "A2. Which production line to investigate first": (
            "For Task A2: Which production line should be investigated first and why?"
        ),
        "A3. Additional data needed": (
            "For Task A3: What additional data would you need before building a full AI solution?"
        ),
        "A4. Assumptions required for performance calculation": (
            "For Task A4: What assumptions are required to calculate manufacturing performance?"
        ),
    },
    "Task B: Analyze the Data": {
        "All Task B Questions": (
            "Answer all of Task B with exact numbers and reasoning: (1) Production achievement % per line, "
            "(2) Defect rate per line, (3) Downtime % per line, (4) Material variance per batch, "
            "(5) Which machines deserve further investigation, and (6) Which operational problem appears most significant."
        ),
        "B1. Production achievement % for each line": (
            "For Task B1: Calculate and explain the production achievement percentage for Line 1, Line 2, and Line 3."
        ),
        "B2. Defect rate for each line": (
            "For Task B2: Calculate and explain the defect rate for each production line and the overall weighted defect rate."
        ),
        "B3. Downtime percentage for each line": (
            "For Task B3: Calculate and explain the downtime percentage for each line assuming 16 scheduled hours per day."
        ),
        "B4. Material variance for each batch": (
            "For Task B4: Calculate and explain the material variance (actual vs. expected kg) for batches B001, B002, B003, and B004."
        ),
        "B5. Which machines deserve further investigation": (
            "For Task B5: Based on temperature, vibration, downtime, and defects, which machines (M001–M006) deserve further investigation and why?"
        ),
        "B6. Most significant operational problem": (
            "For Task B6: Which operational problem appears most significant? Explain the calculations and reasoning."
        ),
    },
    "Task C: Design the AI Solution": {
        "All Task C Questions": (
            "Answer all of Task C: Explain how the Manufacturing Intelligence System covers predictive maintenance, "
            "quality anomaly detection, production efficiency, material consumption intelligence, root cause analysis, "
            "and management recommendations, and where deterministic rules, statistical analysis, ML, CV, GenAI, and Agentic AI are used."
        ),
        "C1. Core system capabilities (6 areas)": (
            "For Task C1: How does FactoryFlow AI address predictive maintenance, quality anomaly detection, "
            "production efficiency monitoring, material consumption intelligence, root cause analysis, and management recommendations?"
        ),
        "C2. Technology selection (Rules, Analytics, ML, CV, GenAI, Agentic AI)": (
            "For Task C2: Where should deterministic rules, statistical analysis, Machine Learning, Computer Vision, "
            "Generative AI, and Agentic AI be used in FactoryFlow AI, and why?"
        ),
    },
    "Task D: Predictive Maintenance Approach": {
        "All Task D Questions": (
            "Answer all of Task D: Explain the predictive maintenance approach covering (1) input variables, "
            "(2) data collection frequency, (3) anomaly detection, (4) failure prediction, (5) alert prioritization, "
            "(6) maintenance recommendations, (7) engineer feedback, and (8) preventing false positives."
        ),
        "D1. Input variables & data collection frequency": (
            "For Task D1 & D2: What input variables and data collection frequency should be used for predictive maintenance?"
        ),
        "D2. Anomaly detection & failure prediction": (
            "For Task D3 & D4: How should anomaly detection and failure prediction work for the factory machines?"
        ),
        "D3. Alert prioritization & maintenance recommendations": (
            "For Task D5 & D6: How should alerts be prioritized and what actionable maintenance recommendations should be generated?"
        ),
        "D4. Feedback from maintenance engineers": (
            "For Task D7: How is feedback from maintenance engineers captured and used to improve the system?"
        ),
        "D5. Preventing unnecessary alerts and false positives": (
            "For Task D8: How would you prevent unnecessary alerts, alert fatigue, and false positives?"
        ),
    },
    "Task E: Quality Intelligence Approach": {
        "All Task E Questions": (
            "Answer all of Task E: Explain how AI identifies potential quality issues across machine operating conditions, "
            "material batches, production parameters, defect history, visual inspection, and operator observations, "
            "and how it identifies the relationship between machine conditions and product defects."
        ),
        "E1. Identifying quality issues across all 6 data dimensions": (
            "For Task E1: How can AI identify potential quality issues using machine operating conditions, material batches, "
            "production parameters, defect history, visual inspection, and operator observations?"
        ),
        "E2. Linking machine conditions to product defects": (
            "For Task E2: How would you identify the relationship between machine operating conditions and product defects?"
        ),
    },
    "Task F: Design the Architecture": {
        "All Task F Questions": (
            "Answer all of Task F: Provide the high-level technical architecture covering machine/IoT data acquisition, "
            "edge processing, data storage, ERP/MES integration, analytics and ML, AI recommendations, dashboards/alerts, "
            "and security/access controls alongside existing manufacturing systems."
        ),
        "F1. Data acquisition, edge processing & storage": (
            "For Task F1: How do machine/IoT data acquisition, edge processing, and data storage work in the architecture?"
        ),
        "F2. ERP/MES integration without replacing existing systems": (
            "For Task F2: How does the solution integrate with and work alongside existing ERP and MES systems?"
        ),
        "F3. Analytics, ML, AI recommendations & dashboards": (
            "For Task F3: Describe the analytics/ML, AI recommendations, and dashboard/alerting layers."
        ),
        "F4. Security, access controls & safeguards": (
            "For Task F4: What security, access control, and human-in-the-loop safeguards are included in the architecture?"
        ),
    },
    "Task G: Measure Business Impact": {
        "All Task G Questions": (
            "Answer all of Task G: Define at least five measurable KPIs (OEE, unplanned downtime, defect rate, "
            "scrap/material wastage, maintenance cost, production achievement) and explain how to measure impact over 90 days."
        ),
        "G1. Five or more measurable KPIs": (
            "For Task G1: What are the key measurable business KPIs defined for FactoryFlow AI?"
        ),
        "G2. 90-day impact measurement plan": (
            "For Task G2: How would you measure the business impact of FactoryFlow AI over 90 days (Days 1–30, 31–60, 61–90)?"
        ),
    },
    "Task H: Build Something (Prototype)": {
        "All Task H Questions": (
            "Answer all of Task H: Describe the FactoryFlow AI prototype artifact, its features, how it demonstrates "
            "value for Precision Works Industries, and its current limitations and safeguards."
        ),
        "H1. Practical artifact & features built": (
            "For Task H1: What practical prototype artifact was built and what features does it include?"
        ),
        "H2. Value demonstration, limitations & safeguards": (
            "For Task H2: How does the prototype demonstrate value for Precision Works Industries, and what are its limitations and safeguards?"
        ),
    },
    "Custom Question": {
        "Write your own question": "",
    },
}


def _openai_post(endpoint: str, payload: dict, api_key: str, base_url: str) -> dict:
    url = f"{base_url.rstrip('/')}/{endpoint.lstrip('/')}"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"API error {e.code} ({url}): {err_body}") from e
    except urllib.error.URLError as e:
        raise RuntimeError(
            f"Could not connect to {url}. If using Ollama, make sure Ollama is running (`ollama serve`). Details: {e}"
        ) from e


def _embed_texts(texts: list[str], api_key: str, base_url: str, embed_model: str) -> list[list[float]]:
    embeddings = []
    batch_size = 32
    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        res = _openai_post("embeddings", {"model": embed_model, "input": batch}, api_key, base_url)
        embeddings.extend([item["embedding"] for item in res["data"]])
    return embeddings


def _chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> list[str]:
    text = text.strip()
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        if end >= len(text):
            break
        start = end - overlap
    return chunks


def load_project_documents() -> list[dict]:
    """Loads PDFs, Markdown files, and CSVs from docs/ and data/."""
    chunks = []

    if DOCS_DIR.exists():
        for path in sorted(DOCS_DIR.iterdir()):
            if path.suffix.lower() == ".pdf":
                reader = PdfReader(str(path))
                for idx, page in enumerate(reader.pages):
                    text = page.extract_text() or ""
                    for part in _chunk_text(text):
                        chunks.append({"source": f"docs/{path.name} (p. {idx + 1})", "content": part})
            elif path.suffix.lower() in {".md", ".txt"}:
                text = path.read_text(encoding="utf-8", errors="ignore")
                for part in _chunk_text(text):
                    chunks.append({"source": f"docs/{path.name}", "content": part})

    if DATA_DIR.exists():
        for path in sorted(DATA_DIR.iterdir()):
            if path.suffix.lower() == ".csv":
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    rows = list(csv.DictReader(f))
                text = "\n".join([", ".join(f"{k}: {v}" for k, v in r.items()) for r in rows])
                for part in _chunk_text(text):
                    chunks.append({"source": f"data/{path.name}", "content": part})

    return chunks


def get_vector_store(
    api_key: str = "ollama",
    base_url: str = "http://localhost:11434/v1",
    embed_model: str = "nomic-embed-text",
    force_rebuild: bool = False,
) -> list[dict]:
    """Loads or builds the local JSON vector index."""
    if not force_rebuild and INDEX_PATH.exists():
        return json.loads(INDEX_PATH.read_text(encoding="utf-8"))

    chunks = load_project_documents()
    if not chunks:
        raise FileNotFoundError("No documents found in docs/ or data/ to index.")

    vectors = _embed_texts([c["content"] for c in chunks], api_key, base_url, embed_model)
    index_data = [
        {"source": c["source"], "content": c["content"], "embedding": vec}
        for c, vec in zip(chunks, vectors)
    ]
    INDEX_PATH.write_text(json.dumps(index_data), encoding="utf-8")
    return index_data


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0


def ask_rag(
    question: str,
    api_key: str = "ollama",
    base_url: str = "http://localhost:11434/v1",
    model_name: str = "llama3.2",
    embed_model: str = "nomic-embed-text",
    k: int = 6,
) -> dict:
    """Answers a Task A-H or custom question using cosine-similarity RAG + Ollama/OpenAI API."""
    index_data = get_vector_store(api_key=api_key, base_url=base_url, embed_model=embed_model)
    q_vec = _embed_texts([question], api_key, base_url, embed_model)[0]

    scored = sorted(
        index_data,
        key=lambda item: _cosine_similarity(q_vec, item["embedding"]),
        reverse=True,
    )[:k]

    sources = []
    context_blocks = []
    snippets = []
    for item in scored:
        src = item["source"]
        if src not in sources:
            sources.append(src)
        context_blocks.append(f"\n{item['content']}")
        snippets.append({"source": src, "content": item["content"]})

    context_text = "\n\n---\n\n".join(context_blocks)

    system_msg = (
        "You are the FactoryFlow AI Case Study Assistant for Precision Works Industries "
        "(Challenge B: Smart Manufacturing). Answer the user's question about Tasks A through H "
        "strictly grounded in the retrieved project documents and CSV data. Include exact figures, "
        "percentages, machine IDs, batch IDs, and architecture details. Clearly distinguish between "
        "implemented prototype features and proposed production capabilities. If a detail is missing "
        "from the context, state that clearly."
    )

    res = _openai_post(
        "chat/completions",
        {
            "model": model_name,
            "temperature": 0.2,
            "messages": [
                {"role": "system", "content": system_msg},
                {"role": "user", "content": f"Retrieved Context:\n{context_text}\n\nQuestion:\n{question}"},
            ],
        },
        api_key,
        base_url,
    )
    answer = res["choices"][0]["message"]["content"]

    return {
        "question": question,
        "answer": answer,
        "sources": sources,
        "snippets": snippets,
    }