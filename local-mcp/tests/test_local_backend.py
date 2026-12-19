"""Offline checks for local launches and WebSocket destinations."""

import inspect
import os
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import websockets

from src.client import MuseScoreClient
from src.client.multi_client import MultiMuseScoreClient
from src.files import ScoreLauncher
from src.mscz.locate import musescore_data_dirs


@unittest.skipUnless(sys.platform == "linux", "Linux executable discovery")
class LinuxDiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(
            patch.dict(os.environ, {"PATH": str(self.root)}, clear=True)
        )
        self.launcher = ScoreLauncher(MultiMuseScoreClient(autostart=False))
        self.installed = self.binary("mscore")

    def binary(self, name):
        path = self.root / name
        path.touch(mode=0o700)
        return path

    def test_precedence(self):
        legacy = self.binary("legacy")
        override = self.binary("My MuseScore.AppImage")
        self.binary("musescore4")
        self.assertEqual(self.launcher._find_executable(), self.installed)
        os.environ["MUSESCORE_EXECUTABLE"] = str(legacy)
        self.assertEqual(self.launcher._find_executable(), legacy)
        os.environ["MUSESCORE_BIN"] = str(override)
        self.assertEqual(self.launcher._find_executable(), override)
        self.launcher.executable = legacy
        self.assertEqual(self.launcher._find_executable(), legacy)

    def test_invalid_override_never_launches_another_binary(self):
        bad = self.root / "not executable"
        bad.touch(mode=0o600)
        for value in (bad, self.root, self.root / "missing", "./mscore"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                os.environ["MUSESCORE_BIN"] = str(value)
                self.launcher._find_executable()

    def test_missing_binary(self):
        self.installed.unlink()
        with self.assertRaisesRegex(RuntimeError, "MUSESCORE_BIN"):
            self.launcher._find_executable()

    def test_xdg_score_lookup(self):
        os.environ["XDG_DATA_HOME"] = str(self.root)
        self.assertEqual(
            musescore_data_dirs()[0], self.root / "MuseScore/MuseScore4"
        )
        os.environ["MUSESCORE_DATA_DIR"] = str(self.root)
        self.assertEqual(musescore_data_dirs(), [self.root])


class LocalTransportTests(unittest.TestCase):
    def test_stdio_entrypoint(self):
        framework = MagicMock()
        server = Path(__file__).resolve().parents[1] / "server.py"
        with (
            patch.dict(sys.modules, fastmcp=framework, **{"src.tools": MagicMock()}),
            patch.dict(os.environ, OTEL_SDK_DISABLED="false"),
            patch("logging.basicConfig"),
        ):
            runpy.run_path(str(server), run_name="__main__")
            framework.FastMCP.return_value.run.assert_called_once_with(
                transport="stdio", show_banner=False
            )
            self.assertEqual(os.environ["OTEL_SDK_DISABLED"], "true")

    def test_only_loopback(self):
        for host in (
            "0.0.0.0", "::", "192.0.2.1", "example.org", "localhost@example.org"
        ):
            with self.subTest(host=host), self.assertRaises(ValueError):
                MuseScoreClient(host=host)
        for client in (MuseScoreClient, MultiMuseScoreClient):
            with self.assertRaises(ValueError):
                client(port="8766@example.org")  # type: ignore[arg-type]
        self.assertEqual(MuseScoreClient().uri, "ws://127.0.0.1:8765")
        self.assertEqual(MuseScoreClient(host="::1").uri, "ws://[::1]:8765")

    def test_socket_destination_is_pinned_without_proxy(self):
        from src.client.websocket_client import local_connect

        supports_proxy = "proxy" in inspect.signature(websockets.connect).parameters
        with patch.object(websockets, "connect") as connect:
            for client in (MuseScoreClient(), MultiMuseScoreClient()):
                local_connect(client.uri)
                options = connect.call_args.kwargs
                self.assertEqual(options["host"], "127.0.0.1")
                if supports_proxy:
                    self.assertIsNone(options["proxy"])
            connect.reset_mock()
            with self.assertRaises(ValueError):
                local_connect("ws://127.0.0.1:pass@example.org:8765")
            connect.assert_not_called()
