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

# Parmi les comptes de ce projet Terraform, seule l'ingestion peut lire cette clé.
resource "google_secret_manager_secret_iam_member" "ingestion_lit_qdrant" {
  secret_id = google_secret_manager_secret.qdrant.id
  role      = "roles/secretmanager.secretAccessor"
  member    = google_service_account.ingestion.member
}
