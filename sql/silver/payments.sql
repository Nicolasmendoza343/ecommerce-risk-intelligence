CREATE OR REPLACE TABLE `portfolio-datasets-517504.ecommerce_risk_intelligence_silver.payments` (
  order_id STRING OPTIONS(description="Identificador único de un pedido."),
  payment_sequential INT64 OPTIONS(description="Un cliente puede pagar un pedido con más de un medio de pago. Si lo hace, se crea una secuencia para registrar todos los pagos."),
  payment_type STRING OPTIONS(description="Medio de pago elegido por el cliente."),
  payment_installments INT64 OPTIONS(description="Número de cuotas elegido por el cliente."),
  payment_value NUMERIC OPTIONS(description="Valor de la transacción.")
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
