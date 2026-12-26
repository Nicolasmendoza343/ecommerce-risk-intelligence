# docs

Los diagramas del proyecto. Cada uno está como imagen (`.png`) y como archivo editable de draw.io
(`.drawio`).

- `arquitectura` muestra el recorrido completo: de Kaggle a BigQuery, de ahí al notebook y del modelo
  entrenado a la app.
- `pipeline` muestra qué hace GitHub Actions en un pull request y qué hace cuando el cambio llega a
  `main`.
- `esquema` muestra las 7 tablas de silver, sus columnas y cómo se relacionan.

Para cambiar uno, abre el `.drawio` en https://app.diagrams.net o con la extensión de draw.io de
VS Code, y vuelve a exportar el `.png`.
