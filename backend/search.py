import re
from db import get_conn
from embedder import embed

PRICE_PATTERN = re.compile(r"\b(?:under|below|less than|within|upto|up to)\s*(?:rs\.?|₹)?\s*(\d+)", re.IGNORECASE)


def parse_price(query):
    match = PRICE_PATTERN.search(query)
    if not match:
        return query, None
    cleaned = PRICE_PATTERN.sub("", query).strip()
    return (cleaned or query), float(match.group(1))


def search_products(query, category=None, min_price=None, max_price=None, limit=10):
    cleaned, parsed_max = parse_price(query)
    if max_price is None:
        max_price = parsed_max

    vector = "[" + ",".join(f"{x:.6f}" for x in embed([cleaned])[0]) + "]"

    conditions, filter_params = [], []
    if category:
        conditions.append("category = %s")
        filter_params.append(category)
    if min_price is not None:
        conditions.append("price >= %s")
        filter_params.append(min_price)
    if max_price is not None:
        conditions.append("price <= %s")
        filter_params.append(max_price)

    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
    sql = f"""
        SELECT id, name, description, price, category,
               1 - (embedding <=> %s::vector) AS score
        FROM products
        {where}
        ORDER BY embedding <=> %s::vector
        LIMIT %s
    """
    params = [vector] + filter_params + [vector, limit]

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SET LOCAL hnsw.ef_search = 1000")
            cur.execute(sql, params)
            rows = cur.fetchall()
    finally:
        conn.close()

    return [
        {
            "id": r[0],
            "name": r[1],
            "description": r[2],
            "price": float(r[3]),
            "category": r[4],
            "score": round(float(r[5]), 4),
        }
        for r in rows
    ]


def list_categories():
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT DISTINCT category FROM products ORDER BY category")
            return [r[0] for r in cur.fetchall()]
    finally:
        conn.close()



def keyword_search(query, category=None, min_price=None, max_price=None, limit=10):
    cleaned, parsed_max = parse_price(query)
    if max_price is None:
        max_price = parsed_max

    document = "to_tsvector('english', name || ' ' || description)"
    conditions = [f"{document} @@ q"]
    params = [cleaned]
    if category:
        conditions.append("category = %s")
        params.append(category)
    if min_price is not None:
        conditions.append("price >= %s")
        params.append(min_price)
    if max_price is not None:
        conditions.append("price <= %s")
        params.append(max_price)
    params.append(limit)

    sql = f"""
        SELECT id, name, description, price, category,
               ts_rank({document}, q) AS score
        FROM products, plainto_tsquery('english', %s) AS q
        WHERE {" AND ".join(conditions)}
        ORDER BY score DESC
        LIMIT %s
    """

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()
    finally:
        conn.close()

    return [
        {
            "id": r[0],
            "name": r[1],
            "description": r[2],
            "price": float(r[3]),
            "category": r[4],
            "score": round(float(r[5]), 4),
        }
        for r in rows
    ]