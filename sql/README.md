# sql

Las consultas que construyen las tablas en BigQuery. Cada archivo crea la tabla que lleva su nombre:
`silver/orders.sql` crea `silver.orders`. Las corre `src/transform/run_sql.py`, primero silver y
después gold, porque gold lee de silver.

Cada tabla lleva su descripción, la descripción de cada columna y las etiquetas de proyecto, capa y
fuente. La revisión final del pipeline (`ci/verify.py`) comprueba que no falte ninguna.

## silver

Toma las tablas de raw, que llegan como texto, y les pone sus tipos: las fechas como DATETIME, el
dinero como NUMERIC y las medidas como números. Son 7 tablas: `orders`, `order_items`, `payments`,
`products`, `customers`, `sellers` y `geolocation`. En `products` ya viene el nombre de la categoría
en inglés.

## gold

Tablas listas para usar. Por ahora hay una, `tablero_pedidos`, que alimenta el dashboard: una fila
por pedido entregado, con el estado del cliente y el del vendedor, la distancia entre los dos, la
categoría, los totales, el plazo prometido y si llegó tarde.

## Probar sin crear nada

`python src/transform/run_sql.py --dry-run` le pide a BigQuery que valide cada consulta sin crear la
tabla. Es lo mismo que hace el pipeline en cada pull request.
