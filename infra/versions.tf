terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 8.0"
    }
  }

  cloud {
    organization = "nicolas3434-portfolio"
    workspaces {
      name = "ecommerce-risk-intelligence"
    }
  }
}
