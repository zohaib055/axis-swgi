"""marketplace public pricing

Revision ID: 0012_gmp_public_pricing
Revises: 0011_gmp_saas_fulfillment
Create Date: 2026-06-21 10:15:00
"""
from __future__ import annotations

from alembic import op


revision = "0012_gmp_public_pricing"
down_revision = "0011_gmp_saas_fulfillment"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.get_bind().exec_driver_sql(
        """
        ALTER TABLE google_marketplace_entitlements
            ADD COLUMN IF NOT EXISTS authority_state TEXT NOT NULL DEFAULT 'PILOT_VALIDATION',
            ADD COLUMN IF NOT EXISTS authority_state_updated_at TIMESTAMPTZ,
            ADD COLUMN IF NOT EXISTS pilot_expires_at TIMESTAMPTZ;

        UPDATE control_plane_settings
        SET setting_value = jsonb_set(
            setting_value,
            '{google_cloud_marketplace}',
            '{
              "enabled": false,
              "product_mode": "integrated_saas",
              "saas_service_name": "axis-swgi-saas.endpoints.axissystems-public.cloud.goog",
              "activation_url": "https://swgi-command-center-514380078124.us-central1.run.app/marketplace/google/activate",
              "kubernetes_service_name": "axis-swgi-k8s.endpoints.axissystems-public.cloud.goog",
              "kubernetes_listing_status": "parked_deployment_asset",
              "billing_owner": "axis_control_plane",
              "public_plan": {
                "plan_id": "annual_platform_subscription",
                "display_name": "Annual Platform Subscription",
                "pricing_model": "flat_fee_with_usage",
                "monthly_price_usd": 100000,
                "one_year_monthly_price_usd": 90000,
                "two_year_monthly_price_usd": 90000,
                "three_year_monthly_price_usd": 90000
              },
              "public_usage_metric": {
                "metric_id": "trust_receipts",
                "display_name": "Trust Receipts",
                "reporting_unit": "count",
                "google_display_unit": "API Request",
                "integer_reporting": true,
                "price_per_1000_api_requests_usd": 0.10,
                "price_per_trust_receipt_usd": 0.00010,
                "definition": "1 governed allow/deny action = 1 Trust Receipt = 1 billable event",
                "included_in_base_subscription": false
              },
              "private_offer_components": {
                "authority_domain_license": {
                  "public_plan": false,
                  "commercial_model": "one_time_upfront_or_prepaid",
                  "rule": "Pilot validates authority. Private Offer grants authority."
                }
              },
              "pilot": {
                "display_name": "Authority Validation Deployment",
                "price_usd": 50000,
                "duration_days": 30,
                "unlocks_production_authority_domain": false
              },
              "authority_states": [
                "PILOT_VALIDATION",
                "APPROVED_FOR_AUTHORITY_DOMAIN",
                "ACTIVE_PRODUCTION_DOMAIN",
                "EXPIRED",
                "DENIED"
              ],
              "deployment_assets": ["terraform", "helm", "artifact_registry"],
              "usage_metrics": ["trust_receipts"],
              "reporting_mode": "saas_fulfillment"
            }'::jsonb,
            true
        )
        WHERE setting_key = 'marketplace';
        """
    )


def downgrade() -> None:
    op.get_bind().exec_driver_sql(
        """
        ALTER TABLE google_marketplace_entitlements
            DROP COLUMN IF EXISTS pilot_expires_at,
            DROP COLUMN IF EXISTS authority_state_updated_at,
            DROP COLUMN IF EXISTS authority_state;
        """
    )
