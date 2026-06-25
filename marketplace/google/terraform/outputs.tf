output "helm_chart" {
  description = "Helm chart deployed by this module."
  value       = "${var.chart_repository}/${var.chart_name}"
}

output "helm_chart_version" {
  description = "Helm chart version deployed by this module."
  value       = var.chart_version
}

output "namespace" {
  description = "Namespace where SWGI is installed."
  value       = kubernetes_namespace.swgi.metadata[0].name
}

