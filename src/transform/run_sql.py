import sys
from pathlib import Path

import dotenv
from google.cloud import bigquery

PROJECT = "portfolio-datasets-517504"
SQL_DIR = Path(__file__).resolve().parents[2] / "sql"
# capas que llegan como argumento; sin ninguna corre las dos, y gold va después porque lee de silver
LAYERS = [arg for arg in sys.argv[1:] if not arg.startswith("--")] or ["silver", "gold"]
DRY_RUN = "--dry-run" in sys.argv  # BigQuery valida cada consulta sin crear la tabla

for layer in LAYERS:
    if not (SQL_DIR / layer).is_dir():
        sys.exit(f"capa desconocida: {layer}")

dotenv.load_dotenv()
client = bigquery.Client(project=PROJECT)

for layer in LAYERS:
    # cada archivo crea la tabla que lleva su nombre: sql/silver/orders.sql -> silver.orders
    for sql_file in sorted((SQL_DIR / layer).glob("*.sql")):
        sql = sql_file.read_text(encoding="utf-8")
        if DRY_RUN:
            client.query(sql, job_config=bigquery.QueryJobConfig(dry_run=True))
            print(layer, sql_file.stem, "ok")
            continue
        client.query(sql).result()
        table_id = f"{PROJECT}.ecommerce_risk_intelligence_{layer}.{sql_file.stem}"
        print(layer, sql_file.stem, client.get_table(table_id).num_rows)
