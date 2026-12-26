# src

Los scripts de Python que mueven los datos. Los corre GitHub Actions, no una persona desde su
computador.

## Dónde encaja

```
Kaggle ──▶ raw ──▶ silver ──▶ gold
     ingestion/     transform/
     load_raw.py    run_sql.py
```

`ingestion/` es la puerta de entrada de los datos al proyecto, y `transform/` es el motor que
construye silver y gold a partir de los SQL de `sql/`.

## La idea

Python solo hace lo que SQL no puede: bajar archivos de internet y mandarlos a BigQuery. La lógica
de cada tabla, es decir qué columnas tiene, de dónde salen y cómo se calculan, vive completa en su
archivo de `sql/`. Así, para entender una tabla basta con leer un solo archivo, y el código de
Python no cambia cuando se agrega una tabla nueva.

## ingestion/load_raw.py: la carga a raw

1. Baja el dataset de Olist desde Kaggle con kagglehub.
2. Para cada uno de los 9 CSV lee la primera fila y arma el esquema con esos nombres de columna,
   todas como texto. Las descripciones de la tabla y de cada columna salen de
   `ingestion/raw_descriptions.json`; si a una columna le falta la suya, la carga falla a propósito,
   porque en este proyecto ninguna tabla queda sin documentar.
3. Borra la tabla si ya existía y la carga desde el archivo.
4. Le pone las etiquetas de proyecto, capa y fuente, que la carga no pone sola.

Todo entra como texto para que nada se pierda por un tipo mal adivinado. Los tipos se ponen después,
en silver, donde se pueden revisar.

## transform/run_sql.py: el motor de silver y gold

1. Lee qué capa le pidieron: `run_sql.py silver` o `run_sql.py gold`. Sin capa corre las dos, silver
   primero, porque gold lee de silver. Si le piden una capa que no existe, sale con error.
2. Recorre los archivos `.sql` de esa carpeta. Cada uno es un `CREATE OR REPLACE TABLE` completo, así
   que cada archivo crea la tabla que lleva su nombre: `sql/silver/orders.sql` crea `silver.orders`.
3. Manda cada consulta a BigQuery e imprime cuántas filas quedaron.

Con `--dry-run` no crea nada: BigQuery revisa que cada consulta sea válida y diga a qué tablas
apunta. Es lo que hace el pipeline en cada pull request.

Las librerías que necesitan están en `requirements.txt`, en la raíz del repositorio.
