from typing import Optional
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from search import search_products, list_categories, parse_price

app = FastAPI(title="Product Search API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/categories")
def categories():
    return list_categories()


@app.get("/search")
def search(
    q: str = Query(..., min_length=1),
    category: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    limit: int = Query(12, ge=1, le=50),
):
    _, parsed_max = parse_price(q)
    results = search_products(q, category, min_price, max_price, limit)
    return {
        "query": q,
        "count": len(results),
        "max_price_from_query": parsed_max if max_price is None else None,
        "results": results,
    }