CREATE OR REPLACE TABLE `portfolio-datasets-517504.ecommerce_risk_intelligence_silver.products` (
  product_id STRING OPTIONS(description="Identificador único del producto."),
  product_category_name STRING OPTIONS(description="Categoría del producto en portugués."),
  product_category_name_english STRING OPTIONS(description="Categoría del producto en inglés, según category_translation. Vacía si la categoría no tiene traducción."),
  product_name_length INT64 OPTIONS(description="Número de caracteres del nombre del producto en la publicación."),
  product_description_length INT64 OPTIONS(description="Número de caracteres de la descripción del producto en la publicación."),
  product_photos_qty INT64 OPTIONS(description="Número de fotos publicadas del producto."),
  product_weight_g INT64 OPTIONS(description="Peso del producto en gramos."),
  product_length_cm INT64 OPTIONS(description="Largo del producto en centímetros."),
  product_height_cm INT64 OPTIONS(description="Alto del producto en centímetros."),
  product_width_cm INT64 OPTIONS(description="Ancho del producto en centímetros.")
)
OPTIONS(
  description="Una fila por producto, con la categoría traducida al inglés y las medidas como enteros. Fuente: raw.products y raw.category_translation.",
  labels=[("proyecto", "ecommerce-risk-intelligence"), ("capa", "silver"), ("fuente", "olist")]
)
AS
SELECT
  p.product_id,
  p.product_category_name,
  t.product_category_name_english,
  CAST(p.product_name_lenght AS INT64) AS product_name_length,
  CAST(p.product_description_lenght AS INT64) AS product_description_length,
  CAST(p.product_photos_qty AS INT64) AS product_photos_qty,
  CAST(p.product_weight_g AS INT64) AS product_weight_g,
  CAST(p.product_length_cm AS INT64) AS product_length_cm,
  CAST(p.product_height_cm AS INT64) AS product_height_cm,
  CAST(p.product_width_cm AS INT64) AS product_width_cm
FROM `portfolio-datasets-517504.ecommerce_risk_intelligence_raw.products` AS p
LEFT JOIN `portfolio-datasets-517504.ecommerce_risk_intelligence_raw.category_translation` AS t
  USING (product_category_name);
