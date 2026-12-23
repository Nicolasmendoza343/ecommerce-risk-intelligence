CREATE OR REPLACE TABLE `portfolio-datasets-517504.ecommerce_risk_intelligence_silver.sellers` (
  seller_id STRING OPTIONS(description="Identificador único del vendedor."),
  seller_zip_code_prefix STRING OPTIONS(description="Primeros 5 dígitos del código postal del vendedor. Texto, para conservar los ceros a la izquierda; se une con geolocation."),
  seller_city STRING OPTIONS(description="Ciudad del vendedor."),
  seller_state STRING OPTIONS(description="Estado de Brasil del vendedor, en sigla de 2 letras (por ejemplo SP).")
)
OPTIONS(
  description="Una fila por vendedor. Fuente: raw.sellers.",
  labels=[("proyecto", "ecommerce-risk-intelligence"), ("capa", "silver"), ("fuente", "olist")]
)
AS
SELECT
  seller_id,
  seller_zip_code_prefix,
  seller_city,
  seller_state
FROM `portfolio-datasets-517504.ecommerce_risk_intelligence_raw.sellers`;
