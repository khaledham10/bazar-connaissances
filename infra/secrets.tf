# Le coffre seulement : la clé est ajoutée à la main, car l'état Terraform la garderait en clair.
resource "google_secret_manager_secret" "qdrant" {
  secret_id = "qdrant-api-key"

  replication {
    user_managed {
      replicas {
        location = var.region
      }
    }
  }
}

# L'ingestion lit cette clé pour écrire l'index ; le serveur aussi, pour chercher (serveur.tf).
resource "google_secret_manager_secret_iam_member" "ingestion_lit_qdrant" {
  secret_id = google_secret_manager_secret.qdrant.id
  role      = "roles/secretmanager.secretAccessor"
  member    = google_service_account.ingestion.member
}
