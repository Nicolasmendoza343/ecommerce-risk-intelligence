# ci

`verify.py` es la última revisión del pipeline de datos.

## Dónde encaja

```
raw ──▶ silver ──▶ gold ──▶ verificar (verify.py)
```

Corre al final de cada pipeline que escribe en BigQuery, sin importar qué capas se reconstruyeron.

## La idea

Que una consulta termine sin error no quiere decir que la tabla haya quedado bien. Esta revisión
confirma que lo que se publicó está completo y documentado, y si algo falta, el pipeline queda en
rojo y dice exactamente qué tabla es y qué le falta. Es la diferencia entre enterarse en el pipeline
y enterarse cuando alguien abre el dashboard vacío.

## Qué hace, paso a paso

1. Arma la lista de tablas esperadas sin escribirla a mano: las de raw salen de
   `src/ingestion/raw_descriptions.json`, y las de silver y gold, de los archivos de `sql/`. Si
   alguien agrega un SQL nuevo, la revisión lo incluye sola.
2. Para cada tabla comprueba que exista, que tenga filas, que tenga descripción, que lleve la
   etiqueta de su capa y que ninguna columna se haya quedado sin descripción.
3. Junta todos los problemas, los imprime y, si hay alguno, termina con error.
