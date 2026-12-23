variable "capas" {
  type        = map(string)
  description = "Capa del warehouse y su descripcion"
  default = {
    raw    = "Bronze: los 9 CSV de Olist tal como llegan de Kaggle, todas las columnas como texto"
    silver = "Silver: las tablas de raw con sus tipos y nombres corregidos, listas para usar"
    gold   = "Gold: tablas para el modelo de riesgo de retraso en la entrega"
  }
}

variable "project_id" {
  type        = string
  default     = "portfolio-datasets-517504"
  description = "Portafolio de proyectos machine learning IA y datos"
}

variable "location" {
  type        = string
  default     = "US"
  description = "ubicacion de los datasets en big query"
}

