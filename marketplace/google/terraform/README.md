# SWGI Google Marketplace Terraform Module

This Terraform module deploys the SWGI customer-tenant Helm chart from Artifact
Registry.

Release 0.1.0 installs:

- Helm chart: `oci://us-docker.pkg.dev/axissystems-public/swgi/swgi`
- Chart version: `0.1.0`

The deploying principal must have Google IAM access to read the target GKE
cluster and Kubernetes RBAC permissions to install CRDs, ClusterRoles,
ClusterRoleBindings, Deployments, Services, ConfigMaps, Secrets, and the
`SwgiDeployment` custom resource.

