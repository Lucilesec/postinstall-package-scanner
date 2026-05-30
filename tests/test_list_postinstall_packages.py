from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import list_postinstall_packages


def write_package_json(package_dir: Path, data: dict[str, object]) -> None:
    package_dir.mkdir(parents=True, exist_ok=True)
    (package_dir / "package.json").write_text(
        json.dumps(data),
        encoding="utf-8",
    )


class ListPostinstallPackagesTest(unittest.TestCase):
    def test_lists_only_packages_with_postinstall(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            node_modules = root / "node_modules"
            write_package_json(
                node_modules / "normal-with-postinstall",
                {
                    "name": "normal-with-postinstall",
                    "version": "1.0.0",
                    "scripts": {"postinstall": "node setup.js"},
                },
            )
            write_package_json(
                node_modules / "@scope" / "scoped-with-postinstall",
                {
                    "name": "@scope/scoped-with-postinstall",
                    "version": "2.0.0",
                    "scripts": {"postinstall": "python configure.py"},
                },
            )
            write_package_json(
                node_modules / "install-only",
                {
                    "name": "install-only",
                    "version": "1.0.0",
                    "scripts": {
                        "install": "node install.js",
                        "preinstall": "node preinstall.js",
                    },
                },
            )
            write_package_json(
                node_modules / "no-scripts",
                {"name": "no-scripts", "version": "1.0.0"},
            )

            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                exit_code = list_postinstall_packages.main([str(root)])

            self.assertEqual(exit_code, 0)
            output = stdout.getvalue()
            self.assertIn("@scope/scoped-with-postinstall@2.0.0", output)
            self.assertIn("normal-with-postinstall@1.0.0", output)
            self.assertNotIn("install-only", output)
            self.assertNotIn("no-scripts", output)

    def test_scans_single_package_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            write_package_json(
                root,
                {
                    "name": "single-package",
                    "version": "3.0.0",
                    "scripts": {"postinstall": "node single.js"},
                },
            )

            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                exit_code = list_postinstall_packages.main([str(root)])

            self.assertEqual(exit_code, 0)
            self.assertIn("single-package@3.0.0", stdout.getvalue())

    def test_invalid_json_warns_and_continues(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            broken = root / "node_modules" / "broken-json"
            broken.mkdir(parents=True)
            (broken / "package.json").write_text(
                '{"name": "broken-json",',
                encoding="utf-8",
            )

            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                exit_code = list_postinstall_packages.main([str(root)])

            self.assertEqual(exit_code, 0)
            self.assertIn("warning: invalid JSON", stderr.getvalue())

    def test_missing_directory_returns_2(self) -> None:
        stdout = io.StringIO()
        stderr = io.StringIO()

        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            exit_code = list_postinstall_packages.main(["does-not-exist"])

        self.assertEqual(exit_code, 2)
        self.assertEqual(stdout.getvalue(), "")
        self.assertIn("error: directory does not exist", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
