"""Local CLI tests: no models, network calls or real memory writes."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile
from runtime import cli

ROOT = cli.ROOT

class CLI(unittest.TestCase):
    def test_manifest(self):
        version, files = cli.release_files()
        self.assertTrue(version)
        self.assertIn(".claude-plugin/plugin.json", files)

    def test_package_and_refuse_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "noah.plugin"
            self.assertEqual(cli.package(dest), 0)
            with zipfile.ZipFile(dest) as z:
                self.assertEqual(set(z.namelist()), set(cli.release_files()[1]))
                for name, path in cli.release_files()[1].items():
                    self.assertEqual(z.read(name), path.read_bytes())
            with self.assertRaises(FileExistsError):
                cli.package(dest)

    def test_install_idempotence_and_external_cwd(self):
        with tempfile.TemporaryDirectory(prefix="noah cli ") as tmp:
            env = dict(os.environ, NOAH_BIN_DIR=tmp, HOME=tmp)
            for _ in range(2):
                subprocess.run(["sh", str(ROOT / "install.sh")], cwd=tmp, env=env, check=True, capture_output=True)
            launcher = Path(tmp) / "noah"
            for args in (["doctor"], ["status"], ["run", "--help"], ["bridge", "--help"]):
                subprocess.run([str(launcher), *args], cwd=tmp, env=env, check=True, capture_output=True)
            self.assertFalse((Path(tmp) / "NOAHMemory").exists())
            self.assertFalse((Path(tmp) / "NOAHStandaloneMemory").exists())

    def test_existing_command_protected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "noah"
            p.write_text("do not replace")
            result = subprocess.run(["sh", str(ROOT / "install.sh")], env=dict(os.environ, NOAH_BIN_DIR=tmp), capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(p.read_text(), "do not replace")

    def test_missing_store_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "missing"
            self.assertEqual(cli.status(str(path)), 1)
            self.assertFalse(path.exists())

if __name__ == "__main__":
    unittest.main()
