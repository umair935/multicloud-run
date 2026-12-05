variable "subscription_id" {
  description = "Azure subscription to deploy into."
  type        = string
}

variable "location" {
  description = "Azure region. Central India or UAE North are closest to Pakistan."
  type        = string
  default     = "centralindia"
}

variable "name" {
  description = "Base name for resources (lowercase letters, digits and hyphens)."
  type        = string
  default     = "multicloud-run"

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,22}[a-z0-9]$", var.name))
    error_message = "Use 3-24 lowercase letters, digits or hyphens, starting with a letter."
  }
}

variable "registry_name" {
  description = "Globally unique Azure Container Registry name (5-50 letters and digits)."
  type        = string

  validation {
    condition     = can(regex("^[a-zA-Z0-9]{5,50}$", var.registry_name))
    error_message = "Registry names are 5-50 letters and digits."
  }
}

variable "github_repository" {
  description = "Repository allowed to deploy, as owner/name."
  type        = string
}

variable "initial_image" {
  description = "Public image used on the first apply, before CI has pushed one."
  type        = string
  default     = "us-docker.pkg.dev/cloudrun/container/hello:latest"
}

variable "max_replicas" {
  description = "Upper bound on replicas, which also caps cost."
  type        = number
  default     = 3
}
