# notebooks

Aquí está `riesgo_retraso_pedidos.ipynb`, el notebook donde se hace el trabajo de machine learning.
Cuenta el proyecto de principio a fin, así que es el mejor lugar para empezar si quieres entender qué
hicimos y por qué lo decidimos así.

## Qué tiene

1. El problema de negocio.
2. El contexto y el pipeline de datos.
3. El esquema de la base de datos.
4. La importación de las tablas silver desde BigQuery.
5. El análisis exploratorio, tabla por tabla, y la definición de qué es llegar tarde.
6. La limpieza y la tabla final del modelo, con una fila por pedido.
7. El modelado, la evaluación y las conclusiones, que están en curso.

## Cómo correrlo

Está pensado para Google Colab. Al empezar pide entrar con una cuenta de Google que tenga permiso de
lectura sobre el proyecto de BigQuery, y desde ahí lee las tablas silver. No necesita ningún archivo
en el computador.
