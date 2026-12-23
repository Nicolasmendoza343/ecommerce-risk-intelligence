import csv
import json
from pathlib import Path

import dotenv
import kagglehub
from google.cloud import bigquery


dotenv.load_dotenv()
client = bigquery.Client(project="portfolio-datasets-517504")

dataset_id = "portfolio-datasets-517504.ecommerce_risk_intelligence_raw"
labels = {"proyecto": "ecommerce-risk-intelligence", "capa": "raw", "fuente": "olist"}
descriptions = json.loads((Path(__file__).parent / "raw_descriptions.json").read_text(encoding="utf-8"))
files = {
    "orders": "olist_orders_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}

data_path = Path(kagglehub.dataset_download("olistbr/brazilian-ecommerce"))

for table, file_name in files.items():
    csv_path = data_path / file_name                  # ruta del csv dentro del dataset
    with open(csv_path, encoding="utf-8-sig") as f:   # abrimos el csv
        header = next(csv.reader(f))                  # primera fila: nombres de las columnas
        column_descriptions = descriptions[table]["columns"]  # una columna sin descripcion hace fallar la carga
        schema = [bigquery.SchemaField(column, "STRING", description=column_descriptions[column]) for column in header]
        table_id = f"{dataset_id}.{table}"
        client.delete_table(table_id, not_found_ok=True)

        # instrucciones de la carga en BigQuery
        job_config = bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.CSV,  # formato csv
            skip_leading_rows=1,                      # saltar la fila de encabezado
            schema=schema,                            # columnas armadas desde el encabezado
            allow_quoted_newlines=True,               # acepta saltos de linea dentro de comillas
            destination_table_description=descriptions[table]["description"],
        )

        with open(csv_path, "rb") as f_bytes:
            client.load_table_from_file(f_bytes, table_id, job_config=job_config).result()

        loaded = client.get_table(table_id)
        loaded.labels = labels                        # la carga no pone labels: se agregan despues
        client.update_table(loaded, ["labels"])
        print(table, loaded.num_rows)
