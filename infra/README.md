# infra

Terraform para lo que el proyecto necesita en Google Cloud: los tres datasets de BigQuery, uno por
capa (raw, silver y gold), con sus descripciones y etiquetas.

Usamos el sandbox gratis de BigQuery, que borra las tablas a los 60 días. Por eso los datasets
declaran ese vencimiento, y el pipeline de datos vuelve a cargar todo el día 1 de cada mes.

El estado de Terraform se guarda en HCP Terraform, no en este repositorio.

## Cómo se aplica

Nadie corre `terraform apply` desde su computador. El workflow `terraform.yml` revisa el formato,
valida y muestra el plan en cada pull request que toque esta carpeta, y aplica cuando el cambio llega
a `main`. GitHub entra a Google Cloud con Workload Identity Federation, sin llaves guardadas.
