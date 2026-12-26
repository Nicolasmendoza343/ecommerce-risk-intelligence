# infra

Terraform para lo que el proyecto necesita en Google Cloud.

## Dónde encaja

```
infra/ ──▶ datasets raw, silver y gold en BigQuery ──▶ el pipeline de datos llena sus tablas
```

Es la base de todo lo demás: sin los datasets, el pipeline de datos no tiene dónde escribir.

## La idea

La infraestructura se describe en código, igual que el resto del proyecto. Terraform crea los
contenedores, que son los tres datasets, y el pipeline de datos crea lo que va adentro, que son las
tablas. Así cada herramienta hace lo suyo: si mañana hay que recrear el proyecto en otra cuenta, basta
con aplicar Terraform y correr el pipeline.

## Qué hay en cada archivo

- `main.tf` crea un dataset por capa (`ecommerce_risk_intelligence_raw`, `_silver` y `_gold`) con su
  descripción y sus etiquetas. Usamos el sandbox gratis de BigQuery, que borra las tablas a los 60
  días, así que los datasets declaran ese vencimiento; si no, cada plan querría quitarlo.
- `app.tf` crea la cuenta de servicio `streamlit-app`, la identidad con la que la app pública lee
  BigQuery. Solo puede leer el dataset gold y correr consultas; no ve raw ni silver ni puede escribir.
  Su llave no la crea Terraform: se crea una vez y se guarda en los Secrets de Streamlit Cloud.
- `variables.tf` tiene el proyecto, la ubicación y las capas con su descripción.
- `versions.tf` fija la versión del provider de Google y dice que el estado de Terraform se guarda en
  HCP Terraform, no en este repositorio.
- `.terraform.lock.hcl` fija las versiones exactas de los providers.

## Cómo se aplica

Nadie corre `terraform apply` desde su computador. El workflow `terraform.yml` revisa el formato,
valida y muestra el plan en cada pull request que toque esta carpeta, y aplica cuando el cambio llega
a `main`. GitHub entra a Google Cloud con Workload Identity Federation, sin llaves guardadas.
