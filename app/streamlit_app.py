import os

import requests
import streamlit as st

from filings_rag.components.generator import ask, resources

COMPANIES = {
    "Tesla": "TSLA",
    "Ford": "F",
    "GM": "GM",
    "Rivian": "RIVN",
    "Aptiv": "APTV",
    "BorgWarner": "BWA",
}

st.set_page_config(page_title="Proofline", page_icon="🔎")

try:
    if "GEMINI_API_KEY" in st.secrets:
        os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]
except FileNotFoundError:
    pass  # no secrets file locally; .env is used instead

st.title("Proofline")
st.caption("Questions about automotive 10-K filings, answered with citations.")

with st.form("question"):
    company = st.selectbox("Company", list(COMPANIES))
    year = st.selectbox("Fiscal year", [2025, 2024, 2023])
    question = st.text_input("Question", placeholder="What was Ford's total revenue?")
    submitted = st.form_submit_button("Ask")

st.caption("For a number such as revenue, include the company name in the question.")

if submitted and question.strip():
    try:
        with st.spinner("Searching the filing..."):
            reply = ask(question.strip(), COMPANIES[company], year)
    except requests.RequestException:
        st.error("The language model is busy or over its free limit. Try again in a minute.")
        st.stop()

    if reply["answer"] == "not found":
        st.warning("Not found in this filing.")
    else:
        st.markdown(reply["answer"].replace("$", "\\$"))
        st.subheader("Sources")
        texts = {chunk["id"]: chunk["text"] for chunk in resources()[0]}
        for citation in reply["citations"]:
            if citation in texts:
                with st.expander(citation):
                    st.text(texts[citation])
            else:
                st.write(citation)

with st.expander("Accuracy and limits"):
    st.markdown(
        "- Dev set: 14 of 17 text answers complete, 15 of 15 numbers correct.\n"
        "- Small test sample; answers can leave out facts.\n"
        "- Covers six companies, fiscal years 2023 to 2025. Not investment advice."
    )