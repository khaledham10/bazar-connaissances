variable "project_id" {
  description = "Projet Google Cloud, commun à tous les dépôts Bazar Atlas."
  type        = string
  default     = "metal-calculus-508111-p8"
}

variable "region" {
  description = "Région des ressources."
  type        = string
  default     = "europe-west1"
}
