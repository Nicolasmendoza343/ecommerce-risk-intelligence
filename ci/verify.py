import json
import sys
from pathlib import Path

import dotenv
from google.api_core.exceptions import NotFound
from google.cloud import bigquery

PROJECT = "portfolio-datasets-517504"
ROOT = Path(__file__).resolve().parents[1]

# raw: las tablas de raw_descriptions.json; silver y gold: un .sql por tabla
expected = {
    "raw": json.loads((ROOT / "src/ingestion/raw_descriptions.json").read_text(encoding="utf-8")),
    "silver": [sql_file.stem for sql_file in (ROOT / "sql/silver").glob("*.sql")],
    "gold": [sql_file.stem for sql_file in (ROOT / "sql/gold").glob("*.sql")],
}

dotenv.load_dotenv()
client = bigquery.Client(project=PROJECT)
errors = []

for layer, tables in expected.items():
    for table in sorted(tables):
        table_id = f"{PROJECT}.ecommerce_risk_intelligence_{layer}.{table}"
        try:
            loaded = client.get_table(table_id)
        except NotFound:
            errors.append(f"{table_id}: no existe")
            continue

        undocumented = [field.name for field in loaded.schema if not field.description]
        if not loaded.num_rows:
            errors.append(f"{table_id}: sin filas")
        if not loaded.description:
            errors.append(f"{table_id}: sin descripcion de tabla")
        if loaded.labels.get("capa") != layer:
            errors.append(f"{table_id}: sin label capa={layer}")
        if undocumented:
            errors.append(f"{table_id}: columnas sin descripcion {undocumented}")
        print(layer, table, loaded.num_rows, "filas")

for error in errors:
    print("ERROR", error)
sys.exit(1 if errors else 0)
