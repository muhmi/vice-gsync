import importlib.util
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PackagingTests(unittest.TestCase):
    def test_linux_launchers_find_data_after_unpacking_in_a_different_path(self):
        package = load("package-gtk3")
        self.assertIn("file", package.LINUX_DEPS)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "vice"
            source.mkdir()
            for name in ("README.md", "FORK-CHANGES.md"):
                (root / name).write_text(name)
            (source / "COPYING").write_text("license")
            output = root / "dist"
            output.mkdir()

            def build(*args, **kwargs):
                if args[-1] != "install-strip":
                    return
                stage = Path(args[1].removeprefix("DESTDIR=")) / "usr"
                (stage / "bin").mkdir(parents=True)
                (stage / "share/vice").mkdir(parents=True)
                binary = stage / "bin/x64sc"
                binary.write_text('#!/bin/sh\nprintf "%s\\n" "$VICE_DATADIR" "$@"\n')
                binary.chmod(0o755)

            with patch.object(package, "ROOT", root), patch.object(package, "SOURCE", source), \
                    patch.object(package, "run", side_effect=build), \
                    patch.object(Path, "read_text", return_value="ID=ubuntu\n"):
                package.linux(output, "test-package", 2)
            unpacked = root / "moved folder"
            unpacked.mkdir()
            subprocess.run(
                ["tar", "-xzf", str(output / "test-package.tar.gz"), "-C", str(unpacked)],
                check=True,
            )
            install = unpacked / "test-package"
            result = subprocess.check_output(
                [str(install / "bin/x64sc"), "--version"],
                cwd=unpacked,
                env={**os.environ, "VICE_DATADIR": "/does-not-exist"},
                text=True,
            )
            self.assertEqual(result.splitlines(), [str(install / "share/vice"), "--version"])
            instructions = (install / "RUNNING.txt").read_text()
            self.assertNotIn("newer", instructions)
            self.assertIn("libvorbisenc2", instructions)

    def test_release_notes_use_the_actual_upstream_merge_base_date(self):
        release = load("draft-release")
        sha = "1234567890"
        base = "abcdef1234"
        with tempfile.TemporaryDirectory() as temporary:
            assets = Path(temporary)
            for suffix in ("macos-arm64-1234567.dmg", "linux-arm64-1234567.tar.gz", "linux-amd64-1234567.tar.gz"):
                (assets / f"vice-gsync-3.10-{suffix}").touch()

            def invoke(args, **kwargs):
                if args[:3] == ["gh", "release", "create"]:
                    notes = Path(args[args.index("--notes-file") + 1]).read_text()
                    self.assertIn("upstream main of 2001-02-03", notes)
                    self.assertIn(base, notes)

            with patch("sys.argv", ["draft-release.py", temporary, "v3.10-gsync-m0-test"]), \
                    patch.dict(os.environ, {"GITHUB_REPOSITORY": "muhmi/vice-gsync"}), \
                    patch.object(release.subprocess, "check_output", side_effect=[sha, base, "2001-02-03\n"]), \
                    patch.object(release.subprocess, "run", side_effect=invoke) as run:
                release.main()
                self.assertEqual(run.call_args_list[-1].args[0][:3], ["gh", "release", "create"])

    def test_release_refuses_incomplete_platform_set_before_invoking_gh(self):
        release = load("draft-release")
        with tempfile.TemporaryDirectory() as temporary:
            assets = Path(temporary)
            (assets / "vice-gsync-3.10-macos-arm64-1234567.dmg").touch()
            with patch("sys.argv", ["draft-release.py", temporary, "v3.10-gsync-m0-test"]), \
                    patch.object(release.subprocess, "check_output", return_value="1234567890\n"), \
                    patch.object(release.subprocess, "run") as run:
                with self.assertRaises(SystemExit) as failure:
                    release.main()
                self.assertEqual(failure.exception.code, 2)
                run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
