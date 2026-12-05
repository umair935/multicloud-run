variable "project_id" {
  description = "GCP project to deploy into."
  type        = string
}

variable "region" {
  description = "Region for Cloud Run and Artifact Registry. asia-south1 (Mumbai) is closest to Pakistan."
  type        = string
  default     = "asia-south1"
}

variable "service_name" {
  description = "Name of the Cloud Run service."
  type        = string
  default     = "multicloud-run"
}

variable "github_repository" {
  description = "Repository allowed to deploy, as owner/name."
  type        = string
}

variable "initial_image" {
  description = "Image used on the first apply, before CI has pushed one. Later deploys come from CI."
  type        = string
  default     = "us-docker.pkg.dev/cloudrun/container/hello:latest"
}

variable "max_instances" {
  description = "Upper bound on instances, which also caps cost."
  type        = number
  default     = 3
}
