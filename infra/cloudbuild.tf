# Chaque push sur main lance cloudbuild.yaml.
# L'application GitHub « Google Cloud Build » s'autorise une fois sur le dépôt, à la main.

# Identité des builds : elle ne peut qu'écrire ses journaux.
resource "google_service_account" "build" {
  account_id   = "connaissances-build"
  display_name = "Tests de la base de connaissances (Cloud Build)"
}

resource "google_project_iam_member" "build_journalise" {
  project = var.project_id
  role    = "roles/logging.logWriter"
  member  = google_service_account.build.member
}

resource "google_cloudbuild_trigger" "tests" {
  name            = "bazar-connaissances"
  location        = "global"
  description     = "Push sur main : style et tests."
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
