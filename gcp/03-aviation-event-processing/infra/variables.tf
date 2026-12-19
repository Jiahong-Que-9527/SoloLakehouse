# Inputs for the G03 event-processing delivery.

variable "project_id" {
  description = "GCP project id for the G03 test delivery (same single-purpose test project as G01/G02)."
  type        = string
}

variable "region" {
  description = "Region for all regional resources (dataset, registry, job)."
  type        = string
  default     = "europe-west3"
}

variable "image" {
  description = "Container image reference for the Cloud Run consumer job; set by the deploy workflow."
  type        = string
}

variable "owner_email" {
  description = "Email address that receives the alert notifications. Required, no default. CI passes the GCP_OWNER_EMAIL secret as TF_VAR_owner_email."
  type        = string

  validation {
    condition     = can(regex("^[^@[:space:]]+@[^@[:space:]]+\\.[^@[:space:]]+$", var.owner_email))
    error_message = "owner_email must be a valid email address. Set the GCP_OWNER_EMAIL repository secret, or TF_VAR_owner_email locally."
  }
}
