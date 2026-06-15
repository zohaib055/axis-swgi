from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

import requests


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class CommandCenterConfig:
    url: str
    org_id: str
    cluster_id: str
    token: str
    namespace: str
    operator_version: str
    timeout_seconds: float = 10.0

    @classmethod
    def from_spec(cls, *, spec: dict[str, Any], namespace: str) -> CommandCenterConfig | None:
        command_center = spec.get("commandCenter", {})
        url = str(command_center.get("url") or spec.get("commandCenterUrl") or "").rstrip("/")
        token = str(command_center.get("operatorToken") or spec.get("operatorToken") or "")
        org_id = str(command_center.get("orgId") or spec.get("orgId") or "")
        cluster_id = str(command_center.get("clusterId") or spec.get("clusterId") or spec.get("nodeId") or "")
        operator_version = str(spec.get("operatorVersion", "0.1.0"))
        timeout_seconds = float(command_center.get("timeoutSeconds") or spec.get("commandCenterTimeoutSeconds") or 10)

        if not (url and token and org_id and cluster_id):
            return None
        return cls(
            url=url,
            org_id=org_id,
            cluster_id=cluster_id,
            token=token,
            namespace=namespace,
            operator_version=operator_version,
            timeout_seconds=timeout_seconds,
        )


class CommandCenterClient:
    def __init__(self, config: CommandCenterConfig) -> None:
        self.config = config

    def _post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        response = requests.post(
            f"{self.config.url}{path}",
            json=payload,
            headers={
                "authorization": f"Bearer {self.config.token}",
                "content-type": "application/json",
                "user-agent": f"axis-swgi-operator/{self.config.operator_version}",
            },
            timeout=self.config.timeout_seconds,
        )
        response.raise_for_status()
        return response.json()

    def heartbeat(self, *, health: str = "healthy") -> dict[str, Any]:
        return self._post(
            "/v1/operator/heartbeat",
            {
                "org_id": self.config.org_id,
                "cluster_id": self.config.cluster_id,
                "namespace": self.config.namespace,
                "operator_version": self.config.operator_version,
                "health": health,
            },
        )

    def report_event(
        self,
        *,
        receipt_id: str,
        workload_id: str,
        enforcement_status: str,
        error_code: str | None = None,
        error_summary: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "org_id": self.config.org_id,
            "receipt_id": receipt_id,
            "cluster_id": self.config.cluster_id,
            "namespace": self.config.namespace,
            "workload_id": workload_id,
            "enforcement_status": enforcement_status,
            "operator_version": self.config.operator_version,
        }
        if error_code:
            payload["error_code"] = error_code
        if error_summary:
            payload["error_summary"] = error_summary
        return self._post("/v1/operator-events", payload)


def send_reconcile_heartbeat(*, spec: dict[str, Any], namespace: str) -> str:
    config = CommandCenterConfig.from_spec(spec=spec, namespace=namespace)
    if not config:
        return "Command Center integration not configured"
    try:
        CommandCenterClient(config).heartbeat(health="healthy")
    except requests.RequestException as exc:
        logger.warning("command_center.heartbeat_failed org_id=%s cluster_id=%s error=%s", config.org_id, config.cluster_id, exc)
        return f"Command Center heartbeat failed: {exc}"
    return "Command Center heartbeat accepted"
