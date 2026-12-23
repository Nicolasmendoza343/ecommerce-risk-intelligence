CREATE OR REPLACE TABLE `portfolio-datasets-517504.ecommerce_risk_intelligence_silver.order_items` (
  order_id STRING OPTIONS(description="Identificador único del pedido."),
  order_item_id INT64 OPTIONS(description="Número secuencial que identifica el número de artículos incluidos en el mismo pedido."),
  product_id STRING OPTIONS(description="Identificador único del producto."),
  seller_id STRING OPTIONS(description="Identificador único del vendedor."),
  shipping_limit_date DATETIME OPTIONS(description="Muestra la fecha límite de envío del vendedor para entregar el pedido al socio logístico."),
  price NUMERIC OPTIONS(description="Precio del artículo."),
  freight_value NUMERIC OPTIONS(description="Valor del flete del artículo (si un pedido tiene más de un artículo, el valor del flete se divide entre los artículos).")
)
OPTIONS(
  description="Una fila por artículo de un pedido; la llave es (order_id, order_item_id). Fuente: raw.order_items.",
  labels=[("proyecto", "ecommerce-risk-intelligence"), ("capa", "silver"), ("fuente", "olist")]
)
AS
SELECT
  order_id,
  CAST(order_item_id AS INT64) AS order_item_id,
  product_id,
  seller_id,
  CAST(shipping_limit_date AS DATETIME) AS shipping_limit_date,
  CAST(price AS NUMERIC) AS price,
  CAST(freight_value AS NUMERIC) AS freight_value
FROM `portfolio-datasets-517504.ecommerce_risk_intelligence_raw.order_items`;
