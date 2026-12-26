# ci

`verify.py` es la última revisión del pipeline de datos. Después de cargar y transformar, entra a
BigQuery y comprueba que cada tabla esperada de raw, silver y gold exista, tenga filas, tenga
descripción, tenga la etiqueta de su capa y no tenga columnas sin describir. Si algo falla, el
pipeline queda en rojo y dice qué tabla es y qué le falta.

La lista de tablas no está escrita a mano. Las de raw salen de `src/ingestion/raw_descriptions.json`,
y las de silver y gold, de los archivos de `sql/`. Si alguien agrega un SQL nuevo, la revisión lo
incluye sola.
