"""Test the real Windows console launcher against an isolated local wheel index."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def check(dist: Path) -> None:
    if sys.platform != "win32":
        raise RuntimeError("The real Windows launcher is required")
    wheel, = dist.resolve().glob("scholion-*.whl")
    version = wheel.name.split("-")[1]
    with tempfile.TemporaryDirectory(prefix="Scholion update ") as folder:
        root = Path(folder)
        env = {k: v for k, v in os.environ.items()
               if not k.startswith(("SCHOLION_", "PYTHONPATH", "PIP_", "OUROBOROS_"))}
        profile = root / "profile"
        env.update(SCHOLION_REPO_DIR=str(root), SCHOLION_PROFILE_DIR=str(profile),
                   SCHOLION_WORKSTATION=str(root / "no-workstation.json"),
                   SCHOLION_GENOME_DIR=str(root / "genome"), SCHOLION_GENOME_VCF=str(root / "absent.vcf"),
                   PYTHONUTF8="1", PIP_DISABLE_PIP_VERSION_CHECK="1", PIP_NO_INPUT="1")

        def run(*cmd, capture=False):
            return subprocess.run(cmd, check=True, env=env, cwd=root, stdin=subprocess.DEVNULL,
                                  capture_output=capture, encoding="utf-8", timeout=240).stdout

        def cli(*args):
            return json.loads(run(exe, *args, "--json", capture=True))

        def hashes():
            return {p.relative_to(profile): hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in profile.rglob("*") if p.is_file()}

        run(sys.executable, "-m", "venv", "test venv")
        scripts = root / "test venv" / "Scripts"
        python, exe = scripts / "python.exe", scripts / "scholion.exe"
        index = root / "index"
        run(python, "-m", "pip", "download", "--only-binary=:all:", "-d", index, f"scholion<{version}")
        previous, = index.glob("scholion-*.whl")
        run(python, "-m", "pip", "install", "--no-index", "--find-links", index, previous)
        env.update(PIP_NO_INDEX="1", PIP_FIND_LINKS=index.as_uri())
        cli("init")
        cli("add-lab", "Ferritin", "2026-01-03", "41", "--unit", "ng/mL")
        before = hashes()
        assert Path("labs.json") in before
        # A failed installer process must leave the launcher and the data usable.
        failed = subprocess.run([python, "-m", "pip", "install", "--upgrade", "scholion==0.0.0+missing"],
                                cwd=root, env=env, capture_output=True, timeout=60)
        assert failed.returncode and cli("version")["installed"] == previous.name.split("-")[1]
        assert hashes() == before

        def deferred():
            reply = cli("update", "--yes")
            assert reply["reason"] == "exit_before_upgrade" and not reply["ok"]
            command = reply["route"]["command"]
            assert Path(command[0]).resolve() == python.resolve()
            assert command[1:] == ["-m", "pip", "install", "--upgrade", "scholion"]
            return command

        import shutil
        shutil.copy2(wheel, index)
        command = deferred()
        # Decline the offered command once. The next invocation must still start.
        assert cli("version")["installed"] == previous.name.split("-")[1] and hashes() == before
        assert deferred() == command
        run(*command)
        assert cli("version")["installed"] == version
        deferred()
        cli("labs")
        assert hashes() == before
        print(f"Native Windows launcher, cancellation, recovery and upgrade to {version} passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, required=True)
    check(parser.parse_args().dist)
