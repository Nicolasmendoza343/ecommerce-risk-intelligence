# La app de Streamlit entra con esta cuenta: lee solo el dataset gold y corre consultas.
resource "google_service_account" "app" {
  account_id   = "streamlit-app"
  display_name = "App de Streamlit"
  description  = "Cuenta de la app publica de Streamlit, con lectura sobre el dataset gold"
}

resource "google_bigquery_dataset_iam_member" "app_lee_gold" {
  dataset_id = google_bigquery_dataset.capa["gold"].dataset_id
  role       = "roles/bigquery.dataViewer"
  member     = "serviceAccount:${google_service_account.app.email}"
}

# las consultas son trabajos del proyecto, así que este permiso no se puede dar por dataset
resource "google_project_iam_member" "app_consultas" {
  project = var.project_id
  role    = "roles/bigquery.jobUser"
  member  = "serviceAccount:${google_service_account.app.email}"
}
