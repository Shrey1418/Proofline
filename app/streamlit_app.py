import html
import os

import requests
import streamlit as st

from filings_rag.components.generator import ask, resources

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
CSS = """
.stApp {background: var(--bg);}
.block-container {padding-top: 1.2rem; max-width: 980px;}
#MainMenu, footer, header {visibility: hidden;}
.brand {font-size: 1.9rem; font-weight: 800; color: var(--text);}
.brand span {color: var(--accent);}
.tagline {color: var(--muted);}
.q {font-weight: 700; color: var(--text); margin-bottom: 6px; font-size: 0.95rem;}
.q span {display: inline-block; width: 22px; height: 22px; line-height: 22px; text-align: center;
  border-radius: 50%; background: var(--accent); color: var(--on-accent); font-size: 0.78rem;
  margin-right: 8px;}
.card {background: var(--card); border: 1px solid var(--border); border-radius: 16px;
  padding: 16px 18px; color: var(--soft); line-height: 1.6; margin: 8px 0;}
.big {font-size: 2.2rem; font-weight: 800; color: var(--accent);}
.badge {display: inline-block; font-size: 0.74rem; padding: 3px 9px; border-radius: 99px;
  margin-bottom: 8px; font-weight: 600;}
.badge.good {background: var(--good-bg); color: var(--good);}
.badge.warn {background: var(--warn-bg); color: var(--warn);}
.stats {display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px;}
.stat {background: var(--card); border: 1px solid var(--border); border-radius: 14px;
  padding: 14px 18px;}
.stat small {color: var(--muted); text-transform: uppercase;}
.stat b {display: block; font-size: 1.5rem; color: var(--text);}
table.t {width: 100%; border-collapse: collapse; color: var(--text); font-size: 0.9rem;}
table.t th, table.t td {text-align: left; padding: 8px 12px; border-bottom: 1px solid var(--border);}
.foot {color: var(--muted); font-size: 0.82rem; margin-top: 24px; padding-top: 12px;
  border-top: 1px solid var(--border);}
.foot a {color: var(--accent);}
.stButton > button {border-radius: 999px; border: 1px solid var(--accent);
  background: transparent; color: var(--accent); font-weight: 600;}
.stButton > button:hover {background: var(--accent); color: var(--on-accent);}
.stButton > button p {color: inherit !important;}
[data-testid="stDialog"] > div {background: var(--card) !important;}
[data-testid="stDialog"] [role="dialog"] * {color: var(--text) !important;}
"""
LIGHT_FIXES = """
[data-testid="stAppViewContainer"] {background: var(--bg) !important; color: var(--text);}
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li,
[data-testid="stWidgetLabel"] p {color: var(--text);}
[data-testid="stCaptionContainer"] * {color: var(--muted) !important;}
[data-baseweb="select"] > div, [data-baseweb="input"], [data-baseweb="base-input"], input {
  background: var(--card) !important; color: var(--text) !important;}
[data-baseweb="select"] * {color: var(--text) !important;}
[data-testid="stSelectbox"] button, [data-testid="stSelectbox"] button * {
  background: var(--card) !important; color: var(--text) !important;}
ul[role="listbox"], [data-baseweb="popover"] {background: var(--card) !important;}
ul[role="listbox"] li {color: var(--text) !important;}
[data-testid="stExpander"] details {background: var(--card) !important;}
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * {
  color: var(--text) !important;}
[data-testid="stText"] {color: var(--text) !important;}
button[data-baseweb="tab"] p {color: var(--muted) !important;}
button[data-baseweb="tab"][aria-selected="true"] p {color: var(--accent) !important;}
"""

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