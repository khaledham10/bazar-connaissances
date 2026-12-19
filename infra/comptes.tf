# Identité de la pipeline d'ingestion. Elle n'a que les droits donnés ici.
resource "google_service_account" "ingestion" {
  account_id   = "connaissances-ingestion"
  display_name = "Ingestion de la base de connaissances (Cloud Run)"
}

# Lire seulement : un bug de la pipeline ne peut pas abîmer le corpus.
resource "google_storage_bucket_iam_member" "ingestion_lit_corpus" {
  bucket = google_storage_bucket.corpus.name
  role   = "roles/storage.objectViewer"
  member = google_service_account.ingestion.member
}

# Ajouter seulement : un rapport déjà écrit ne peut être ni modifié ni supprimé.
resource "google_storage_bucket_iam_member" "ingestion_ajoute_rapports" {
  bucket = google_storage_bucket.evaluation.name
  role   = "roles/storage.objectCreator"
  member = google_service_account.ingestion.member
}
