CREATE OR REPLACE TABLE `portfolio-datasets-517504.ecommerce_risk_intelligence_silver.customers` (
  customer_id STRING OPTIONS(description="Llave hacia el dataset de pedidos. Cada pedido tiene un customer_id único."),
  customer_unique_id STRING OPTIONS(description="Identificador único de un cliente."),
  customer_zip_code_prefix STRING OPTIONS(description="Primeros cinco dígitos del código postal del cliente."),
  customer_city STRING OPTIONS(description="Nombre de la ciudad del cliente."),
  customer_state STRING OPTIONS(description="Estado del cliente.")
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
