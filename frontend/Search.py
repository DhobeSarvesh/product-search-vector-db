import html
import re
import requests
import streamlit as st

API = "http://127.0.0.1:8000"
LIMIT = 12

st.set_page_config(page_title="Product Search", page_icon="🛍️", layout="wide")

st.markdown(
    """
<style>
#MainMenu, footer, header {visibility: hidden;}
.block-container {max-width: 1150px; padding-top: 2.5rem;}
.title {font-size: 2.4rem; font-weight: 800; line-height: 1.2;}
.subtitle {opacity: 0.7; margin: 4px 0 22px 0; font-size: 1.05rem;}
div[data-testid="stTextInput"] input {font-size: 1.1rem; padding: 14px 16px;}
.meta {display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin: 22px 0 10px 0; font-size: 0.95rem;}
.tag {padding: 3px 12px; border-radius: 999px; border: 1px solid rgba(128,128,128,0.35); font-size: 0.82rem; opacity: 0.85;}
.grid {display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 16px;}
.card {display: flex; flex-direction: column; gap: 10px; padding: 18px; border-radius: 14px; border: 1px solid rgba(128,128,128,0.25); background: rgba(128,128,128,0.06); transition: transform 0.15s, box-shadow 0.15s, border-color 0.15s;}
.card:hover {transform: translateY(-3px); box-shadow: 0 8px 24px rgba(0,0,0,0.18); border-color: #6366F1;}
.chip {align-self: flex-start; padding: 3px 10px; border-radius: 999px; background: rgba(99,102,241,0.15); color: #818CF8; font-size: 0.72rem; font-weight: 600; letter-spacing: 0.04em; text-transform: uppercase;}
.name {font-size: 1.02rem; font-weight: 600; line-height: 1.35; min-height: 2.7em; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;}
.desc {font-size: 0.88rem; line-height: 1.5; opacity: 0.75; min-height: 4.5em; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden;}
.price {margin-top: auto; font-size: 1.35rem; font-weight: 700; color: #6366F1;}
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


def card(item):
    return (
        '<div class="card">'
        f'<span class="chip">{html.escape(item["category"])}</span>'
        f'<div class="name">{html.escape(item["name"])}</div>'
        f'<div class="desc">{html.escape(shorten(item["description"], 180))}</div>'
        f'<div class="price">{inr(item["price"])}</div>'
        "</div>"
    )


@st.cache_data(ttl=600)
def get_categories():
    response = requests.get(f"{API}/categories", timeout=10)
    response.raise_for_status()
    return response.json()


st.markdown(
    '<div class="title">Product Search</div>'
    '<div class="subtitle">Describe what you need and find matching products by meaning, not just keywords.</div>',
    unsafe_allow_html=True,
)

try:
    categories = get_categories()
except requests.RequestException:
    st.error("Backend is not running. Start it with: uvicorn main:app --reload")
    st.stop()

query = st.text_input("Search", placeholder="Search products", label_visibility="collapsed")

col_category, col_min, col_max = st.columns([2, 1, 1])
category = col_category.selectbox("Category", ["All"] + categories)
min_price = col_min.number_input("Min price (₹)", min_value=0, value=None, step=100, placeholder="No minimum")
max_price = col_max.number_input("Max price (₹)", min_value=1, value=None, step=100, placeholder="No limit")

if not query.strip():
    st.stop()

if min_price and max_price and min_price > max_price:
    st.warning("Min price is higher than max price.")
    st.stop()

params = {"q": query.strip(), "limit": LIMIT}
if category != "All":
    params["category"] = category
if min_price:
    params["min_price"] = min_price
if max_price:
    params["max_price"] = max_price

try:
    with st.spinner("Searching..."):
        response = requests.get(f"{API}/search", params=params, timeout=60)
        response.raise_for_status()
        data = response.json()
except requests.RequestException:
    st.error("Search failed. Check that the backend is running.")
    st.stop()

if data["count"] == 0:
    st.info("No products found. Try different words or loosen the filters.")
    st.stop()

tags = []
if category != "All":
    tags.append(category)
if min_price:
    tags.append(f"From {inr(min_price)}")
effective_max = max_price or data.get("max_price_from_query")
if effective_max:
    tags.append(f"Up to {inr(effective_max)}")

label = "result" if data["count"] == 1 else "results"
tag_html = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in tags)
st.markdown(f'<div class="meta"><b>{data["count"]} {label}</b>{tag_html}</div>', unsafe_allow_html=True)

st.markdown('<div class="grid">' + "".join(card(item) for item in data["results"]) + "</div>", unsafe_allow_html=True)