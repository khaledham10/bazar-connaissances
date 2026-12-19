# Service de recherche, appelé par les agents en MCP.

resource "google_service_account" "serveur" {
  account_id   = "connaissances-serveur"
  display_name = "Recherche dans la base de connaissances (Cloud Run)"
}

resource "google_project_iam_member" "serveur_utilise_gemini" {
  project = var.project_id
  role    = "roles/aiplatform.user"
  member  = google_service_account.serveur.member
}

resource "google_secret_manager_secret_iam_member" "serveur_lit_qdrant" {
  secret_id = google_secret_manager_secret.qdrant.id
  role      = "roles/secretmanager.secretAccessor"
  member    = google_service_account.serveur.member
}

resource "google_cloud_run_v2_service" "serveur" {
  name                = "connaissances-serveur"
  location            = var.region
  deletion_protection = false

  template {
    service_account = google_service_account.serveur.email
    timeout         = "60s"

    scaling {
      min_instance_count = 0
      max_instance_count = 3
    }

    containers {
      # Image d'exemple, à la création seulement : Cloud Build déploiera les vraies.
      image = "us-docker.pkg.dev/cloudrun/container/hello"

      resources {
        limits = {
          cpu    = "1"
          memory = "1Gi"
        }
      }

      env {
        name  = "PROJET_GCP"
        value = var.project_id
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

  depends_on = [google_secret_manager_secret_iam_member.serveur_lit_qdrant]
}

resource "google_cloud_run_v2_service_iam_member" "operateur_appelle_serveur" {
  name     = google_cloud_run_v2_service.serveur.name
  location = google_cloud_run_v2_service.serveur.location
  role     = "roles/run.invoker"
  member   = "user:${data.google_client_openid_userinfo.operateur.email}"
}

# Compte créé par le dépôt bazar-agent.
data "google_service_account" "agent" {
  account_id = "agent-reclamation"
}

resource "google_cloud_run_v2_service_iam_member" "agent_appelle_serveur" {
  name     = google_cloud_run_v2_service.serveur.name
  location = google_cloud_run_v2_service.serveur.location
  role     = "roles/run.invoker"
  member   = data.google_service_account.agent.member
}
