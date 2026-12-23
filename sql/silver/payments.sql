CREATE OR REPLACE TABLE `portfolio-datasets-517504.ecommerce_risk_intelligence_silver.payments` (
  order_id STRING OPTIONS(description="Pedido pagado; se une con orders."),
  payment_sequential INT64 OPTIONS(description="Número del pago dentro del pedido: un pedido puede pagarse con varios medios."),
  payment_type STRING OPTIONS(description="Medio de pago (por ejemplo credit_card o boleto)."),
  payment_installments INT64 OPTIONS(description="Número de cuotas del pago."),
  payment_value NUMERIC OPTIONS(description="Valor del pago en reales (BRL).")
)
OPTIONS(
  description="Una fila por pago de un pedido; la llave es (order_id, payment_sequential). Fuente: raw.payments.",
  labels=[("proyecto", "ecommerce-risk-intelligence"), ("capa", "silver"), ("fuente", "olist")]
)
AS
SELECT
  order_id,
  CAST(payment_sequential AS INT64) AS payment_sequential,
  payment_type,
  CAST(payment_installments AS INT64) AS payment_installments,
  CAST(payment_value AS NUMERIC) AS payment_value
FROM `portfolio-datasets-517504.ecommerce_risk_intelligence_raw.payments`;
