# src

Los scripts de Python que mueven los datos. Los corre GitHub Actions, no una persona desde su
computador.

- `ingestion/load_raw.py` baja el dataset de Olist desde Kaggle con kagglehub y carga los 9 CSV en el
  dataset raw de BigQuery, con todas las columnas como texto. Las descripciones de las tablas y de
  las columnas salen de `ingestion/raw_descriptions.json`; si a una columna le falta la suya, la
  carga falla a propósito.
- `transform/run_sql.py` corre los SQL de `sql/silver` y después los de `sql/gold`. Con `--dry-run`
  solo los valida, sin crear nada.

Las librerías que necesitan están en `requirements.txt`, en la raíz del repositorio.
