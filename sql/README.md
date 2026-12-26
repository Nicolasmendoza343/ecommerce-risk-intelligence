# sql

Las consultas que construyen las tablas de silver y gold en BigQuery.

## Dónde encaja

```
raw (texto) ──▶ silver/ (tipos y nombres) ──▶ gold/ (tabla del tablero) ──▶ app
                    │
                    └──▶ notebook (análisis y modelo)
```

silver es la capa de la que leen el notebook y gold. gold es la que lee la app.

## La idea

Un archivo, una tabla. Cada `.sql` es un `CREATE OR REPLACE TABLE` con toda su lógica adentro: las
columnas con su descripción, la descripción de la tabla, sus etiquetas y el `SELECT` que la llena.
Nadie tiene que buscar en otro lado cómo se arma una tabla. Las corre `src/transform/run_sql.py`.

Como cada tabla se reemplaza completa en cada corrida, el resultado siempre es el mismo con los
mismos datos, y una tabla que el sandbox borró a los 60 días se recupera con solo volver a correr.

## silver: dejar los datos usables

Toma las tablas de raw, que llegan como texto, y en cada una:

1. Convierte cada columna a su tipo: las fechas a DATETIME, el dinero a NUMERIC, las coordenadas a
   FLOAT64 y las medidas a enteros.
2. Corrige los nombres que vienen mal escritos en el original, como `product_name_lenght`, que pasa
   a `product_name_length`.
3. En `products`, le pega el nombre de la categoría en inglés desde la tabla de traducciones.

No filtra ni corrige valores: un dato raro llega a silver tal cual, y el análisis decide qué hacer
con él. Son 7 tablas: `orders`, `order_items`, `payments`, `products`, `customers`, `sellers` y
`geolocation`.

## gold: una tabla para el dashboard

`tablero_pedidos` tiene una fila por pedido entregado y solo las columnas que muestra el dashboard.
Se arma por partes:

1. **entregados**: los pedidos entregados que tienen fecha de entrega, con el estado del cliente.
2. **puntos**: un solo punto por código postal, promediando las coordenadas que caen dentro de
   Brasil.
3. **vendedor**: la distancia en línea recta de cada vendedor al cliente; si el pedido tiene varios,
   se queda el más lejano, porque es el envío que más tarda.
4. **articulos**: cuántos artículos trae el pedido, cuánto suman el precio y el flete, y la categoría
   del artículo más caro.
5. **El resultado**: une las partes y calcula el mes de compra, el plazo prometido, los días frente a
   lo prometido y si llegó tarde, que es llegar al menos un día después del día prometido.

La tabla del modelo no está aquí: se arma en el notebook, porque solo puede llevar lo que se conoce al
momento de la compra.

## Probar sin crear nada

`python src/transform/run_sql.py --dry-run` le pide a BigQuery que valide cada consulta sin crear la
tabla.
