terraform {
  required_version = ">= 1.5.0"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = ">= 5.0.0"
    }
    helm = {
      source  = "hashicorp/helm"
      version = ">= 2.12.0"
    }
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = ">= 2.25.0"
    }
  }
}

data "google_client_config" "current" {}

provider "google" {
  project = var.project_id
  region  = var.cluster_location
}

data "google_container_cluster" "target" {
  project  = var.project_id
  name     = var.cluster_name
  location = var.cluster_location
}

provider "helm" {
  kubernetes {
    host                   = "https://${data.google_container_cluster.target.endpoint}"
    token                  = data.google_client_config.current.access_token
    cluster_ca_certificate = base64decode(data.google_container_cluster.target.master_auth[0].cluster_ca_certificate)
  }
}

provider "kubernetes" {
  host                   = "https://${data.google_container_cluster.target.endpoint}"
  token                  = data.google_client_config.current.access_token
  cluster_ca_certificate = base64decode(data.google_container_cluster.target.master_auth[0].cluster_ca_certificate)
}

resource "kubernetes_namespace" "swgi" {
  metadata {
    name = var.namespace
  }
}

resource "helm_release" "swgi" {
  name       = var.release_name
  namespace  = kubernetes_namespace.swgi.metadata[0].name
  repository = var.chart_repository
  chart      = var.chart_name
  version    = var.chart_version

  set {
    name  = "commandCenter.url"
    value = var.command_center_url
  }

  set {
    name  = "commandCenter.orgId"
    value = var.org_id
  }

  set {
    name  = "commandCenter.clusterId"
    value = var.cluster_id
  }

  set_sensitive {
    name  = "commandCenter.operatorToken"
    value = var.operator_token
  }

  set_sensitive {
    name  = "commandCenter.publicSigningKeyPem"
    value = var.public_signing_key_pem
  }

  set_sensitive {
    name  = "runtime.adminApiToken"
    value = var.admin_api_token
  }

  set_sensitive {
    name  = "runtime.viewerApiToken"
    value = var.viewer_api_token
  }

  set_sensitive {
    name  = "runtime.signingKey"
    value = var.signing_key_pem
  }

  set {
    name  = "operator.image.repository"
    value = var.operator_image_repo
  }

  set {
    name  = "operator.image.tag"
    value = var.operator_image_tag
  }

  set {
    name  = "enforcement.image.repository"
    value = var.enforcement_image_repo
  }

  set {
    name  = "enforcement.image.tag"
    value = var.enforcement_image_tag
  }
}
