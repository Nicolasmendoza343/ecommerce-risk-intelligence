CREATE OR REPLACE TABLE `portfolio-datasets-517504.ecommerce_risk_intelligence_silver.orders` (
  order_id STRING OPTIONS(description="Identificador único del pedido."),
  customer_id STRING OPTIONS(description="Llave hacia el dataset de clientes. Cada pedido tiene un customer_id único."),
  order_status STRING OPTIONS(description="Referencia al estado del pedido (delivered, shipped, etc.)."),
  order_purchase_timestamp DATETIME OPTIONS(description="Muestra la fecha y hora de la compra."),
  order_approved_at DATETIME OPTIONS(description="Muestra la fecha y hora de aprobación del pago."),
  order_delivered_carrier_date DATETIME OPTIONS(description="Muestra la fecha y hora de despacho del pedido, cuando se entregó al socio logístico."),
  order_delivered_customer_date DATETIME OPTIONS(description="Muestra la fecha real de entrega del pedido al cliente."),
  order_estimated_delivery_date DATETIME OPTIONS(description="Muestra la fecha estimada de entrega que se informó al cliente en el momento de la compra.")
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
