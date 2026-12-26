# workflows

Los dos pipelines del proyecto. Siguen la misma regla: en un pull request solo revisan, y cuando el
cambio llega a `main` hacen el trabajo.

## pipeline.yml: los datos

Se activa con cambios en `src/`, `sql/`, `ci/` o `requirements.txt`.

- En el pull request compila el código y le pide a BigQuery que valide los SQL sin crear nada.
- En `main`, el día 1 de cada mes o con el botón Run workflow, además carga raw, crea silver y gold y
  lo verifica todo con `ci/verify.py`.

![Qué hace el pipeline de datos](../../docs/pipeline.png)

## terraform.yml: la infraestructura

Se activa con cambios en `infra/`. En el pull request revisa el formato, valida y muestra el plan.
En `main` aplica los cambios.

Los dos entran a Google Cloud con Workload Identity Federation, así que en GitHub no hay llaves de
Google guardadas.
