# Chaque push sur main lance cloudbuild.yaml.
# L'application GitHub « Google Cloud Build » s'autorise une fois sur le dépôt, à la main.

# Identité des builds : journaux, images et déploiement des deux services, rien d'autre.
resource "google_service_account" "build" {
  account_id   = "connaissances-build"
  display_name = "Tests et déploiement de la base de connaissances (Cloud Build)"
}

resource "google_project_iam_member" "build_journalise" {
  project = var.project_id
  role    = "roles/logging.logWriter"
  member  = google_service_account.build.member
}

resource "google_artifact_registry_repository_iam_member" "build_pousse_images" {
  repository = google_artifact_registry_repository.images.name
  location   = google_artifact_registry_repository.images.location
  role       = "roles/artifactregistry.writer"
  member     = google_service_account.build.member
}

resource "google_cloud_run_v2_service_iam_member" "build_deploie_ingestion" {
  name     = google_cloud_run_v2_service.ingestion.name
  location = google_cloud_run_v2_service.ingestion.location
  role     = "roles/run.developer"
  member   = google_service_account.build.member
}

# Le service tourne avec le compte de l'ingestion : il faut le droit de le lui attribuer.
resource "google_service_account_iam_member" "build_utilise_compte_ingestion" {
  service_account_id = google_service_account.ingestion.name
  role               = "roles/iam.serviceAccountUser"
  member             = google_service_account.build.member
}

resource "google_cloud_run_v2_service_iam_member" "build_deploie_serveur" {
  name     = google_cloud_run_v2_service.serveur.name
  location = google_cloud_run_v2_service.serveur.location
  role     = "roles/run.developer"
  member   = google_service_account.build.member
}

resource "google_service_account_iam_member" "build_utilise_compte_serveur" {
  service_account_id = google_service_account.serveur.name
  role               = "roles/iam.serviceAccountUser"
  member             = google_service_account.build.member
}

resource "google_cloudbuild_trigger" "tests" {
  name            = "bazar-connaissances"
  location        = "global"
  description     = "Push sur main : style, tests, image et déploiement."
  filename        = "cloudbuild.yaml"
  service_account = google_service_account.build.id

  github {
    owner = "khaledham10"
    name  = "bazar-connaissances"
    push {
      branch = "^main$"
    }
  }

  depends_on = [google_project_iam_member.build_journalise]
}
