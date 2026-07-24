from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from typing import TypedDict, Optional
from dotenv import load_dotenv
import os

load_dotenv()

# ── LLM Setup ──
llm = ChatGroq(
    model="gemma2-9b-it",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.3
)

# ── State: what data flows through the agent ──
class ComplaintState(TypedDict):
    complaint_text  : str
    product_name    : str
    batch_number    : str
    customer_name   : str
    risk_level      : Optional[str]
    category        : Optional[str]
    ai_summary      : Optional[str]
    capa            : Optional[str]
    is_complete     : Optional[bool]
    missing_fields  : Optional[str]
    duplicate_flag  : Optional[bool]

# ──────────────────────────────────────────
# NODE 1 — Completeness Checker
# ──────────────────────────────────────────
def check_completeness(state: ComplaintState) -> ComplaintState:
    prompt = f"""
You are a pharmaceutical QMS expert.

Check if this complaint has all required information:
- Product name
- Batch number
- Customer name
- Clear description of the issue

Complaint Text: {state['complaint_text']}
Product Name: {state['product_name']}
Batch Number: {state['batch_number']}
Customer Name: {state['customer_name']}

Reply in this exact format:
COMPLETE: Yes or No
MISSING: list any missing fields or None
"""
    response = llm.invoke(prompt)
    text = response.content

    is_complete = "yes" in text.lower().split("complete:")[1].split("\n")[0].lower()
    missing = text.split("MISSING:")[1].strip() if "MISSING:" in text else "None"

    return {
        **state,
        "is_complete"   : is_complete,
        "missing_fields": missing
    }

# ──────────────────────────────────────────
# NODE 2 — Risk Classifier
# ──────────────────────────────────────────
def classify_risk(state: ComplaintState) -> ComplaintState:
    prompt = f"""
You are a pharmaceutical Quality Management expert.

Classify this customer complaint by risk level and category.

Complaint: {state['complaint_text']}
Product: {state['product_name']}
Batch: {state['batch_number']}

Risk Levels:
- Critical: Life threatening, serious injury, product recall needed
- Major: Significant quality issue, regulatory concern
- Minor: Small defect, cosmetic issue, packaging problem

Reply in this exact format:
RISK_LEVEL: Critical or Major or Minor
CATEGORY: (e.g. Product Quality, Packaging, Labeling, Contamination, Efficacy, Side Effect)
"""
    response = llm.invoke(prompt)
    text = response.content

    risk = "Unclassified"
    category = "General"

    if "RISK_LEVEL:" in text:
        risk = text.split("RISK_LEVEL:")[1].split("\n")[0].strip()
    if "CATEGORY:" in text:
        category = text.split("CATEGORY:")[1].split("\n")[0].strip()

    return {
        **state,
        "risk_level": risk,
        "category"  : category
    }

# ──────────────────────────────────────────
# NODE 3 — AI Summary Generator
# ──────────────────────────────────────────
def generate_summary(state: ComplaintState) -> ComplaintState:
    prompt = f"""
You are a pharmaceutical QMS documentation expert.

Write a professional 2-3 sentence summary of this complaint
suitable for a Quality Management System report.

Complaint: {state['complaint_text']}
Product: {state['product_name']}
Batch Number: {state['batch_number']}
Risk Level: {state['risk_level']}
Category: {state['category']}

Write only the summary. No extra text.
"""
    response = llm.invoke(prompt)
    return {
        **state,
        "ai_summary": response.content.strip()
    }

# ──────────────────────────────────────────
# NODE 4 — CAPA Recommender
# ──────────────────────────────────────────
def recommend_capa(state: ComplaintState) -> ComplaintState:
    prompt = f"""
You are a pharmaceutical CAPA (Corrective and Preventive Action) expert.

Based on this complaint, provide:
1. Root Cause Analysis (possible reasons)
2. Corrective Action (immediate fix)
3. Preventive Action (long term prevention)

Complaint: {state['complaint_text']}
Product: {state['product_name']}
Risk Level: {state['risk_level']}
Category: {state['category']}

Format your response clearly with these 3 sections.
"""
    response = llm.invoke(prompt)
    return {
        **state,
        "capa": response.content.strip()
    }

# ──────────────────────────────────────────
# NODE 5 — Duplicate Detector
# ──────────────────────────────────────────
def detect_duplicate(state: ComplaintState) -> ComplaintState:
    # Simple keyword-based check
    # In production you would compare with DB records
    keywords = ["duplicate", "same issue", "already reported", "reported before"]
    text_lower = state["complaint_text"].lower()
    is_duplicate = any(kw in text_lower for kw in keywords)

    return {
        **state,
        "duplicate_flag": is_duplicate
    }

# ──────────────────────────────────────────
# BUILD THE LANGGRAPH WORKFLOW
# ──────────────────────────────────────────
def build_agent():
    graph = StateGraph(ComplaintState)

    # Add all nodes
    graph.add_node("check_completeness", check_completeness)
    graph.add_node("classify_risk",      classify_risk)
    graph.add_node("generate_summary",   generate_summary)
    graph.add_node("recommend_capa",     recommend_capa)
    graph.add_node("detect_duplicate",   detect_duplicate)

    # Define the flow
    graph.set_entry_point("check_completeness")
    graph.add_edge("check_completeness", "detect_duplicate")
    graph.add_edge("detect_duplicate",   "classify_risk")
    graph.add_edge("classify_risk",      "generate_summary")
    graph.add_edge("generate_summary",   "recommend_capa")
    graph.add_edge("recommend_capa",     END)

    return graph.compile()

# Create the agent
complaint_agent = build_agent()

# ──────────────────────────────────────────
# FUNCTION TO RUN AGENT
# ──────────────────────────────────────────
def run_complaint_agent(
    complaint_text : str,
    product_name   : str = "",
    batch_number   : str = "",
    customer_name  : str = ""
) -> dict:

    initial_state = ComplaintState(
        complaint_text = complaint_text,
        product_name   = product_name,
        batch_number   = batch_number,
        customer_name  = customer_name,
        risk_level     = None,
        category       = None,
        ai_summary     = None,
        capa           = None,
        is_complete    = None,
        missing_fields = None,
        duplicate_flag = None,
    )

    result = complaint_agent.invoke(initial_state)
    return result