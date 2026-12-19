# Compte Google qui lance `terraform apply` : seul autorisé à appeler le service.
data "google_client_openid_userinfo" "operateur" {}

# Images Docker de l'ingestion, étiquetées par commit.
resource "google_artifact_registry_repository" "images" {
  repository_id = "bazar-connaissances"
  location      = var.region
  format        = "DOCKER"
  description   = "Images de la base de connaissances, étiquetées par commit."
}

# Gemini calcule les vecteurs.
resource "google_project_iam_member" "ingestion_utilise_gemini" {
  project = var.project_id
  role    = "roles/aiplatform.user"
  member  = google_service_account.ingestion.member
}

resource "google_cloud_run_v2_service" "ingestion" {
  name                = "connaissances-ingestion"
  location            = var.region
  deletion_protection = false

  template {
    service_account                  = google_service_account.ingestion.email
    timeout                          = "1800s"
    max_instance_request_concurrency = 1

    # Zéro instance au repos ; une seule au plus, pour viser une ingestion à la fois.
    scaling {
      min_instance_count = 0
      max_instance_count = 1
    }

    containers {
      # Image d'exemple, à la création seulement : Cloud Build déploiera les vraies.
      image = "us-docker.pkg.dev/cloudrun/container/hello"

      # Docling charge des modèles pour lire les PDF : mémoire à ajuster après mesure.
      resources {
        limits = {
          cpu    = "2"
          memory = "4Gi"
        }
      }

      env {
        name  = "PROJET_GCP"
        value = var.project_id
      }
      env {
        name  = "BUCKET_CORPUS"
        value = google_storage_bucket.corpus.name
      }
      env {
        name  = "BUCKET_EVALUATION"
        value = google_storage_bucket.evaluation.name
      }
      env {
        name  = "QDRANT_URL"
        value = var.qdrant_url
      }
      env {
        name = "QDRANT_API_KEY"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.qdrant.secret_id
            version = "latest"
          }
        }
      }
    }
  }

  # Posés par `gcloud run deploy` : Terraform ne doit pas les remettre en arrière.
  lifecycle {
    ignore_changes = [
      template[0].containers[0].image,
      client,
      client_version,
      scaling,
    ]
  }

  # Sans ce droit, le service ne peut pas lire la clé et refuse de démarrer.
  depends_on = [google_secret_manager_secret_iam_member.ingestion_lit_qdrant]
}

resource "google_cloud_run_v2_service_iam_member" "operateur_appelle_ingestion" {
  name     = google_cloud_run_v2_service.ingestion.name
  location = google_cloud_run_v2_service.ingestion.location
  role     = "roles/run.invoker"
  member   = "user:${data.google_client_openid_userinfo.operateur.email}"
}
