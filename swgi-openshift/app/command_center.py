from __future__ import annotations

import logging
from typing import Any

import requests

from .config import settings
from .models import AuthorizeRequest


logger = logging.getLogger(__name__)


def enabled() -> bool:
    return bool(settings.command_center_url and settings.operator_token and settings.cluster_id)


def submit_intent(req: AuthorizeRequest) -> dict[str, Any] | None:
    if not enabled():
        return None

    context = dict(req.context)
    namespace = str(context.pop("namespace", settings.namespace))
    identity = str(context.pop("identity", "unknown"))
    marketplace = dict(context.pop("marketplace", {}))
    attestation = dict(context.pop("attestation", {}))

    response = requests.post(
        f"{settings.command_center_url.rstrip('/')}/v1/intents",
        json={
            "org_id": settings.org_id,
            "cluster_id": settings.cluster_id,
            "namespace": namespace,
            "workload_id": req.workload_id,
            "action": req.action,
            "intent": req.intent,
            "identity": identity,
            "authority": _safe_authority(req.authority),
            "policy_context": context,
            "requested_metadata": {"source": "swgi-customer-runtime", "node_id": settings.node_id},
            "attestation": attestation,
            "marketplace": marketplace,
        },
        headers={
            "authorization": f"Bearer {settings.operator_token}",
            "content-type": "application/json",
            "user-agent": f"swgi-customer-runtime/{settings.app_version}",
        },
        timeout=settings.command_center_timeout_seconds,
    )
    response.raise_for_status()
    return response.json()


def report_event(
    *,
    receipt_id: str,
    workload_id: str,
    namespace: str,
    enforcement_status: str,
    error_code: str | None = None,
    error_summary: str | None = None,
) -> None:
    if not enabled():
        return
    payload: dict[str, Any] = {
        "org_id": settings.org_id,
        "receipt_id": receipt_id,
        "cluster_id": settings.cluster_id,
        "namespace": namespace,
        "workload_id": workload_id,
        "enforcement_status": enforcement_status,
        "operator_version": settings.app_version,
    }
    if error_code:
        payload["error_code"] = error_code
    if error_summary:
        payload["error_summary"] = error_summary

    response = requests.post(
        f"{settings.command_center_url.rstrip('/')}/v1/operator-events",
        json=payload,
        headers={
            "authorization": f"Bearer {settings.operator_token}",
            "content-type": "application/json",
            "user-agent": f"swgi-customer-runtime/{settings.app_version}",
        },
        timeout=settings.command_center_timeout_seconds,
    )
    response.raise_for_status()


def _safe_authority(authority: dict[str, Any]) -> dict[str, Any]:
    blocked = {"token", "secret", "password", "api_key", "apikey", "authorization"}
    return {key: value for key, value in authority.items() if key.lower() not in blocked}
