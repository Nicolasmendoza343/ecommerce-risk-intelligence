CREATE OR REPLACE TABLE `portfolio-datasets-517504.ecommerce_risk_intelligence_silver.orders` (
  order_id STRING OPTIONS(description="Identificador único del pedido."),
  customer_id STRING OPTIONS(description="Cliente del pedido; se une con customers.customer_id. Cada pedido tiene su propio customer_id."),
  order_status STRING OPTIONS(description="Estado del pedido en la fecha de corte del dataset (por ejemplo delivered o canceled)."),
  order_purchase_timestamp DATETIME OPTIONS(description="Fecha y hora de la compra, hora local de Brasil."),
  order_approved_at DATETIME OPTIONS(description="Fecha y hora en que se aprobó el pago. Vacía si nunca se aprobó."),
  order_delivered_carrier_date DATETIME OPTIONS(description="Fecha y hora en que el vendedor entregó el pedido a la transportadora. Vacía si no se despachó."),
  order_delivered_customer_date DATETIME OPTIONS(description="Fecha y hora real de entrega al cliente. Vacía si no se entregó. No se conoce al comprar."),
  order_estimated_delivery_date DATETIME OPTIONS(description="Fecha de entrega prometida al cliente en el momento de la compra.")
)
OPTIONS(
  description="Una fila por pedido de Olist (2016 a 2018), con las fechas convertidas a DATETIME. Fuente: raw.orders.",
  labels=[("proyecto", "ecommerce-risk-intelligence"), ("capa", "silver"), ("fuente", "olist")]
)
AS
SELECT
  order_id,
  customer_id,
  order_status,
  CAST(order_purchase_timestamp AS DATETIME) AS order_purchase_timestamp,
  CAST(order_approved_at AS DATETIME) AS order_approved_at,
  CAST(order_delivered_carrier_date AS DATETIME) AS order_delivered_carrier_date,
  CAST(order_delivered_customer_date AS DATETIME) AS order_delivered_customer_date,
  CAST(order_estimated_delivery_date AS DATETIME) AS order_estimated_delivery_date
FROM `portfolio-datasets-517504.ecommerce_risk_intelligence_raw.orders`;
