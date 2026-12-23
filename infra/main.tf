provider "google" {
  project = var.project_id
}

resource "google_bigquery_dataset" "capa" {
  for_each    = var.capas
  dataset_id  = "ecommerce_risk_intelligence_${each.key}"
  description = each.value
  location    = var.location

  labels = {
    proyecto = "ecommerce-risk-intelligence"
    capa     = each.key
    fuente   = "olist"
  }

  # Sin facturacion, BigQuery vence las tablas y las particiones a los 60 dias.
  # Declararlos evita que cada plan quiera quitar esos vencimientos.
  default_table_expiration_ms     = 5184000000
  default_partition_expiration_ms = 5184000000
}
