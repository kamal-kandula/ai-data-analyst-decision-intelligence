"""Streamlit interface for the FastAPI analytics service."""
import json
import os
import requests
import streamlit as st

st.set_page_config(page_title="AI Data Analyst", layout="wide")
st.title("AI Data Analyst & Decision Intelligence")
st.caption("Natural-language questions mapped to an approved metric and dimension catalog.")

api_url = os.environ.get("ANALYTICS_API_URL", "http://127.0.0.1:8000")
sample = [
    {"order_id":"o-1001","revenue":120.0,"region":"west","channel":"web","product_category":"electronics","order_month":"2026-11"},
    {"order_id":"o-1002","revenue":85.0,"region":"east","channel":"store","product_category":"home","order_month":"2026-11"},
    {"order_id":"o-1003","revenue":210.0,"region":"west","channel":"web","product_category":"electronics","order_month":"2026-12"},
]
records_text = st.text_area("Order records (JSON array)", value=json.dumps(sample, indent=2), height=260)
question = st.text_input("Ask a business question", "Show revenue by region")
if st.button("Analyze", type="primary"):
    try:
        records = json.loads(records_text)
        response = requests.post(f"{api_url}/ask", json={"records": records, "question": question}, timeout=90)
        response.raise_for_status()
        payload = response.json()
        st.subheader("Approved query plan")
        st.json(payload["plan"])
        st.subheader("Results")
        st.dataframe(payload["result"], use_container_width=True)
        st.caption(f"Processed {payload['rows_loaded']} rows using the governed semantic layer.")
    except Exception as exc:
        st.error(f"Could not complete the analysis: {exc}")
