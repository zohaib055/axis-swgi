from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class GoogleMarketplaceActivationRequest(BaseModel):
    marketplace_token: str | None = None
    org_id: str | None = None
    authority_domain_id: str | None = None


class GoogleMarketplaceActivationResponse(BaseModel):
    status: str
    product_service_name: str
    marketplace_account_id: str | None = None
    org_id: str | None = None
    approval_state: str | None = None
    activation_url: str
    procurement_account_approved: bool = False
    procurement_error: str | None = None
    deployment_assets: list[str] = Field(default_factory=list)


class GoogleMarketplaceAccountResponse(BaseModel):
    marketplace_account_id: str
    provider_id: str
    product_service_name: str
    org_id: str | None = None
    google_user_identity: str | None = None
    google_roles: list[str]
    state: str
    approval_state: str
    raw_account: dict[str, Any]
    created_at: datetime
    updated_at: datetime
    approved_at: datetime | None = None


class GoogleMarketplaceEntitlementResponse(BaseModel):
    entitlement_id: str
    marketplace_account_id: str | None = None
    org_id: str | None = None
    provider_id: str
    product_service_name: str
    plan: str | None = None
    pending_plan: str | None = None
    state: str
    authority_state: str = "PILOT_VALIDATION"
    usage_reporting_id: str | None = None
    authority_domain_id: str | None = None
    offer: str | None = None
    last_event_id: str | None = None
    raw_entitlement: dict[str, Any]
    created_at: datetime
    updated_at: datetime
    activated_at: datetime | None = None
    cancelled_at: datetime | None = None
    authority_state_updated_at: datetime | None = None
    pilot_expires_at: datetime | None = None


class GoogleMarketplacePubSubPushRequest(BaseModel):
    message: dict[str, Any]
    subscription: str | None = None


class GoogleMarketplacePubSubResponse(BaseModel):
    status: str
    event_id: str
    event_type: str
    account_id: str | None = None
    entitlement_id: str | None = None
    procurement_action: str | None = None
    procurement_error: str | None = None
