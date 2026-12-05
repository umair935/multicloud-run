output "url" {
  description = "Public URL of the service."
  value       = google_cloud_run_v2_service.app.uri
}

output "image_repository" {
  description = "Push images here. Set as the GCP_IMAGE_REPOSITORY repository variable."
  value       = "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.images.repository_id}/app"
}

output "workload_identity_provider" {
  description = "Set as the GCP_WORKLOAD_IDENTITY_PROVIDER repository variable."
  value       = google_iam_workload_identity_pool_provider.github.name
}

output "deploy_service_account" {
  description = "Set as the GCP_DEPLOY_SERVICE_ACCOUNT repository variable."
  value       = google_service_account.deploy.email
}
