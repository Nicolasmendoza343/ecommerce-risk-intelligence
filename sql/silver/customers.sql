CREATE OR REPLACE TABLE `portfolio-datasets-517504.ecommerce_risk_intelligence_silver.customers` (
  customer_id STRING OPTIONS(description="Cliente de un pedido; se une con orders.customer_id. Hay uno por pedido."),
  customer_unique_id STRING OPTIONS(description="Identificador de la persona: se repite cuando la misma persona compró varias veces."),
  customer_zip_code_prefix STRING OPTIONS(description="Primeros 5 dígitos del código postal del cliente. Texto, para conservar los ceros a la izquierda; se une con geolocation."),
  customer_city STRING OPTIONS(description="Ciudad del cliente."),
  customer_state STRING OPTIONS(description="Estado de Brasil del cliente, en sigla de 2 letras (por ejemplo SP).")
)
OPTIONS(
  description="Una fila por customer_id, es decir, por pedido; customer_unique_id identifica a la persona. Fuente: raw.customers.",
  labels=[("proyecto", "ecommerce-risk-intelligence"), ("capa", "silver"), ("fuente", "olist")]
)
AS
SELECT
  customer_id,
  customer_unique_id,
  customer_zip_code_prefix,
  customer_city,
  customer_state
FROM `portfolio-datasets-517504.ecommerce_risk_intelligence_raw.customers`;
