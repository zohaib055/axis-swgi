"""platform policy scope

Revision ID: 0008_platform_policy_scope
Revises: 0007_policy_management
Create Date: 2026-06-09 00:00:00
"""
from __future__ import annotations

from alembic import op


revision = "0008_platform_policy_scope"
down_revision = "0007_policy_management"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.get_bind().exec_driver_sql(
        """
        INSERT INTO organizations (org_id, display_name, status, plan_code)
        VALUES ('platform-default', 'Platform Default Policies', 'active', 'enterprise')
        ON CONFLICT (org_id) DO NOTHING;

        UPDATE policies
        SET org_id = 'platform-default',
            policy_type = 'platform',
            editable = FALSE,
            updated_at = NOW()
        WHERE policy_id = 'policy.v1.kubernetes-governance';
        """
    )


def downgrade() -> None:
    op.get_bind().exec_driver_sql(
        """
        UPDATE policies
        SET org_id = 'platform-default',
            policy_type = 'platform',
            editable = FALSE,
            updated_at = NOW()
        WHERE policy_id = 'policy.v1.kubernetes-governance';
        """
    )
