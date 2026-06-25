from __future__ import annotations

import base64
import json
from dataclasses import dataclass
from typing import Any

import requests

from .config import settings

GOOGLE_MARKETPLACE_JWT_ISSUER = (
    "https://www.googleapis.com/robot/v1/metadata/x509/cloud-commerce-partner@system.gserviceaccount.com"
)
PROCUREMENT_API_BASE = "https://cloudcommerceprocurement.googleapis.com/v1"


class GoogleMarketplaceError(RuntimeError):
    pass


def decode_pubsub_message(message: dict[str, Any]) -> dict[str, Any]:
    data = message.get("data")
    if not data:
        raise GoogleMarketplaceError("Pub/Sub message data is missing")
    try:
        decoded = base64.b64decode(data).decode("utf-8")
        payload = json.loads(decoded)
    except Exception as exc:
        raise GoogleMarketplaceError("Pub/Sub message data is not valid JSON") from exc
    if not isinstance(payload, dict):
        raise GoogleMarketplaceError("Pub/Sub payload must be a JSON object")
    return payload


def verify_marketplace_jwt(token: str) -> dict[str, Any]:
    try:
        import jwt
    except ImportError as exc:
        raise GoogleMarketplaceError("PyJWT is required for Marketplace JWT verification") from exc

    header = jwt.get_unverified_header(token)
    kid = header.get("kid")
    if not kid:
        raise GoogleMarketplaceError("Marketplace JWT is missing kid")

    certs = requests.get(GOOGLE_MARKETPLACE_JWT_ISSUER, timeout=10)
    certs.raise_for_status()
    key = certs.json().get(kid)
    if not key:
        raise GoogleMarketplaceError("Marketplace JWT signing certificate was not found")

    return jwt.decode(
        token,
        key,
        algorithms=["RS256"],
        audience=settings.google_marketplace_jwt_audience,
        issuer=GOOGLE_MARKETPLACE_JWT_ISSUER,
    )


def marketplace_account_from_claims(claims: dict[str, Any]) -> dict[str, Any]:
    account_id = claims.get("sub")
    if not account_id:
        raise GoogleMarketplaceError("Marketplace JWT sub/account ID is missing")
    google = claims.get("google") or {}
    return {
        "marketplace_account_id": account_id,
        "google_user_identity": google.get("user_identity"),
        "google_roles": google.get("roles") or [],
        "orders": google.get("orders") or [],
        "raw_account": claims,
    }


@dataclass
class ProcurementResult:
    called: bool
    action: str
    ok: bool
    response: dict[str, Any] | None = None
    error: str | None = None


class PartnerProcurementClient:
    def __init__(self, provider_id: str | None = None) -> None:
        self.provider_id = provider_id or settings.google_marketplace_provider_id

    def _headers(self) -> dict[str, str]:
        try:
            import google.auth
            from google.auth.transport.requests import Request as GoogleAuthRequest
        except ImportError as exc:
            raise GoogleMarketplaceError("google-auth is required for Procurement API calls") from exc

        credentials, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"])
        credentials.refresh(GoogleAuthRequest())
        return {
            "Authorization": f"Bearer {credentials.token}",
            "Content-Type": "application/json",
        }

    def _post(self, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        url = f"{PROCUREMENT_API_BASE}/providers/{self.provider_id}/{path}"
        response = requests.post(url, headers=self._headers(), json=body or {}, timeout=20)
        response.raise_for_status()
        return response.json() if response.content else {}

    def _get(self, path: str) -> dict[str, Any]:
        url = f"{PROCUREMENT_API_BASE}/providers/{self.provider_id}/{path}"
        response = requests.get(url, headers=self._headers(), timeout=20)
        response.raise_for_status()
        return response.json()

    def approve_account(self, account_id: str) -> ProcurementResult:
        if not settings.google_marketplace_procurement_enabled:
            return ProcurementResult(called=False, action="approve_account", ok=True)
        try:
            response = self._post(f"accounts/{account_id}:approve", {"approvalName": "signup"})
            return ProcurementResult(called=True, action="approve_account", ok=True, response=response)
        except Exception as exc:
            return ProcurementResult(called=True, action="approve_account", ok=False, error=str(exc))

    def get_account(self, account_id: str) -> ProcurementResult:
        if not settings.google_marketplace_procurement_enabled:
            return ProcurementResult(called=False, action="get_account", ok=True)
        try:
            response = self._get(f"accounts/{account_id}")
            return ProcurementResult(called=True, action="get_account", ok=True, response=response)
        except Exception as exc:
            return ProcurementResult(called=True, action="get_account", ok=False, error=str(exc))

    def approve_entitlement(self, entitlement_id: str) -> ProcurementResult:
        if not settings.google_marketplace_procurement_enabled:
            return ProcurementResult(called=False, action="approve_entitlement", ok=True)
        try:
            response = self._post(f"entitlements/{entitlement_id}:approve")
            return ProcurementResult(called=True, action="approve_entitlement", ok=True, response=response)
        except Exception as exc:
            return ProcurementResult(called=True, action="approve_entitlement", ok=False, error=str(exc))

    def approve_plan_change(self, entitlement_id: str, pending_plan: str) -> ProcurementResult:
        if not settings.google_marketplace_procurement_enabled:
            return ProcurementResult(called=False, action="approve_plan_change", ok=True)
        try:
            response = self._post(
                f"entitlements/{entitlement_id}:approvePlanChange",
                {"pendingPlanName": pending_plan},
            )
            return ProcurementResult(called=True, action="approve_plan_change", ok=True, response=response)
        except Exception as exc:
            return ProcurementResult(called=True, action="approve_plan_change", ok=False, error=str(exc))

    def reject_entitlement(self, entitlement_id: str, reason: str) -> ProcurementResult:
        if not settings.google_marketplace_procurement_enabled:
            return ProcurementResult(called=False, action="reject_entitlement", ok=True)
        try:
            response = self._post(f"entitlements/{entitlement_id}:reject", {"reason": reason})
            return ProcurementResult(called=True, action="reject_entitlement", ok=True, response=response)
        except Exception as exc:
            return ProcurementResult(called=True, action="reject_entitlement", ok=False, error=str(exc))

    def get_entitlement(self, entitlement_id: str) -> ProcurementResult:
        if not settings.google_marketplace_procurement_enabled:
            return ProcurementResult(called=False, action="get_entitlement", ok=True)
        try:
            response = self._get(f"entitlements/{entitlement_id}")
            return ProcurementResult(called=True, action="get_entitlement", ok=True, response=response)
        except Exception as exc:
            return ProcurementResult(called=True, action="get_entitlement", ok=False, error=str(exc))
