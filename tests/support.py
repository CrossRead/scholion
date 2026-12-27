"""Shared test scaffolding: running the CLI against a synthetic profile.

The tests NEVER read the real profile: `SCHOLION_PROFILE_DIR` is forced to point
at `tests/fixtures/profile`, and the commands are run in a separate process —
exactly the way the assistant or the user runs them. Checking internal functions
and bypassing the CLI is easier, but then a broken argument or a render that
crashed would go unnoticed: it is the command line that faces outward.
"""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
FIXTURE_PROFILE = Path(__file__).resolve().parent / "fixtures" / "profile"


def isolated_genome(test_case) -> Path:
    """Give a reader its own writable directory, never the tracked VCF fixture."""
    directory = tempfile.TemporaryDirectory(prefix="scholion-fixture-genome-")
    test_case.addCleanup(directory.cleanup)
    target = Path(directory.name).resolve()
    source = ROOT / "tests" / "fixtures" / "genome"
    for name in ("tiny.vcf.gz", "tiny.vcf.gz.tbi"):
        shutil.copyfile(source / name, target / name)
    return target / "tiny.vcf.gz"

# Can this tree BUILD a package, or is it one?
#
# The two questions are not the same, and the difference is a release blocker.
# `make_shareable.py` ships inside the package — it IS the build procedure, so
# it has to travel with what it built. But `share/`, the folder it builds FROM,
# does not ship. A test guarded by "the tool imported" therefore runs on a
# public runner and dies on build()'s first line, and publish.yml runs
# ./run_tests.sh BEFORE it publishes: red suite, nothing reaches PyPI.
#
# This has now cost two releases — v2.23.0 fixed one such test by passing
# --no-personal-patterns, and v2.21.0 introduced another that nobody noticed
# because the package's own suite was not run again until 17.08.2026. Hence a
# shared predicate rather than a third bespoke guard.
IN_SOURCE_REPO = (ROOT / "share").is_dir()

# The workstation file names the patients of a clinician's machine (task 192).
# `run_tests.sh` points it at a file that does not exist; the same default is
# set here for a run started any other way, so no test reaches the real one.
NO_WORKSTATION = Path(__file__).resolve().parent / "fixtures" / "no-workstation.json"
os.environ.setdefault("SCHOLION_WORKSTATION", str(NO_WORKSTATION))


def workstation(base: Path, people: dict, active: str | None = None) -> "callable":
    """A workstation of its own under `base`: one container per entry of
    `people` ({id: {file name: data}}), the first one active unless named.

    The profile pin is lifted, because a named profile switches containers off,
    and put back by the returned call along with everything else. The 0.5 data
    directory is a folder under `base` too: on the owner's machine the real one
    is the source tree, and `init --patient` would adopt it as container №1.
    """
    import json
    from unittest import mock
    from scholion import container, core
    saved = {k: os.environ.get(k) for k in ("SCHOLION_PROFILE_DIR", "SCHOLION_REPO_DIR",
                                            "SCHOLION_WORKSTATION")}
    previous = os.environ.get("SCHOLION_PROFILE_DIR")
    os.environ.pop("SCHOLION_PROFILE_DIR", None)
    os.environ.pop("SCHOLION_REPO_DIR", None)
    os.environ["SCHOLION_WORKSTATION"] = str(base / "workstation.json")
    legacy = mock.patch.object(container, "legacy_dir", lambda: base / "legacy")
    legacy.start()
    (base / "legacy").mkdir(parents=True, exist_ok=True)
    folders = {}
    for cid, files in people.items():
        folder = base / "patients" / cid
        (folder / "profile").mkdir(parents=True, exist_ok=True)
        for name, data in files.items():
            (folder / "profile" / name).write_text(json.dumps(data, ensure_ascii=False),
                                                  encoding="utf-8")
        (folder / "container.json").write_text(json.dumps({"id": cid, "engine": "test"}),
                                               encoding="utf-8")
        folders[cid] = str(folder)
    if people:
        (base / "workstation.json").write_text(json.dumps({
            "root": str(base / "patients"), "containers": folders,
            "active": active or next(iter(people))}), encoding="utf-8")
    core.reset_cache()

    from scholion import ouroboros_tools
    ouroboros_tools.unpin_session()

    def restore():
        legacy.stop()
        container.for_one_command(None)
        ouroboros_tools.unpin_session()
        if previous is None:
            os.environ.pop("SCHOLION_PROFILE_DIR", None)
        else:
            os.environ["SCHOLION_PROFILE_DIR"] = previous
        for k in ("SCHOLION_REPO_DIR", "SCHOLION_WORKSTATION"):
            if saved[k] is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = saved[k]
        core.reset_cache()
    return restore


def pin_profile(path) -> "callable":
    """Point SCHOLION_PROFILE_DIR at `path` for an in-process test, and return the
    call that puts back what was there.

    Restoring is the whole point. `core.profile_dir()` falls through to
    `<repo>/profile` when the variable is absent — on the owner's machine the real
    profile — so a test that pinned a temporary directory and then merely popped
    the variable left every later in-process reader of the run on the owner's
    data. Nothing failed; the reach measurement was inflated by it, and the
    suite's own promise («neither read nor change anyone's real profile») was not
    kept. `test_a_test_that_unpins_the_profile_pins_it_back.py` holds the line.
    """
    previous = os.environ.get("SCHOLION_PROFILE_DIR")
    os.environ["SCHOLION_PROFILE_DIR"] = str(path)

    def restore():
        if previous is None:
            os.environ.pop("SCHOLION_PROFILE_DIR", None)
        else:
            os.environ["SCHOLION_PROFILE_DIR"] = previous
    return restore


def pin_cache(path) -> "callable":
    """Point SCHOLION_CACHE_DIR at `path` for an in-process test; returns the restore.

    The same shape as `pin_profile`, for the other directory a loader touches.
    `core.cache_dir()` falls through to `<repo>/work/cache` — on the owner's
    machine the real one, which until 0.4.9 held the list of every file
    `ingest-labs` had read. Every ingest test of the suite wrote its temporary
    folders into that list (task 133); and a test that leaves the cache unpinned
    now READS it instead, because the loader carries an old list it finds there
    over into whichever profile is pinned. A test that ingests pins both, and
    `test_what_a_loader_has_read_is_remembered_beside_the_profile.py` names the
    one that does not.
    """
    previous = os.environ.get("SCHOLION_CACHE_DIR")
    os.environ["SCHOLION_CACHE_DIR"] = str(path)

    def restore():
        if previous is None:
            os.environ.pop("SCHOLION_CACHE_DIR", None)
        else:
            os.environ["SCHOLION_CACHE_DIR"] = previous
    return restore


def env(profile_dir: Path | None = None, lang: str | None = None) -> dict:
    e = dict(os.environ)
    e["PYTHONPATH"] = str(SRC) + os.pathsep + e.get("PYTHONPATH", "")
    e["SCHOLION_PROFILE_DIR"] = str(profile_dir or FIXTURE_PROFILE)
    # The language is pinned rather than inherited: a developer with
    # SCHOLION_LANG=ru in their shell would otherwise get a different run from
    # CI, and a language test would pass or fail by accident of the terminal.
    e["SCHOLION_LANG"] = lang or "en"
    e["SCHOLION_REPO_DIR"] = str(ROOT)
    e["SCHOLION_OFFLINE"] = "1"          # the tests do not go to the network: the result must not depend on it
    # and they do not open the real genome: for the owner that is a file of tens of gigabytes
    e["SCHOLION_GENOME_VCF"] = str(Path(__file__).resolve().parent / "fixtures" / "no-such-file.vcf.gz")
    e["SCHOLION_GENOME_DIR"] = str(Path(__file__).resolve().parent / "fixtures" / "no-genome")
    e["SCHOLION_LABS_DIR"] = str(Path(__file__).resolve().parent / "fixtures" / "empty-labforms")
    e.setdefault("LC_ALL", "C.UTF-8")
    return e


# ── The suite has no standard input, and that is enforced here rather than asked
# for. `run_tests.sh` redirects `< /dev/null`, which is right and is not enough:
# anyone running `python3 -m unittest` directly, or an IDE's test runner, gets a
# terminal on file descriptor 0 — and a child process inherits the DESCRIPTOR,
# not `sys.stdin`. `scholion init` then finds `isatty()` true, asks two questions,
# and waits. That is what turned one publication run into thirteen minutes of
# 120-second timeouts, and it is invisible on CI, where stdin is closed already.
#
# So the descriptor itself is replaced, once, when the first test module imports
# this file. Every child of this process inherits the replacement, including ones
# spawned by tests written after this comment.
#
# The escape hatch is deliberate and narrow: `SCHOLION_TESTS_KEEP_STDIN=1` for
# somebody who wants `pdb` inside a test. Without it a debugger has no console —
# a real cost, and a smaller one than a suite that hangs on whoever runs it.
def _close_stdin() -> None:
    if os.environ.get("SCHOLION_TESTS_KEEP_STDIN"):
        return
    try:
        devnull = os.open(os.devnull, os.O_RDONLY)
        os.dup2(devnull, 0)
        if devnull != 0:
            os.close(devnull)
    except OSError:
        # A platform or harness that will not allow it. The explicit
        # `stdin=subprocess.DEVNULL` on every spawn below still holds, and
        # `test_no_test_can_ask_a_question` keeps that true.
        pass


_close_stdin()


# ── Is there a shell here that RUNS, and that sees the paths this process hands it?
#
# `shutil.which("bash")` answers a different question. On a Windows runner it
# finds Git's bash on PATH, while `subprocess.run(["bash", …])` starts the one
# in System32 — the WSL launcher, which with no distribution installed prints a
# notice in UTF-16 and returns 1. 0.5.9's matrix went red on exactly that: three
# tests of a shell script, four Windows jobs, every other job green. And a bash
# that does run there still names `D:\a\x` as `/d/a/x`, so a script compared
# against a path written by Python would fail for a reason that is not its own.
#
# So the shell is asked, once: run, return the status you were told to, and
# print the folder you were sent to the way Python spells it. The answer is the
# full path of that shell — which is what a test then starts, never the bare
# name — or None, and a test of a shell script skips.
_POSIX_SHELL: dict = {}


def posix_shell(name: str = "bash"):
    """The full path of a `name` that runs here and agrees with Python about paths, or None."""
    if name in _POSIX_SHELL:
        return _POSIX_SHELL[name]
    import shutil
    import tempfile
    found = shutil.which(name)
    answer = None
    if found:
        tmp = Path(tempfile.mkdtemp(prefix="scholion-shell-")).resolve()
        try:
            r = subprocess.run([found, "-c", 'cd "$1" && pwd -P && exit 7', "probe", str(tmp)],
                               capture_output=True, stdin=subprocess.DEVNULL, timeout=30)
            if r.returncode == 7 and r.stdout.decode("utf-8", "replace").strip() == str(tmp):
                answer = found
        except (OSError, subprocess.SubprocessError):
            answer = None
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    _POSIX_SHELL[name] = answer
    return answer


def run(args, profile_dir: Path | None = None, timeout: int = 120,
        lang: str | None = None):
    """Run a CLI command. Returns (return code, stdout, stderr).

    `stdin` is closed, and that is not a detail. `capture_output=True` redirects
    the two OUTPUT streams and leaves stdin inherited, so a command spawned here
    reads the developer's keyboard when the suite is run from a terminal.
    `scholion init` asks two questions behind an `isatty()` guard — a correct
    guard, which was simply true — and seven tests sat waiting for somebody to
    type, then timed out after 120 seconds each. On CI, where stdin is already
    closed, the same suite passed. A test that behaves differently depending on
    whether a human is watching measures the human.
    """
    p = subprocess.run([sys.executable, "-m", "scholion", *args],
                       cwd=str(ROOT), env=env(profile_dir, lang), capture_output=True,
                       text=True, timeout=timeout, stdin=subprocess.DEVNULL)
    return p.returncode, p.stdout, p.stderr


def run_json(args, profile_dir: Path | None = None, lang: str | None = None):
    """A command with --json → the parsed object. A parse failure = a failed test."""
    code, out, err = run([*args, "--json"], profile_dir, lang=lang)
    assert code == 0, f"{args}: return code {code}\nstderr:\n{err}"
    try:
        return json.loads(out)
    except json.JSONDecodeError as e:                       # noqa: BLE001
        raise AssertionError(f"{args}: the --json output does not parse ({e})\n{out[:500]}") from e


# Commands that need arguments in order to run: in the smoke pass we substitute
# knowingly harmless ones. An absence of data is a legitimate answer, a crash is not.
ARGS_FOR = {
    "gene-knowledge": ["COMT", "--variant", "rs4680"],
    "drug": ["atorvastatin"],
    # Writes into the profile, and only for a day that already holds two draws.
    # A smoke sweep must not author profile content; covered in full by
    # tests/test_same_day_draws.py on a temporary profile.
    "lab-draw": None,
    # Writes a date into the person's own brief — the statement «this wording
    # still holds» is theirs, and a smoke sweep must not make it. Covered in full
    # by tests/test_a_flag_that_cannot_be_lowered_is_not_a_flag.py.
    "brief-reviewed": None,
    # With no path it CLEARS the choice of genome — a write into sources.json,
    # taken under the profile's write lock. Run on the shared fixture by the
    # sweep it left `.write.lock` behind in a git-tracked directory (task 149);
    # the command is covered on a copy by the door test and by
    # tests/test_one_file_one_person.py.
    "choose-genome": None,
    # Switches the active container in the workstation file (task 192). Covered
    # on a temporary workstation by tests/test_a_switch_never_answers_with_the_previous_person.py.
    "use": None,
    # Human-only lifecycle writes, tested on a temporary two-person workstation.
    "export": None,
    "erase": None,
    # Writes into the local dictionary. A smoke sweep must not author knowledge;
    # covered in full by tests/test_marker_proposals.py on a temporary data dir.
    # Reading it (no flags) is what the sweep exercises, so the entry is [] not None.
    "marker": [],
    # `target set` and `target remove` write a clinician's figure into the
    # profile; the sweep exercises only the reading leaf, and the two writers
    # are covered on a temporary profile by
    # tests/test_a_target_the_clinician_set_stands_beside_the_corridor.py.
    "target": ["list"],
    "version": [],
    "brief-review": [],
    "panel": ["lipids"],
    # The plan only: without --yes nothing runs and nothing is written.
    "recompute": [],
    # Replaces a file in the genome folder and runs bcftools over an alignment;
    # covered with a stand-in runner on a temporary folder by
    # tests/test_the_catalogue_positions_are_genotyped_from_the_alignment.py.
    # Both measure from an alignment of tens of gigabytes and replace a file
    # beside the profile. The sweep may not start them; their own tests do,
    # with the external program injected.
    "coverage": None,
    "genotype-sites": None,
    "flag-rate": [],
    "prescription": ["atorvastatin"],
    "genome": ["rs4149056"],
    "labs": [],
    "ingest-labs": None,          # touches the user's file system
    # Reads a path from the command line: nothing sensible to pass in a smoke
    # sweep, and passing a real file would make the sweep write into a profile.
    # Covered in full by tests/test_marker_resolution.py, on a temporary profile.
    "import-labs": None,
    # Same reason, and one more: this one is covered on a REAL bundle produced by
    # a system that implements the standard (tests/test_fhir_import.py), which is
    # worth more than anything a smoke sweep could pass it.
    "import-fhir": None,
    # A protocol dialogue that owns stdout until stdin closes; a smoke sweep that
    # ran it would hang. Covered in full by tests/test_mcp_server.py.
    "mcp": None,
    "redact": None,               # reads stdin; covered by tests/test_redact.py
    "ingest-studies": None,
    "ingest-garmin": None,
    "add-lab": None,              # the writing ones are checked separately, on a copy of the profile
    "add-med": None,
    # A write too, and one that exits 2 when it refuses to write — which on a
    # fixture with no ClinVar file it always does. The codes and both output
    # shapes are held by tests/test_a_scan_that_wrote_nothing_does_not_exit_clean.py.
    "acmg-scan": None,
    "add-metric": None,
    "remove-med": None,
    "focus-log": None,
    "set-folder": None,
    "serve": None,                # a blocking server
    "reconcile": None,            # reads the folder with the PDF forms
    "provenance": None,
    # The ones that create files: run their smoke pass "as is" and `init` will
    # lay the templates out right inside the fixture, while `demo` will overwrite
    # the demo profile in the repository. A test that changes the very thing it
    # checks against is useless: the second run already goes over different data.
    # Both are checked separately — in a temporary directory, in TestFirstRun.
    "init": None,
    "demo": None,
    "assistant": [],
    # Without --path the command prints the entire instruction (~100 KB) — in the
    # smoke sweep that is needless noise; the file itself is checked in
    # test_skill_editions.
    "skill": ["--path"],
}
