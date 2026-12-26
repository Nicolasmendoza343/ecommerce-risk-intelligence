CREATE OR REPLACE TABLE `portfolio-datasets-517504.ecommerce_risk_intelligence_gold.tablero_pedidos` (
  order_id STRING OPTIONS(description="Identificador único del pedido."),
  fecha_compra DATETIME OPTIONS(description="Fecha y hora de la compra."),
  mes_compra DATE OPTIONS(description="Primer día del mes de la compra."),
  estado_cliente STRING OPTIONS(description="Sigla del estado de Brasil donde vive el cliente."),
  estado_vendedor STRING OPTIONS(description="Sigla del estado del vendedor del pedido que está más lejos del cliente."),
  mismo_estado BOOL OPTIONS(description="Verdadero si el cliente y ese vendedor están en el mismo estado."),
  distancia_km FLOAT64 OPTIONS(description="Distancia en línea recta, en kilómetros, entre el código postal del cliente y el del vendedor más lejano. Vacía si alguno de los dos no tiene coordenadas."),
  categoria STRING OPTIONS(description="Categoría, en portugués, del artículo más caro del pedido; sin_categoria si el producto no la tiene."),
  n_articulos INT64 OPTIONS(description="Cantidad de artículos del pedido."),
  precio_total NUMERIC OPTIONS(description="Suma del precio de los artículos del pedido, en reales."),
  flete_total NUMERIC OPTIONS(description="Suma del flete de los artículos del pedido, en reales."),
  plazo_prometido_dias INT64 OPTIONS(description="Días entre el día de la compra y el día de entrega prometido."),
  dias_frente_prometido INT64 OPTIONS(description="Días entre el día de entrega prometido y el día de entrega real; negativo si llegó antes de lo prometido."),
  tarde BOOL OPTIONS(description="Verdadero si el pedido llegó al menos un día después del día prometido.")
)
OPTIONS(
  description="Una fila por pedido entregado con fecha de entrega, con las columnas que muestra el tablero de retrasos. Fuente: silver.",
  labels=[("proyecto", "ecommerce-risk-intelligence"), ("capa", "gold"), ("fuente", "olist")]
)
AS
WITH
entregados AS (
  SELECT
    o.order_id,
    o.order_purchase_timestamp,
    o.order_delivered_customer_date,
    o.order_estimated_delivery_date,
    c.customer_state,
    c.customer_zip_code_prefix
  FROM `portfolio-datasets-517504.ecommerce_risk_intelligence_silver.orders` AS o
  JOIN `portfolio-datasets-517504.ecommerce_risk_intelligence_silver.customers` AS c USING (customer_id)
  WHERE o.order_status = 'delivered'
    AND o.order_delivered_customer_date IS NOT NULL
),

-- Un punto por código postal: el promedio de sus puntos que caen dentro de Brasil.
puntos AS (
  SELECT
    geolocation_zip_code_prefix AS zip,
    ST_GEOGPOINT(AVG(geolocation_lng), AVG(geolocation_lat)) AS punto
  FROM `portfolio-datasets-517504.ecommerce_risk_intelligence_silver.geolocation`
  WHERE geolocation_lat BETWEEN -33.75 AND 5.27
    AND geolocation_lng BETWEEN -73.99 AND -34.79
  GROUP BY geolocation_zip_code_prefix
),

-- Con varios vendedores queda el más lejano del cliente; sin coordenadas, el primero por seller_id.
vendedor AS (
  SELECT
    e.order_id,
    s.seller_state,
    ROUND(ST_DISTANCE(pc.punto, ps.punto) / 1000, 1) AS distancia_km
  FROM entregados AS e
  JOIN (
    SELECT DISTINCT order_id, seller_id
    FROM `portfolio-datasets-517504.ecommerce_risk_intelligence_silver.order_items`
  ) AS i USING (order_id)
  JOIN `portfolio-datasets-517504.ecommerce_risk_intelligence_silver.sellers` AS s USING (seller_id)
  LEFT JOIN puntos AS pc ON pc.zip = e.customer_zip_code_prefix
  LEFT JOIN puntos AS ps ON ps.zip = s.seller_zip_code_prefix
  WHERE TRUE
  QUALIFY ROW_NUMBER() OVER (PARTITION BY e.order_id ORDER BY distancia_km DESC NULLS LAST, s.seller_id) = 1
),

-- La categoría del pedido es la de su artículo más caro.
articulos AS (
  SELECT
    i.order_id,
    COUNT(*) AS n_articulos,
    SUM(i.price) AS precio_total,
    SUM(i.freight_value) AS flete_total,
    ARRAY_AGG(IFNULL(p.product_category_name, 'sin_categoria') ORDER BY i.price DESC, i.product_id LIMIT 1)[OFFSET(0)] AS categoria
  FROM `portfolio-datasets-517504.ecommerce_risk_intelligence_silver.order_items` AS i
  LEFT JOIN `portfolio-datasets-517504.ecommerce_risk_intelligence_silver.products` AS p USING (product_id)
  GROUP BY i.order_id
)

SELECT
  e.order_id,
  e.order_purchase_timestamp AS fecha_compra,
  DATE_TRUNC(DATE(e.order_purchase_timestamp), MONTH) AS mes_compra,
  e.customer_state AS estado_cliente,
  v.seller_state AS estado_vendedor,
  e.customer_state = v.seller_state AS mismo_estado,
  v.distancia_km,
  a.categoria,
  a.n_articulos,
  a.precio_total,
  a.flete_total,
  DATE_DIFF(DATE(e.order_estimated_delivery_date), DATE(e.order_purchase_timestamp), DAY) AS plazo_prometido_dias,
  DATE_DIFF(DATE(e.order_delivered_customer_date), DATE(e.order_estimated_delivery_date), DAY) AS dias_frente_prometido,
  DATE(e.order_delivered_customer_date) > DATE(e.order_estimated_delivery_date) AS tarde
FROM entregados AS e
JOIN articulos AS a USING (order_id)
JOIN vendedor AS v USING (order_id);
