"""cluster default policy

Revision ID: 0009_cluster_default_policy
Revises: 0008_platform_policy_scope
Create Date: 2026-06-09 00:00:00
"""
from __future__ import annotations

from alembic import op


revision = "0009_cluster_default_policy"
down_revision = "0008_platform_policy_scope"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.get_bind().exec_driver_sql(
        """
        ALTER TABLE clusters
            ADD COLUMN IF NOT EXISTS default_policy_id TEXT;

        UPDATE clusters
        SET default_policy_id = 'policy.v1.kubernetes-governance'
        WHERE default_policy_id IS NULL;
        """
    )


def downgrade() -> None:
    op.get_bind().exec_driver_sql(
        """
        ALTER TABLE clusters
            DROP COLUMN IF EXISTS default_policy_id;
        """
    )
