#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import sys
from typing import Any
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def _env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"{name} is required")
    return value


def _optional_env(*names: str) -> str | None:
    for name in names:
        value = os.getenv(name, "").strip()
        if value:
            return value
    return None


def _service_control_token() -> str:
    explicit = _optional_env("GOOGLE_SERVICE_CONTROL_TOKEN")
    if explicit:
        return explicit
    try:
        import google.auth
        from google.auth.transport.requests import Request as GoogleAuthRequest
    except ImportError as exc:
        raise RuntimeError("google-auth is required when GOOGLE_SERVICE_CONTROL_TOKEN is not set") from exc
    credentials, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/servicecontrol"])
    credentials.refresh(GoogleAuthRequest())
    if not credentials.token:
        raise RuntimeError("Unable to obtain Google Service Control access token")
    return credentials.token


def _json_request(url: str, *, method: str = "GET", token: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
    data = json.dumps(body).encode("utf-8") if body is not None else None
    request = Request(
        url,
        data=data,
        method=method,
        headers={
            "authorization": f"Bearer {token}",
            "content-type": "application/json",
            "accept": "application/json",
        },
    )
    with urlopen(request, timeout=30) as response:
        payload = response.read()
    return json.loads(payload.decode("utf-8")) if payload else {}


def _mark(command_center_url: str, admin_token: str, event_id: str, status: str, last_error: str | None = None) -> None:
    _json_request(
        f"{command_center_url}/v1/marketplace/google/usage-events/{event_id}/report",
        method="POST",
        token=admin_token,
        body={"status": status, "last_error": last_error},
    )


def main() -> int:
    command_center_url = _env("COMMAND_CENTER_URL").rstrip("/")
    admin_token = _env("ADMIN_API_TOKEN")
    service_control_token = _service_control_token()
    service_name = _optional_env("GOOGLE_MARKETPLACE_SERVICE_NAME", "GOOGLE_MARKETPLACE_SAAS_SERVICE_NAME")
    if not service_name:
        raise RuntimeError("GOOGLE_MARKETPLACE_SERVICE_NAME or GOOGLE_MARKETPLACE_SAAS_SERVICE_NAME is required")
    limit = int(os.getenv("GOOGLE_MARKETPLACE_REPORT_LIMIT", "100"))

    operations_payload = _json_request(
        f"{command_center_url}/v1/marketplace/google/service-control-operations?status=pending&limit={limit}",
        token=admin_token,
    )
    operations = operations_payload.get("operations", [])
    if not operations:
        print("No pending Google Marketplace usage operations.")
        return 0

    check_url = f"https://servicecontrol.googleapis.com/v1/services/{service_name}:check"
    report_url = f"https://servicecontrol.googleapis.com/v1/services/{service_name}:report"
    for operation in operations:
        event_id = operation["operationId"]
        if not operation.get("consumerId"):
            _mark(command_center_url, admin_token, event_id, "failed", "usage_reporting_id is missing")
            print(f"failed {event_id}: usage_reporting_id is missing")
            continue
        try:
            check_response = _json_request(
                check_url,
                method="POST",
                token=service_control_token,
                body={"operation": operation},
            )
            check_errors = check_response.get("checkErrors", [])
            if check_errors:
                raise RuntimeError(json.dumps(check_errors)[:1000])
            _json_request(
                report_url,
                method="POST",
                token=service_control_token,
                body={"operations": [operation]},
            )
        except HTTPError as exc:
            error_body = exc.read().decode("utf-8", errors="replace")
            _mark(command_center_url, admin_token, event_id, "failed", error_body[:1000])
            print(f"failed {event_id}: {exc.code} {error_body}", file=sys.stderr)
            continue
        except RuntimeError as exc:
            _mark(command_center_url, admin_token, event_id, "failed", str(exc)[:1000])
            print(f"failed {event_id}: {exc}", file=sys.stderr)
            continue
        _mark(command_center_url, admin_token, event_id, "reported")
        print(f"reported {event_id}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
