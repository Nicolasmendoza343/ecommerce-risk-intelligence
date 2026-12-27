# workflows

Los tres workflows del proyecto, que corren en GitHub Actions.

## Dónde encaja

Son los que mueven todo. Ninguna tabla ni ningún dataset se crea a mano: los crean estos pipelines
cuando un cambio llega a `main`.

```
pull request ──▶ solo revisa (no escribe en la nube)
merge a main ──▶ hace el trabajo
día 1 del mes ─▶ reconstruye todas las capas
```

## La idea

Lo que se revisa es lo mismo que después se ejecuta. En el pull request se ve si algo está roto antes
de que llegue a `main`, y cuando llega, nadie tiene que acordarse de correr nada.

## pipeline.yml: los datos

Se activa con cambios en `src/`, `sql/`, `ci/` o `requirements.txt`. Sus jobs, en orden:

1. **compilar**: instala las librerías y revisa la sintaxis de `src/` y `ci/`.
2. **ensayo**: le pide a BigQuery que valide todos los SQL sin crear nada.
3. **cambios**: solo en un merge. Mira qué capas tocó el cambio, y cada capa arrastra a las que leen
   de ella: un cambio en silver también reconstruye gold, y uno en gold reconstruye solo gold.
4. **raw**: baja Olist de Kaggle y lo carga en raw.
5. **silver**: crea las tablas silver.
6. **gold**: crea las tablas gold.
7. **verificar**: revisa todas las tablas con `ci/verify.py`.

En un pull request solo corren los dos primeros. En un merge corren las capas que cambiaron y siempre
`verificar`. El día 1 de cada mes, o con el botón Run workflow, corren raw, silver y gold en
secuencia, porque el sandbox de BigQuery borra las tablas a los 60 días.

![Qué hace el pipeline de datos](../../docs/pipeline.png)

## terraform.yml: la infraestructura

Se activa con cambios en `infra/`. Revisa el formato y valida; en el pull request muestra el plan, y
en `main` aplica los cambios.

## app.yml: la app

Se activa con cambios en `app/` o `models/`, en el pull request y en `main`. Corre `app/test_app.py`,
que carga los seis modelos, pide una prioridad a cada uno, revisa `evaluacion.json`, lee
`gold.tablero_pedidos` y abre cada página de la app sin servidor; falla si algo de eso se rompe. La
publicación la hace Streamlit Community Cloud, que vuelve a desplegar la app con cada push a `main`.

Los tres entran a Google Cloud con Workload Identity Federation: GitHub le pide a Google un permiso
temporal en cada corrida, así que no hay llaves de Google guardadas en ningún lado.
