"""policy management

Revision ID: 0007_policy_management
Revises: 0006_partner_launch_integrations
Create Date: 2026-06-09 00:00:00
"""
from __future__ import annotations

from alembic import op


revision = "0007_policy_management"
down_revision = "0006_partner_launch_integrations"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.get_bind().exec_driver_sql(
        """
        INSERT INTO organizations (org_id, display_name, status, plan_code)
        VALUES ('platform-default', 'Platform Default Policies', 'active', 'enterprise')
        ON CONFLICT (org_id) DO NOTHING;

        ALTER TABLE policies
            ADD COLUMN IF NOT EXISTS display_name TEXT,
            ADD COLUMN IF NOT EXISTS description TEXT,
            ADD COLUMN IF NOT EXISTS policy_type TEXT NOT NULL DEFAULT 'tenant',
            ADD COLUMN IF NOT EXISTS editable BOOLEAN NOT NULL DEFAULT TRUE,
            ADD COLUMN IF NOT EXISTS rules JSONB NOT NULL DEFAULT '{}'::jsonb,
            ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW();

        UPDATE policies
        SET
            display_name = COALESCE(display_name, policy_id),
            description = COALESCE(description, 'Discovered from governed execution activity.'),
            policy_type = COALESCE(policy_type, 'tenant'),
            editable = COALESCE(editable, TRUE),
            rules = COALESCE(rules, '{}'::jsonb),
            updated_at = COALESCE(updated_at, created_at, NOW());

        INSERT INTO policies (
            policy_id,
            org_id,
            display_name,
            description,
            version,
            active,
            policy_type,
            editable,
            rules
        )
        VALUES (
            'policy.v1.kubernetes-governance',
            'platform-default',
            'Kubernetes Governance Baseline',
            'Default SWGI policy template for Kubernetes governed execution, metadata-only receipts, and operator-enforced changes.',
            '1.0',
            TRUE,
            'platform',
            FALSE,
            '{"actions":["kubernetes.apply"],"decisions":["ALLOW","DENY","MODIFY"],"enforcement_mode":"receipt_required","receipt_integrity":"HIGH"}'::jsonb
        )
        ON CONFLICT (policy_id) DO UPDATE SET
            org_id = EXCLUDED.org_id,
            display_name = EXCLUDED.display_name,
            description = EXCLUDED.description,
            version = EXCLUDED.version,
            active = EXCLUDED.active,
            policy_type = EXCLUDED.policy_type,
            editable = EXCLUDED.editable,
            rules = EXCLUDED.rules,
            updated_at = NOW();
        """
    )


def downgrade() -> None:
    op.get_bind().exec_driver_sql(
        """
        DELETE FROM policies WHERE policy_id = 'policy.v1.kubernetes-governance' AND org_id = 'platform-default';
        ALTER TABLE policies
            DROP COLUMN IF EXISTS updated_at,
            DROP COLUMN IF EXISTS rules,
            DROP COLUMN IF EXISTS editable,
            DROP COLUMN IF EXISTS policy_type,
            DROP COLUMN IF EXISTS description,
            DROP COLUMN IF EXISTS display_name;
        DELETE FROM organizations WHERE org_id = 'platform-default';
        """
    )
