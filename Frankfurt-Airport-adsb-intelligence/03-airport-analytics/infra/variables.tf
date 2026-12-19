# Inputs for the Frankfurt Airport 03 cloud delivery.

variable "project_id" {
  description = "GCP project id for the Frankfurt Airport 03 delivery (shared test project)."
  type        = string
}

variable "region" {
  description = "Region for all regional resources; ADR-004 spike confirmed europe-west3."
  type        = string
  default     = "europe-west3"
}

variable "billing_account" {
  description = "Billing account id for the budget alert. Required, no default. CI passes the GCP_BILLING_ACCOUNT secret as TF_VAR_billing_account."
  type        = string

  validation {
    condition     = can(regex("^[0-9A-F]{6}-[0-9A-F]{6}-[0-9A-F]{6}$", var.billing_account))
    error_message = "billing_account must look like XXXXXX-XXXXXX-XXXXXX. Set the GCP_BILLING_ACCOUNT repository secret, or TF_VAR_billing_account locally."
  }
}

variable "monthly_budget_eur" {
  description = "Monthly budget alert amount in EUR; alerts are informational, they do not stop spend."
  type        = number
  default     = 50
}
