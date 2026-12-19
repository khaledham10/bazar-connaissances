# Documents de la politique, lus par la pipeline d'ingestion.
resource "google_storage_bucket" "corpus" {
  name     = "${var.project_id}-connaissances-corpus"
  location = var.region

  # Privé : les droits se donnent sur le bucket entier, jamais au public.
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"

  # Un document écrasé ou supprimé par erreur se récupère.
  versioning {
    enabled = true
  }
}

# Rapports d'évaluation de l'index.
resource "google_storage_bucket" "evaluation" {
  name     = "${var.project_id}-connaissances-evaluation"
  location = var.region

  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
}
