CREATE OR REPLACE TABLE `portfolio-datasets-517504.ecommerce_risk_intelligence_silver.order_items` (
  order_id STRING OPTIONS(description="Pedido al que pertenece el artículo; se une con orders."),
  order_item_id INT64 OPTIONS(description="Número del artículo dentro del pedido: 1, 2, 3…"),
  product_id STRING OPTIONS(description="Producto vendido; se une con products."),
  seller_id STRING OPTIONS(description="Vendedor del artículo; se une con sellers."),
  shipping_limit_date DATETIME OPTIONS(description="Fecha límite para que el vendedor entregue el artículo a la transportadora."),
  price NUMERIC OPTIONS(description="Precio del artículo en reales (BRL)."),
  freight_value NUMERIC OPTIONS(description="Flete del artículo en reales (BRL). Si el pedido tiene varios artículos, el flete se reparte entre ellos.")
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
