# docs

Los diagramas del proyecto. Cada uno está como imagen (`.png`) y como archivo editable de draw.io
(`.drawio`).

## Dónde encaja

No es una fase del pipeline: es el mapa de todas. El notebook y los README usan estas imágenes para
explicar cómo está armado el proyecto.

## La idea

Un diagrama explica en un vistazo lo que cuesta varios párrafos. Guardamos el `.drawio` junto a la
imagen para que cualquiera pueda actualizarlo cuando el proyecto cambie, en vez de rehacerlo desde
cero.

## Qué muestra cada uno

- `arquitectura`: el recorrido completo, de Kaggle a BigQuery por las tres capas, de silver al
  notebook y del modelo entrenado a la app.
- `pipeline`: qué hace GitHub Actions en un pull request y qué hace cuando el cambio llega a `main`.
- `esquema`: las 7 tablas de silver, sus columnas con su tipo y cómo se relacionan entre sí.
- `modelo_logistica`: la arquitectura de la regresión logística, una suma con un peso por columna
  que pasa por la sigmoide, con los valores de `C` que probamos.
- `modelo_xgboost`: la arquitectura de XGBoost, muchos árboles pequeños que se suman, un árbol de
  ejemplo por dentro y los valores de `n_estimators`, `learning_rate` y `max_depth` que probamos.
- `modelo_red`: la arquitectura de la red neuronal, con su capa oculta ReLU y su neurona de salida,
  las seis formas que probamos con su número de parámetros y los valores de `alpha` y
  `learning_rate_init`.

Para cambiar uno, abre el `.drawio` en https://app.diagrams.net o con la extensión de draw.io de
VS Code, y vuelve a exportar el `.png`.
