output "bucket_corpus" {
  description = "Bucket des documents de la politique."
  value       = google_storage_bucket.corpus.name
}

output "bucket_evaluation" {
  description = "Bucket des rapports d'évaluation."
  value       = google_storage_bucket.evaluation.name
}
