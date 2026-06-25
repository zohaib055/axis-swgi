"""google marketplace saas fulfillment

Revision ID: 0011_gmp_saas_fulfillment
Revises: 0010_gmp_saas_pivot
Create Date: 2026-06-17 00:30:00
"""
from __future__ import annotations

from alembic import op


revision = "0011_gmp_saas_fulfillment"
down_revision = "0010_gmp_saas_pivot"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.get_bind().exec_driver_sql(
        """
        CREATE TABLE IF NOT EXISTS google_marketplace_accounts (
            marketplace_account_id TEXT PRIMARY KEY,
            provider_id TEXT NOT NULL,
            product_service_name TEXT NOT NULL,
            org_id TEXT REFERENCES organizations(org_id),
            google_user_identity TEXT,
            google_roles JSONB NOT NULL DEFAULT '[]'::jsonb,
            state TEXT NOT NULL DEFAULT 'ACCOUNT_ACTIVE',
            approval_state TEXT NOT NULL DEFAULT 'pending',
            raw_account JSONB NOT NULL DEFAULT '{}'::jsonb,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            approved_at TIMESTAMPTZ
        );

        CREATE INDEX IF NOT EXISTS idx_google_marketplace_accounts_org
            ON google_marketplace_accounts(org_id);
        CREATE INDEX IF NOT EXISTS idx_google_marketplace_accounts_provider
            ON google_marketplace_accounts(provider_id, product_service_name);

        CREATE TABLE IF NOT EXISTS google_marketplace_entitlements (
            entitlement_id TEXT PRIMARY KEY,
            marketplace_account_id TEXT,
            org_id TEXT REFERENCES organizations(org_id),
            provider_id TEXT NOT NULL,
            product_service_name TEXT NOT NULL,
            plan TEXT,
            pending_plan TEXT,
            state TEXT NOT NULL DEFAULT 'pending',
            usage_reporting_id TEXT,
            authority_domain_id TEXT,
            offer TEXT,
            last_event_id TEXT,
            raw_entitlement JSONB NOT NULL DEFAULT '{}'::jsonb,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            activated_at TIMESTAMPTZ,
            cancelled_at TIMESTAMPTZ
        );

        CREATE INDEX IF NOT EXISTS idx_google_marketplace_entitlements_account
            ON google_marketplace_entitlements(marketplace_account_id);
        CREATE INDEX IF NOT EXISTS idx_google_marketplace_entitlements_org
            ON google_marketplace_entitlements(org_id);
        CREATE INDEX IF NOT EXISTS idx_google_marketplace_entitlements_state
            ON google_marketplace_entitlements(state);

        CREATE TABLE IF NOT EXISTS google_marketplace_events (
            event_id TEXT PRIMARY KEY,
            event_type TEXT NOT NULL,
            provider_id TEXT,
            marketplace_account_id TEXT,
            entitlement_id TEXT,
            payload JSONB NOT NULL,
            status TEXT NOT NULL DEFAULT 'processed',
            last_error TEXT,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            processed_at TIMESTAMPTZ
        );

        CREATE INDEX IF NOT EXISTS idx_google_marketplace_events_type
            ON google_marketplace_events(event_type, created_at);
        CREATE INDEX IF NOT EXISTS idx_google_marketplace_events_entitlement
            ON google_marketplace_events(entitlement_id);
        """
    )


def downgrade() -> None:
    op.get_bind().exec_driver_sql(
        """
        DROP INDEX IF EXISTS idx_google_marketplace_events_entitlement;
        DROP INDEX IF EXISTS idx_google_marketplace_events_type;
        DROP TABLE IF EXISTS google_marketplace_events;
        DROP INDEX IF EXISTS idx_google_marketplace_entitlements_state;
        DROP INDEX IF EXISTS idx_google_marketplace_entitlements_org;
        DROP INDEX IF EXISTS idx_google_marketplace_entitlements_account;
        DROP TABLE IF EXISTS google_marketplace_entitlements;
        DROP INDEX IF EXISTS idx_google_marketplace_accounts_provider;
        DROP INDEX IF EXISTS idx_google_marketplace_accounts_org;
        DROP TABLE IF EXISTS google_marketplace_accounts;
        """
    )
