"""Integration tests for CPath installation and removal."""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
INSTALLER = PROJECT_ROOT / "scripts" / "install.sh"
BEGIN_MARKER = "# >>> cpath shell integration >>>"


class InstallationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory(prefix="cpath install ")
        self.home = Path(self.temporary_directory.name) / "home space"
        self.home.mkdir()
        self.bin_dir = self.home / ".local" / "bin"
        self.data_home = self.home / "xdg data"
        self.config_home = self.home / "xdg config"
        self.cache_home = self.home / "xdg cache"
        self.environment = os.environ.copy()
        self.environment.update(
            {
                "HOME": str(self.home),
                "CPATH_BIN_DIR": str(self.bin_dir),
                "XDG_DATA_HOME": str(self.data_home),
                "XDG_CONFIG_HOME": str(self.config_home),
                "XDG_CACHE_HOME": str(self.cache_home),
                "PATH": f"{self.bin_dir}{os.pathsep}{os.environ['PATH']}",
            }
        )
        self.environment.pop("PYTHONPATH", None)

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def run_command(self, *command: os.PathLike[str] | str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            command,
            cwd=self.home,
            env=self.environment,
            capture_output=True,
            check=False,
            text=True,
        )

    def install(self) -> subprocess.CompletedProcess[str]:
        return self.run_command(INSTALLER)

    @property
    def uninstaller(self) -> Path:
        return self.data_home / "cpath" / "uninstall"

    def test_installs_working_command_core_and_xdg_directories(self) -> None:
        result = self.install()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.run_command(self.bin_dir / "cpath", "-version").stdout.strip(),
            "cpath 0.1.0",
        )
        self.assertTrue((self.config_home / "cpath").is_dir())
        self.assertTrue((self.cache_home / "cpath").is_dir())
        self.assertTrue((self.data_home / "cpath" / "shell" / "bash" / "cpath.bash").is_file())

    def test_reinstall_is_idempotent_and_preserves_bash_aliases(self) -> None:
        aliases = self.home / ".bash_aliases"
        aliases.write_text("alias ll='ls -la'", encoding="utf-8")

        first = self.install()
        second = self.install()

        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(second.returncode, 0, second.stderr)
        content = aliases.read_text(encoding="utf-8")
        self.assertTrue(content.startswith("alias ll='ls -la'\n"))
        self.assertEqual(content.count(BEGIN_MARKER), 1)

    def test_installed_bridge_changes_the_current_bash_directory(self) -> None:
        self.assertEqual(self.install().returncode, 0)
        expected = self.home / "projects" / "HiveCode"
        expected.mkdir(parents=True)

        result = self.run_command(
            "bash",
            "--noprofile",
            "--norc",
            "-c",
            'source "$HOME/.bash_aliases"; cpath hivecode; pwd -P',
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), str(expected))

    def test_installed_bridge_forwards_version_without_navigation(self) -> None:
        self.assertEqual(self.install().returncode, 0)

        result = self.run_command(
            "bash",
            "--noprofile",
            "--norc",
            "-c",
            'source "$HOME/.bash_aliases"; cpath -version; pwd -P',
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), ["cpath 0.1.0", str(self.home)])

    def test_uninstall_preserves_user_aliases_and_configuration(self) -> None:
        aliases = self.home / ".bash_aliases"
        aliases.write_text("alias gs='git status'\n", encoding="utf-8")
        self.assertEqual(self.install().returncode, 0)

        result = self.run_command(self.uninstaller)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(aliases.read_text(encoding="utf-8"), "alias gs='git status'\n")
        self.assertFalse((self.bin_dir / "cpath").exists())
        self.assertFalse((self.data_home / "cpath").exists())
        self.assertFalse((self.cache_home / "cpath").exists())
        self.assertTrue((self.config_home / "cpath").is_dir())

    def test_uninstall_can_purge_empty_configuration(self) -> None:
        self.assertEqual(self.install().returncode, 0)

        result = self.run_command(self.uninstaller, "--purge-config")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.config_home / "cpath").exists())

    def test_uninstall_is_idempotent(self) -> None:
        self.assertEqual(self.install().returncode, 0)

        first = self.run_command(self.uninstaller)
        second = self.run_command(PROJECT_ROOT / "scripts" / "uninstall.sh")

        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(second.returncode, 0, second.stderr)

    def test_installer_refuses_unmanaged_existing_command(self) -> None:
        self.bin_dir.mkdir(parents=True)
        command = self.bin_dir / "cpath"
        command.write_text("user-owned\n", encoding="utf-8")

        result = self.install()

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("not managed by CPath", result.stderr)
        self.assertEqual(command.read_text(encoding="utf-8"), "user-owned\n")

    def test_installer_refuses_malformed_alias_markers(self) -> None:
        aliases = self.home / ".bash_aliases"
        aliases.write_text(f"{BEGIN_MARKER}\n", encoding="utf-8")

        result = self.install()

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("malformed", result.stderr)
        self.assertFalse((self.data_home / "cpath").exists())
        self.assertFalse((self.bin_dir / "cpath").exists())


if __name__ == "__main__":
    unittest.main()
