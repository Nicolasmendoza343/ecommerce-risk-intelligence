CREATE OR REPLACE TABLE `portfolio-datasets-517504.ecommerce_risk_intelligence_silver.geolocation` (
  geolocation_zip_code_prefix STRING OPTIONS(description="Primeros 5 dígitos del código postal."),
  geolocation_lat FLOAT64 OPTIONS(description="Latitud."),
  geolocation_lng FLOAT64 OPTIONS(description="Longitud."),
  geolocation_city STRING OPTIONS(description="Nombre de la ciudad."),
  geolocation_state STRING OPTIONS(description="Estado.")
)
OPTIONS(
  description="Una fila por punto geográfico de un prefijo postal, tal como llega de la fuente, con las coordenadas como FLOAT64. Fuente: raw.geolocation.",
  labels=[("proyecto", "ecommerce-risk-intelligence"), ("capa", "silver"), ("fuente", "olist")]
)
AS
SELECT
  geolocation_zip_code_prefix,
  CAST(geolocation_lat AS FLOAT64) AS geolocation_lat,
  CAST(geolocation_lng AS FLOAT64) AS geolocation_lng,
  geolocation_city,
  geolocation_state
FROM `portfolio-datasets-517504.ecommerce_risk_intelligence_raw.geolocation`;
