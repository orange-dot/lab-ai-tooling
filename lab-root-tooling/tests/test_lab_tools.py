from __future__ import annotations

import os
import sys
import unittest
import shutil
import tempfile
import importlib.util
import contextlib
import io
from pathlib import Path
from unittest.mock import patch

from lab_tools.discovery import build_repo_index, derive_pair_id, get_lab_root
from lab_tools.runner import approve_job, job_status, run_root, start_job
from lab_tools.runner_pipeline import PipelineError, parse_pipeline_spec, stage_capabilities
from lab_tools.sanitize import scan_text
from lab_tools.snapshot_diff import diff_pair


def load_local_codex_tooling_module(root: Path):
    path = root / "plugins" / "lab-index" / "scripts" / "install_local_codex_tooling.py"
    spec = importlib.util.spec_from_file_location("install_local_codex_tooling", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"could not load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class LabToolsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.root = get_lab_root(Path(__file__).resolve().parents[1])

    def test_pair_id_derivation(self) -> None:
        self.assertEqual(derive_pair_id("mamut-sint-sw-main"), "mamut-sint-sw")
        self.assertEqual(
            derive_pair_id("pc4-microkit-studio-remote-up-21-4"), "pc4-microkit-studio"
        )
        self.assertEqual(derive_pair_id("pc4-microkit-studio"), "pc4-microkit-studio")

    def test_repo_index_contains_expected_repo(self) -> None:
        index = build_repo_index(self.root)
        repo_ids = {record.id for record in index}
        self.assertIn("workspace:mamut-sint-sw-remote-up-21-4", repo_ids)
        self.assertIn("workspace:pc4-microkit-studio", repo_ids)

    def test_snapshot_diff_requires_two_extracted_sides(self) -> None:
        with self.assertRaises(KeyError):
            diff_pair(self.root, "mamut-sint-sw")

    def test_local_codex_tooling_inventory(self) -> None:
        installer = load_local_codex_tooling_module(self.root)
        skills = {path.name for path in installer.iter_standalone_skills(self.root)}
        plugins = {path.name for path in installer.iter_plugin_paths(self.root)}
        marketplace_path, marketplace = installer.load_marketplace(self.root)
        marketplace_plugins = {item["name"] for item in marketplace["plugins"]}

        self.assertTrue(marketplace_path.exists())
        self.assertIn("lab-workspace-map", skills)
        self.assertIn("skill-mamut-polyglot-debugger", skills)
        self.assertIn("english-to-serbian-tech-translator", skills)
        self.assertNotIn("gmail", skills)
        self.assertIn("cross-stack-trace-visualizer", plugins)
        self.assertIn("gemini-obsidian-bridge", plugins)
        self.assertEqual(plugins, marketplace_plugins)

    def test_local_codex_tooling_dry_run_uses_temp_codex_home(self) -> None:
        installer = load_local_codex_tooling_module(self.root)
        with tempfile.TemporaryDirectory() as tmp:
            with contextlib.redirect_stdout(io.StringIO()):
                code = installer.main(
                    [
                        "--lab-root",
                        str(self.root),
                        "--codex-home",
                        tmp,
                        "--json",
                    ]
                )
            self.assertEqual(code, 0)
            self.assertFalse((Path(tmp) / "skills").exists())

    def test_sanitizer_catches_email_and_secret(self) -> None:
        findings = scan_text("contact me at dev@example.com with token=secret")
        kinds = {item["kind"] for item in findings}
        self.assertIn("email", kinds)
        self.assertIn("secret-keyword", kinds)

    def test_runner_starts_lab_index_job(self) -> None:
        status = start_job(
            self.root,
            {
                "operation": "lab.index",
                "sandbox": "read-only",
                "inputs": {"theme": "systems"},
                "timeout_seconds": 300,
            },
        )
        self.assertEqual(status["state"], "completed")
        loaded = job_status(self.root, status["run_id"])
        self.assertEqual(loaded["result"]["operation"], "lab.index")
        self.assertGreaterEqual(loaded["result"]["repo_count"], 1)
        shutil.rmtree(run_root(self.root) / status["run_id"])

    def test_pipeline_rejects_absolute_target(self) -> None:
        with self.assertRaises(PipelineError):
            parse_pipeline_spec(
                self.root,
                {
                    "operation": "mamut.codex_pipeline",
                    "sandbox": "read-only",
                    "inputs": {
                        "target": str(self.root),
                        "idea": "test target confinement",
                    },
                },
            )

    def test_pipeline_stages_repo_local_plugin(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            spec = parse_pipeline_spec(
                self.root,
                {
                    "operation": "mamut.codex_pipeline",
                    "sandbox": "read-only",
                    "inputs": {
                        "target": "workspace/product/n8n",
                        "idea": "test plugin staging",
                        "preset": "custom",
                        "codex_home": tmp,
                        "phases": {
                            "plan": {
                                "capabilities": ["plugin:modern-c-library"],
                            }
                        },
                    },
                },
            )
            staged = stage_capabilities(self.root, spec)
            self.assertTrue(staged)
            self.assertTrue(
                (
                    Path(tmp)
                    / "plugins"
                    / "cache"
                    / "mamut-lab-local"
                    / "modern-c-library"
                    / "0.1.0"
                    / ".codex-plugin"
                    / "plugin.json"
                ).exists()
            )

    def test_pipeline_dry_run_reaches_and_resumes_checkpoint(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fake_coop = Path(tmp) / "fake-coop"
            fake_coop.write_text(
                "#!/usr/bin/env python3\n"
                "import sys\n"
                "print('[DRY-RUN] Task would be routed to: architect (confidence: 90%)')\n",
                encoding="utf-8",
            )
            fake_coop.chmod(fake_coop.stat().st_mode | 0o111)
            env = {"COOP_CLI_PATH": str(fake_coop)}
            with patch.dict(os.environ, env, clear=False):
                status = start_job(
                    self.root,
                    {
                        "operation": "mamut.codex_pipeline",
                        "sandbox": "read-only",
                        "inputs": {
                            "target": "workspace/product/n8n",
                            "idea": "test dry-run phase orchestration",
                            "preset": "custom",
                            "dry_run": True,
                            "codex_home": str(Path(tmp) / "codex-home"),
                        },
                    },
                )
                self.assertEqual(status["state"], "awaiting-checkpoint")
                self.assertEqual(status["phase"], "plan_check")

                resumed = approve_job(
                    self.root,
                    status["run_id"],
                    {"decision": "approve", "approver_label": "test"},
                )
                self.assertEqual(resumed["state"], "awaiting-checkpoint")
                self.assertEqual(resumed["phase"], "review_check")

                loaded = job_status(self.root, status["run_id"])
                self.assertIn("phases", loaded)
                self.assertEqual(len(loaded["phases"]), 2)
                shutil.rmtree(run_root(self.root) / status["run_id"])


if __name__ == "__main__":
    unittest.main()
