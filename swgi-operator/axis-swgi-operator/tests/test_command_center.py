import unittest
from unittest.mock import patch

from controller.command_center import CommandCenterConfig, CommandCenterClient


class CommandCenterClientTests(unittest.TestCase):
    def test_config_from_spec_uses_command_center_install_values(self) -> None:
        config = CommandCenterConfig.from_spec(
            namespace="swgi-system",
            spec={
                "commandCenter": {
                    "url": "https://command-center.example.com/",
                    "orgId": "org-1",
                    "clusterId": "cluster-1",
                    "operatorToken": "token-1",
                },
                "operatorVersion": "0.1.0",
            },
        )

        self.assertIsNotNone(config)
        assert config is not None
        self.assertEqual(config.url, "https://command-center.example.com")
        self.assertEqual(config.org_id, "org-1")
        self.assertEqual(config.cluster_id, "cluster-1")
        self.assertEqual(config.token, "token-1")

    @patch("controller.command_center.requests.post")
    def test_heartbeat_posts_backend_contract(self, post) -> None:
        post.return_value.json.return_value = {"status": "active"}
        post.return_value.raise_for_status.return_value = None

        client = CommandCenterClient(
            CommandCenterConfig(
                url="https://command-center.example.com",
                org_id="org-1",
                cluster_id="cluster-1",
                token="token-1",
                namespace="swgi-system",
                operator_version="0.1.0",
            )
        )
        client.heartbeat()

        post.assert_called_once()
        _, kwargs = post.call_args
        self.assertEqual(kwargs["json"]["org_id"], "org-1")
        self.assertEqual(kwargs["json"]["cluster_id"], "cluster-1")
        self.assertEqual(kwargs["json"]["namespace"], "swgi-system")
        self.assertEqual(kwargs["json"]["operator_version"], "0.1.0")
        self.assertEqual(kwargs["headers"]["authorization"], "Bearer token-1")


if __name__ == "__main__":
    unittest.main()
