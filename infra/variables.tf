variable "capas" {
  type        = map(string)
  description = "Capa del warehouse y su descripcion"
  default = {
    raw    = "datos como llegan"
    silver = "datos listos para usar"
    gold   = "tabla para el modelo"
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

