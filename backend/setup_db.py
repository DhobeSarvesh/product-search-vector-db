from pathlib import Path
from db import get_conn

sql = (Path(__file__).parent / "schema.sql").read_text()
conn = get_conn()
with conn.cursor() as cur:
    cur.execute(sql)
conn.commit()
conn.close()
print("Database ready")