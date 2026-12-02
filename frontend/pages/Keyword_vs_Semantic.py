import html
import re
import requests
import streamlit as st

API = "http://127.0.0.1:8000"
LIMIT = 6

st.set_page_config(page_title="Keyword vs Semantic", page_icon="⚖️", layout="wide")

st.markdown(
    """
<style>
#MainMenu, footer, header {visibility: hidden;}
.block-container {max-width: 1150px; padding-top: 2.5rem;}
.title {font-size: 2.4rem; font-weight: 800; line-height: 1.2;}
.subtitle {opacity: 0.7; margin: 4px 0 22px 0; font-size: 1.05rem;}
div[data-testid="stTextInput"] input {font-size: 1.1rem; padding: 14px 16px;}
.meta {display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin: 18px 0 6px 0;}
.tag {padding: 3px 12px; border-radius: 999px; border: 1px solid rgba(128,128,128,0.35); font-size: 0.82rem; opacity: 0.85;}
.colhead {display: flex; align-items: center; gap: 10px; font-size: 1.25rem; font-weight: 700; margin-top: 18px;}
.dot {width: 12px; height: 12px; border-radius: 50%; display: inline-block;}
.dot.kw {background: #F59E0B;}
.dot.sem {background: #6366F1;}
.colsub {opacity: 0.65; font-size: 0.88rem; margin: 4px 0 2px 0;}
.count {font-weight: 600; margin: 8px 0 12px 0;}
.stack {display: grid; gap: 14px;}
.card {display: flex; flex-direction: column; gap: 8px; padding: 16px; border-radius: 14px; border: 1px solid rgba(128,128,128,0.25); background: rgba(128,128,128,0.06);}
.card.kw {border-left: 4px solid #F59E0B;}
.card.sem {border-left: 4px solid #6366F1;}
.chip {align-self: flex-start; padding: 3px 10px; border-radius: 999px; background: rgba(99,102,241,0.15); color: #818CF8; font-size: 0.72rem; font-weight: 600; letter-spacing: 0.04em; text-transform: uppercase;}
.name {font-size: 1rem; font-weight: 600; line-height: 1.35; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;}
.desc {font-size: 0.86rem; line-height: 1.5; opacity: 0.75; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;}
.price {font-size: 1.2rem; font-weight: 700; color: #6366F1;}
.empty {padding: 22px; border-radius: 14px; border: 1px dashed rgba(128,128,128,0.45); opacity: 0.8; text-align: center;}
</style>
""",
    unsafe_allow_html=True,
)


def inr(value):
    digits = str(int(round(value)))
    if len(digits) > 3:
        head, tail = digits[:-3], digits[-3:]
        head = re.sub(r"(\d)(?=(\d\d)+$)", r"\1,", head)
        digits = head + "," + tail
    return "₹" + digits


def shorten(text, size):
    text = " ".join(str(text).split())
    if len(text) <= size:
        return text
    return text[:size].rsplit(" ", 1)[0] + "…"


def card(item, kind):
    return (
        f'<div class="card {kind}">'
        f'<span class="chip">{html.escape(item["category"])}</span>'
        f'<div class="name">{html.escape(item["name"])}</div>'
        f'<div class="desc">{html.escape(shorten(item["description"], 140))}</div>'
        f'<div class="price">{inr(item["price"])}</div>'
        "</div>"
    )


def column(container, kind, title, subtitle, items, empty_text):
    dot = "kw" if kind == "kw" else "sem"
    with container:
        st.markdown(
            f'<div class="colhead"><span class="dot {dot}"></span>{title}</div>'
            f'<div class="colsub">{subtitle}</div>',
            unsafe_allow_html=True,
        )
        label = "result" if len(items) == 1 else "results"
        st.markdown(f'<div class="count">{len(items)} {label}</div>', unsafe_allow_html=True)
        if items:
            st.markdown(
                '<div class="stack">' + "".join(card(i, kind) for i in items) + "</div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(f'<div class="empty">{empty_text}</div>', unsafe_allow_html=True)


st.markdown(
    '<div class="title">Keyword vs Semantic Search</div>'
    '<div class="subtitle">The same query, answered two ways. Left matches exact words, right matches meaning.</div>',
    unsafe_allow_html=True,
)

query = st.text_input("Search", placeholder="Search products", label_visibility="collapsed")

if not query.strip():
    st.stop()

try:
    with st.spinner("Searching..."):
        response = requests.get(f"{API}/compare", params={"q": query.strip(), "limit": LIMIT}, timeout=60)
        response.raise_for_status()
        data = response.json()
except requests.RequestException:
    st.error("Backend is not running. Start it with: uvicorn main:app --reload")
    st.stop()

if data.get("max_price_from_query"):
    st.markdown(
        f'<div class="meta"><span class="tag">Up to {inr(data["max_price_from_query"])}</span></div>',
        unsafe_allow_html=True,
    )

left, right = st.columns(2, gap="large")
column(
    left, "kw", "Keyword search",
    "PostgreSQL full-text search. Every word must appear in the product text.",
    data["keyword"],
    "No product contains all of these words.",
)
column(
    right, "sem", "Semantic search",
    "pgvector similarity. Finds products closest in meaning to the query.",
    data["semantic"],
    "No products match the filters.",
)

if not data["keyword"] and data["semantic"]:
    st.info("Keyword search found nothing, while semantic search still returned related products.")