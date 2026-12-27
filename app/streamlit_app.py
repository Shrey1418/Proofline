import html
import os
from pathlib import Path

import requests
import streamlit as st

from filings_rag.components.generator import ask, resources

ASSETS = Path(__file__).parent / "assets"
REPO_URL = "https://github.com/Shrey1418/Proofline"
YEARS = [2025, 2024, 2023]
COMPANIES = {
    "TSLA": "Tesla",
    "F": "Ford",
    "GM": "GM",
    "RIVN": "Rivian",
    "APTV": "Aptiv",
    "BWA": "BorgWarner",
}
EXAMPLES = {
    "A number": ("F", 2025, "What was Ford's total revenue?"),
    "A risk": ("APTV", 2025, "What risks does Aptiv describe on semiconductor supply?"),
    "Should refuse": ("TSLA", 2025, "What was BMW's total revenue?"),
}
THEMES = {
    "dark": {
        "bg": "#0F1419", "card": "#171E26", "text": "#E8EDF2", "soft": "#CBD5E1",
        "muted": "#94A3B8", "border": "#243140", "accent": "#38BDF8", "on-accent": "#0F1419",
        "good": "#34D399", "good-bg": "rgba(52,211,153,0.15)",
        "warn": "#FBBF24", "warn-bg": "rgba(251,191,36,0.15)",
    },
    "light": {
        "bg": "#F4F7FB", "card": "#FFFFFF", "text": "#0F172A", "soft": "#334155",
        "muted": "#64748B", "border": "#E2E8F0", "accent": "#0284C7", "on-accent": "#FFFFFF",
        "good": "#047857", "good-bg": "rgba(5,150,105,0.12)",
        "warn": "#B45309", "warn-bg": "rgba(217,119,6,0.14)",
    },
}
CSS = (ASSETS / "style.css").read_text(encoding="utf-8")
LIGHT_FIXES = (ASSETS / "light.css").read_text(encoding="utf-8")

st.set_page_config(page_title="Proofline", page_icon="\U0001F50E")

try:
    if "GEMINI_API_KEY" in st.secrets:
        os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]
except FileNotFoundError:
    pass  # no secrets file locally; .env is used instead

light = st.session_state.get("light_mode", False)
colors = THEMES["light" if light else "dark"]
root = ":root {" + "".join(f"--{k}: {v};" for k, v in colors.items()) + "}"
st.markdown(f"<style>{root}{CSS}{LIGHT_FIXES if light else ''}</style>", unsafe_allow_html=True)


@st.dialog("About Proofline")
def about_dialog():
    st.markdown(
        "Proofline answers questions about the annual reports (10-K) of six automotive "
        "companies.\n\n"
        "- **Numbers** come straight from SEC XBRL data, not from a language model.\n"
        "- **Text answers** are written from filing passages, which you can open and check.\n"
        "- **Unsupported questions** should get 'not found'."
    )


def q_label(number, text):
    st.markdown(f'<div class="q"><span>{number}</span>{text}</div>', unsafe_allow_html=True)


def table(header, rows):
    head = "".join(f"<th>{cell}</th>" for cell in header)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
    return f'<table class="t"><tr>{head}</tr>{body}</table>'


def money(value):
    for size, unit in ((1e9, "billion"), (1e6, "million")):
        if abs(value) >= size:
            return f"&#36;{value / size:,.2f} {unit}"
    return f"&#36;{value:,.0f}"


def use_example(ticker, year, question):
    st.session_state.update(company=ticker, year=year, question=question, result=None)


def show_answer(reply):
    if reply["answer"] == "not found":
        st.markdown(
            '<div class="card"><span class="badge warn">Not found</span><br>'
            "This filing does not support an answer. For numbers, name the company "
            "in the question.</div>",
            unsafe_allow_html=True,
        )
        return
    numeric = reply["citations"][0].startswith("XBRL")
    if numeric:
        exact = reply["answer"].removesuffix(" USD")
        body = (
            f'<div class="big">{money(float(exact.replace(",", "")))}</div>'
            f"<div>Exact: {html.escape(exact)} USD</div>"
        )
        label = "From SEC XBRL data"
    else:
        body = html.escape(reply["answer"]).replace("$", "&#36;").replace("\n", "<br>")
        label = "Written from filing text"
    st.markdown(
        f'<div class="card"><span class="badge good">{label}</span><br>{body}</div>',
        unsafe_allow_html=True,
    )
    st.markdown("**Sources**")
    if numeric:
        for citation in reply["citations"]:
            st.caption(citation)
        return
    texts = {chunk["id"]: chunk["text"] for chunk in resources()[0]}
    for citation in reply["citations"]:
        ticker, year, item, _ = citation.split("-")
        with st.expander(f"{COMPANIES[ticker]} {year}, Item {item}"):
            st.text(texts[citation])


brand, toggle, about = st.columns([6, 2, 1.3], vertical_alignment="center")
brand.markdown(
    '<div class="brand">Proof<span>line</span></div>'
    '<div class="tagline">Answers from automotive 10-K filings, with proof.</div>',
    unsafe_allow_html=True,
)
toggle.toggle("Light mode", key="light_mode")
if about.button("About", width="stretch"):
    about_dialog()

ask_tab, score_tab, limits_tab = st.tabs(["Ask", "How good is it?", "How it works and limits"])

with ask_tab:
    st.caption("Try an example:")
    for column, (label, example) in zip(st.columns(3), EXAMPLES.items()):
        column.button(label, on_click=use_example, args=example, width="stretch")

    with st.container(border=True):
        left, right = st.columns([2, 1])
        with left:
            q_label(1, "Which company?")
            ticker = st.selectbox(
                "Company", list(COMPANIES), format_func=COMPANIES.get, key="company",
                label_visibility="collapsed",
            )
        with right:
            q_label(2, "Fiscal year?")
            year = st.selectbox("Year", YEARS, key="year", label_visibility="collapsed")
        q_label(3, "Your question")
        question = st.text_input(
            "Question", key="question", label_visibility="collapsed",
            placeholder="What was Ford's total revenue?",
        ).strip()
        clicked = st.button("Get answer")

    asked = (ticker, year, question)
    if clicked and not question:
        st.info("Type a question first.")
    elif clicked:
        try:
            with st.spinner("Searching the filing..."):
                st.session_state["result"] = (asked, ask(question, ticker, year))
        except requests.RequestException:
            st.session_state["result"] = None
            st.error("The language model is busy or over its free limit. Try again in a minute.")

    result = st.session_state.get("result")
    if result and result[0] == asked:
        show_answer(result[1])

with score_tab:
    stats = [
        ("Text answers complete", "14 of 17"),
        ("Numbers correct", "15 of 15"),
        ("Unsupported refused", "8 of 8"),
    ]
    cards = "".join(f'<div class="stat"><small>{k}</small><b>{v}</b></div>' for k, v in stats)
    st.markdown(f'<div class="stats">{cards}</div>', unsafe_allow_html=True)
    st.caption("Dev set, used to make choices. Test set, run once: 9 of 9 text, "
        "7 of 7 numbers, 4 of 4 refused.")
    st.markdown("**Which search method finds the right passage?** (17 text questions)")
    st.markdown(
        table(
            ["Method", "In top 5", "In top 10"],
            [
                ["Hybrid, 1200 characters (used)", "0.82", "1.00"],
                ["Vector only", "0.76", "0.94"],
                ["Keyword only (BM25)", "0.76", "0.88"],
                ["Hybrid + reranker", "0.71", "0.94"],
                ["Hybrid, 600 characters", "0.59", "0.82"],
                ["Hybrid, 1800 characters", "0.88", "1.00"],
            ],
        ),
        unsafe_allow_html=True,
    )

with limits_tab:
    st.markdown(
        '<div class="card"><b>How it works</b><br>A rule router sends number questions to SEC '
        "XBRL data. Other questions search one filing by meaning and by keywords, and the best "
        "10 passages go to the model, which must cite them.</div>"
        '<div class="card"><b>Be careful with</b><ul>'
        "<li>Answers can leave out facts, especially facts spread across a filing.</li>"
        "<li>The test set is small: one question is about 6 points.</li>"
        "<li>Six companies, fiscal years 2023 to 2025 only.</li>"
        "<li>This is not investment advice.</li></ul></div>",
        unsafe_allow_html=True,
    )

st.markdown(
    f'<div class="foot">Built by Shrey from SEC 10-K filings. '
    f'<a href="{REPO_URL}">Code and evaluation on GitHub</a>.</div>',
    unsafe_allow_html=True,
)