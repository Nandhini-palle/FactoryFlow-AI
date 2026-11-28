import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

from rag_engine import TASK_QUESTIONS, ask_rag, get_vector_store

load_dotenv()

st.set_page_config(page_title="FactoryFlow AI", page_icon="🏭", layout="wide")
ROOT = Path(__file__).parent
DATA = ROOT / "data"

# Sidebar configuration (Ollama by default, OpenAI optional)
with st.sidebar:
    st.header("⚙️ RAG Provider Settings")
    provider = st.radio("API Provider", ["Ollama (Local & Free)", "OpenAI API"], index=0)

    if provider == "Ollama (Local & Free)":
        base_url = st.text_input("Base URL", value="http://localhost:11434/v1")
        api_key_input = "ollama"
        model_choice = st.text_input("Chat Model", value="llama3.2")
        embed_model = st.text_input("Embedding Model", value="nomic-embed-text")
    else:
        base_url = "https://api.openai.com/v1"
        api_key_input = st.text_input(
            "OpenAI API Key",
            value=os.getenv("OPENAI_API_KEY", ""),
            type="password",
        )
        model_choice = st.selectbox("Chat Model", ["gpt-4o-mini", "gpt-4o"], index=0)
        embed_model = "text-embedding-3-small"

    top_k = st.slider("Retrieved Chunks (k)", min_value=3, max_value=10, value=6)

    if st.button("🔄 Rebuild RAG Vector Index"):
        try:
            with st.spinner("Indexing docs/ PDFs, Markdown, and data/ CSVs..."):
                get_vector_store(
                    api_key=api_key_input,
                    base_url=base_url,
                    embed_model=embed_model,
                    force_rebuild=True,
                )
            st.success("Vector index rebuilt successfully!")
        except Exception as e:
            st.error(f"Index rebuild failed: {e}")

st.title("🏭 FactoryFlow AI")
st.caption("Manufacturing Intelligence, Risk Screening, Production Recovery & RAG Assistant")

prod = pd.read_csv(DATA / "production.csv")
machines = pd.read_csv(DATA / "machine.csv")
materials = pd.read_csv(DATA / "material.csv")

prod["Achievement_%"] = 100 * prod.Actual_Units / prod.Target_Units
prod["Defect_Rate_%"] = 100 * prod.Defects / prod.Actual_Units
prod["Downtime_Rate_%"] = 100 * prod.Downtime_Hours / prod.Scheduled_Hours
machines["Priority_Score"] = (
    (machines.Temperature_C >= 90) * 25
    + (machines.Temperature_C >= 80) * 15
    + (machines.Vibration_mm_s >= 6) * 25
    + (machines.Vibration_mm_s >= 4.5) * 15
    + (machines.Downtime_Hours >= 2.5) * 25
    + (machines.Downtime_Hours >= 1.5) * 15
    + (machines.Defects >= 25) * 25
    + (machines.Defects >= 15) * 15
)
machines["Risk_Level"] = machines.Priority_Score.apply(
    lambda s: "Critical" if s >= 75 else "High" if s >= 50 else "Moderate" if s >= 25 else "Low"
)
materials["Variance_kg"] = materials.Actual_kg - materials.Expected_kg
materials["Variance_%"] = 100 * materials.Variance_kg / materials.Expected_kg

tabs = st.tabs(
    [
        "Production",
        "Machine Screening",
        "Material",
        "Recovery Simulator",
        "🤖 RAG Assistant (Tasks A–H)",
        "Method & Limitations",
    ]
)

with tabs[0]:
    a, b, c = st.columns(3)
    a.metric("Overall production achievement", f"{100 * prod.Actual_Units.sum() / prod.Target_Units.sum():.1f}%")
    b.metric("Production gap", f"{(prod.Target_Units - prod.Actual_Units).sum():,} units")
    c.metric("Weighted defect rate", f"{100 * prod.Defects.sum() / prod.Actual_Units.sum():.2f}%")
    st.dataframe(prod, use_container_width=True)
    st.plotly_chart(px.bar(prod, x="Line", y="Achievement_%", title="Production achievement by line"), use_container_width=True)
    st.plotly_chart(px.bar(prod, x="Line", y="Defect_Rate_%", title="Defect rate by line"), use_container_width=True)
    st.info("Line 2 is the first investigation candidate based on the largest production gap and defect rate. This is not proof of root cause.")

with tabs[1]:
    st.dataframe(machines.sort_values("Priority_Score", ascending=False), use_container_width=True)
    st.plotly_chart(px.bar(machines, x="Machine_ID", y="Priority_Score", color="Risk_Level", title="Illustrative machine screening score"), use_container_width=True)
    st.warning("Rules-based screening score only; not a calibrated failure probability. Confirm with maintenance/engineering.")

with tabs[2]:
    st.metric("Total material variance", f"{materials.Variance_kg.sum():,.0f} kg")
    st.dataframe(materials, use_container_width=True)
    st.plotly_chart(px.bar(materials, x="Batch_ID", y="Variance_kg", title="Actual minus expected material"), use_container_width=True)
    st.caption("Variance is not automatically waste or causal evidence; validate measurement and process context.")

with tabs[3]:
    line = st.selectbox("Select production line", prod.Line)
    row = prod[prod.Line == line].iloc[0]
    target = int(row.Target_Units)
    baseline = int(row.Actual_Units)
    extra = st.slider("Hypothetical recovered units", 0, target - baseline, min(50, target - baseline))
    new = baseline + extra
    st.metric("Scenario achievement", f"{100 * new / target:.1f}%", delta=f"+{extra} units")
    st.write("Scenario is hypothetical and does not predict guaranteed recovery.")

with tabs[4]:
    st.subheader("🤖 Case Study RAG Assistant (Task A – Task H)")
    st.write(
        "1. Select a **Task (A–H)** below.\n"
        "2. Select an **internal question** from that task (or choose *All Questions* / *Custom Question*)."
    )

    col1, col2 = st.columns(2)
    with col1:
        selected_task = st.selectbox("Step 1: Select Task", list(TASK_QUESTIONS.keys()))
    with col2:
        sub_questions = TASK_QUESTIONS[selected_task]
        selected_sub_q = st.selectbox("Step 2: Select Internal Question", list(sub_questions.keys()))

    default_prompt = sub_questions[selected_sub_q]
    user_question = st.text_area("Question to Ask RAG (editable):", value=default_prompt, height=110)

    if st.button("Ask RAG Assistant", type="primary"):
        if not user_question.strip():
            st.warning("Please enter a question.")
        elif provider == "OpenAI API" and not api_key_input.strip():
            st.error("Please enter your OpenAI API key in the sidebar.")
        else:
            try:
                with st.spinner(f"Retrieving project context and generating answer via {model_choice}..."):
                    result = ask_rag(
                        question=user_question.strip(),
                        api_key=api_key_input.strip(),
                        base_url=base_url.strip(),
                        model_name=model_choice.strip(),
                        embed_model=embed_model.strip(),
                        k=top_k,
                    )
                st.markdown("### Answer")
                st.markdown(result["answer"])
                st.caption(f"**Sources retrieved:** {', '.join(result['sources'])}")

                with st.expander("View Retrieved Context Chunks"):
                    for i, item in enumerate(result["snippets"], start=1):
                        st.markdown(f"**Chunk {i} — `{item['source']}`**")
                        st.text(item["content"])
            except Exception as e:
                st.error(f"Error querying RAG assistant: {e}")

with tabs[5]:
    st.markdown(
        """
**Purpose:** Prioritize human investigation using transparent, simple rules and document-grounded RAG assistance.

**Current prototype:** CSV-based KPI calculations, illustrative threshold rules, and a RAG assistant over project documentation.

**Not included:** live PLC/MES connection, trained predictive maintenance model, computer vision, autonomous control, verified root-cause analysis.

**Safeguards:** engineering validation, data-quality checks, human approval, audit trail, access control, and staged pilot before operational deployment.
"""
    )