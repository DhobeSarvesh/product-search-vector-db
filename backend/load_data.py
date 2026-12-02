from pathlib import Path
import pandas as pd
from psycopg2.extras import execute_values
from db import get_conn
from embedder import embed

df = pd.read_csv(Path(__file__).parent.parent / "products.csv")
texts = (df["name"] + ". " + df["category_path"].fillna("") + ". " + df["description"]).tolist()

vectors = []
for i in range(0, len(texts), 256):
    vectors.extend(embed(texts[i:i + 256]))
    print(f"Embedded {min(i + 256, len(texts))}/{len(texts)}")

rows = [
    (r.name, r.description, float(r.price), r.category, "[" + ",".join(f"{x:.6f}" for x in v) + "]")
    for r, v in zip(df.itertuples(), vectors)
]

conn = get_conn()
with conn.cursor() as cur:
    cur.execute("TRUNCATE products RESTART IDENTITY")
    execute_values(
        cur,
        "INSERT INTO products (name, description, price, category, embedding) VALUES %s",
        rows,
        template="(%s,%s,%s,%s,%s::vector)",
        page_size=200,
    )
conn.commit()
conn.close()
print(f"{len(rows)} products loaded")