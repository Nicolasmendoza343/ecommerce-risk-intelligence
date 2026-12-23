from pathlib import Path

import dotenv
from google.cloud import bigquery

PROJECT = "portfolio-datasets-517504"
SQL_DIR = Path(__file__).resolve().parents[2] / "sql"
LAYERS = ["silver", "gold"]  # gold lee de silver, así que va después

dotenv.load_dotenv()
client = bigquery.Client(project=PROJECT)

for layer in LAYERS:
    # cada archivo crea la tabla que lleva su nombre: sql/silver/orders.sql -> silver.orders
    for sql_file in sorted((SQL_DIR / layer).glob("*.sql")):
        client.query(sql_file.read_text(encoding="utf-8")).result()
        table_id = f"{PROJECT}.ecommerce_risk_intelligence_{layer}.{sql_file.stem}"
        print(layer, sql_file.stem, client.get_table(table_id).num_rows)
