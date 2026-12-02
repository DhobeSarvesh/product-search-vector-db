import sys
from search import search_products

query = " ".join(sys.argv[1:]) or "gift for mother under 500"
for r in search_products(query, limit=5):
    print(f"{r['score']:.3f} | Rs.{r['price']:.0f} | {r['category']} | {r['name']}")