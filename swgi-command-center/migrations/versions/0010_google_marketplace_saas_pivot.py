"""google marketplace saas pivot

Revision ID: 0010_gmp_saas_pivot
Revises: 0009_cluster_default_policy
Create Date: 2026-06-17 00:00:00
"""
from __future__ import annotations

from alembic import op


revision = "0010_gmp_saas_pivot"
down_revision = "0009_cluster_default_policy"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.get_bind().exec_driver_sql(
        """
        INSERT INTO control_plane_settings (setting_key, setting_value)
        VALUES (
            'marketplace',
            '{
              "google_cloud_marketplace": {
                "enabled": false,
                "product_mode": "integrated_saas",
                "saas_service_name": "axis-swgi-saas.endpoints.axissystems-public.cloud.goog",
                "activation_url": "https://axissystems.io/marketplace/google/activate",
                "kubernetes_service_name": "axis-swgi-k8s.endpoints.axissystems-public.cloud.goog",
                "kubernetes_listing_status": "parked_deployment_asset",
                "billing_owner": "axis_control_plane",
                "deployment_assets": ["terraform", "helm", "artifact_registry"],
                "usage_metrics": [
                  "trust_receipts",
                  "governance_actions",
                  "authorized_executions",
                  "policy_decisions",
                  "swgi_governance_credits"
                ],
                "reporting_mode": "saas_fulfillment"
              }
            }'::jsonb
        )
        ON CONFLICT (setting_key) DO UPDATE
        SET setting_value = EXCLUDED.setting_value;
        """
    )


def downgrade() -> None:
    op.get_bind().exec_driver_sql(
        """
        UPDATE control_plane_settings
        SET setting_value = '{
          "google_cloud_marketplace": {
            "enabled": false,
            "service_name": "",
            "metric_name": "swgi_governed_execution",
            "reporting_mode": "external_reporter"
          }
        }'::jsonb
        WHERE setting_key = 'marketplace';
        """
    )
