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

variable "qdrant_url" {
  description = "Adresse du cluster Qdrant Cloud. Elle n'est pas secrète, contrairement à la clé."
  type        = string
  default     = "https://1e852b25-f21a-469a-b5fd-0f6c3ceb7e29.europe-west3-0.gcp.cloud.qdrant.io"
}
