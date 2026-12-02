import re
from pathlib import Path
import pandas as pd

SAMPLE_SIZE = 6000
TOP_CATEGORIES = 12

root = Path(__file__).parent.parent
raw = pd.read_csv(root / "data" / "flipkart_com-ecommerce_sample.csv")
print(list(raw.columns))


def split_tree(value):
    value = re.sub(r'^\["|"\]$', "", str(value))
    return [p.strip() for p in value.split(">>")]


parts = raw["product_category_tree"].apply(split_tree)

df = pd.DataFrame()
df["name"] = raw["product_name"]
df["category"] = parts.str[0]
df["category_path"] = parts.apply(lambda p: " > ".join(p[:-1]) if len(p) > 1 else p[0])
df["price"] = pd.to_numeric(raw["discounted_price"].fillna(raw["retail_price"]), errors="coerce")
df["description"] = raw["description"].astype(str).str.strip().str.slice(0, 500)

df = df.dropna(subset=["name", "price"])
df = df[(df["price"] > 0) & (df["description"].str.len() > 20) & (df["description"] != "nan")]
df = df.drop_duplicates(subset="name")

top = df["category"].value_counts().head(TOP_CATEGORIES).index
df = df[df["category"].isin(top)]
df = df.sample(n=min(SAMPLE_SIZE, len(df)), random_state=42)

df.to_csv(root / "products.csv", index=False)
print(len(df), "products saved")
print(df["category"].value_counts())
print(df["price"].describe())