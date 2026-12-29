"""Loading of the profile and the reference data. No business logic — data access only."""
from __future__ import annotations
import datetime
from contextvars import ContextVar
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# Small file witnesses can verify every byte even on coarse timestamp filesystems.
SMALL_FILE_DIGEST_LIMIT = 8 * 1024 * 1024


def windows_change_time(fd: int) -> int:
    """Windows stat.ctime is creation time; use the actual NT change timestamp."""
    import ctypes
    from ctypes import wintypes
    import msvcrt

    class BasicInfo(ctypes.Structure):
        _fields_ = [(k, ctypes.c_longlong) for k in
                    ("CreationTime", "LastAccessTime", "LastWriteTime", "ChangeTime")] + [
                        ("FileAttributes", wintypes.DWORD)]

    # These names exist only on Windows; non-Windows type stubs omit them.
    kernel = getattr(ctypes, "WinDLL")("kernel32", use_last_error=True)
    read = kernel.GetFileInformationByHandleEx
    read.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    read.restype = wintypes.BOOL
    info = BasicInfo()
    if not read(getattr(msvcrt, "get_osfhandle")(fd), 0, ctypes.byref(info), ctypes.sizeof(info)):
        raise OSError(getattr(ctypes, "get_last_error")(), "cannot establish the source change timestamp")
    return int(info.ChangeTime)


def file_revision(path: str | Path) -> tuple[int, int, int, int, int]:
    """Identify a file revision, including same-size edits with restored mtime."""
    source = Path(path)
    stamp = source.stat()
    identity = (stamp.st_dev, stamp.st_ino, stamp.st_size, stamp.st_mtime_ns, stamp.st_ctime_ns)
    if os.name != "nt":
        return identity
    with source.open("rb") as stream:
        # NT timestamps count 100 ns intervals since 1601.
        change_ns = windows_change_time(stream.fileno()) * 100 - 11644473600000000000
        current = source.stat()
        if identity != (current.st_dev, current.st_ino, current.st_size,
                        current.st_mtime_ns, current.st_ctime_ns):
            raise OSError("File changed while establishing its revision")
    return stamp.st_dev, stamp.st_ino, stamp.st_size, stamp.st_mtime_ns, change_ns


def file_date(path: Path) -> Optional[str]:
    """Date the file was last modified (YYYY-MM-DD), or None if there is no file."""
    try:
        return datetime.date.fromtimestamp(path.stat().st_mtime).isoformat()
    except Exception:  # quiet: None is printed as an unknown date beside `present`; no date is invented
        return None


def json_updated(path: Path) -> Optional[str]:
    """Date from _meta.updated / _meta.catalog_updated of a JSON file (if present)."""
    try:
        d = _read_json(path)
        meta = d.get("_meta", {}) if isinstance(d, dict) else {}
        return meta.get("updated") or meta.get("catalog_updated")
    except Exception:  # quiet: callers fall back to file_date(); an unknown date is shown as unknown
        return None

_PKG_DIR = Path(__file__).resolve().parent           # .../src/scholion
_KNOWLEDGE_DIR = _PKG_DIR / "knowledge"


def _source_tree_root() -> Optional[Path]:
    """Root of the source tree, if the package is run from it; otherwise None.

    The marker is the VERSION file next to the src/ folder. A package installed
    through pip has no such neighbour, and this is the only reliable way to tell
    the two modes apart. `_PKG_DIR.parents[1]` cannot be taken unconditionally:
    in site-packages it points ABOVE the packages directory, that is, nowhere,
    and the profile starts being looked for there.
    """
    try:
        root = _PKG_DIR.parents[1]
    except IndexError:
        return None
    return root if (root / "VERSION").exists() else None


def user_data_dir() -> Path:
    """User data directory — for the installed-package mode.

    The order accepted for the platform: XDG on Linux, Application Support on
    macOS, ~/.scholion as the fallback for everything else.
    """
    xdg = os.environ.get("XDG_DATA_HOME")
    if xdg:
        return Path(xdg).expanduser() / "scholion"
    home = Path.home()
    if sys.platform == "darwin":
        return home / "Library" / "Application Support" / "Scholion"
    if sys.platform.startswith("linux"):
        return home / ".local" / "share" / "scholion"
    return home / ".scholion"


# ---- one reading: what does not change while one answer is being composed ----
# The radar page composes the list of systems and then one card per system, and
# each of them asked the same questions hundreds of times: is the genome
# available (891 times, each a fresh search of the genome folder), what the labs
# say (28 analyses), which copy of a reference file answers (71 083 times). The
# page took a minute (14.09.2026). Inside one reading those answers are asked
# once and handed out as copies; outside a reading nothing is remembered, so a
# test that changes a file or a stub between two calls sees the change.
import contextlib as _contextlib
import copy as _copy
import functools as _functools
import threading as _threading

_READING = _threading.local()


@_contextlib.contextmanager
def reading_session():
    """Remember the answers of `memo_in_reading` functions until the outermost reading ends."""
    depth = getattr(_READING, "depth", 0)
    if depth == 0:
        _READING.memo = {}
        _READING.resources = {}
        _READING.stack = _contextlib.ExitStack()
    _READING.depth = depth + 1
    try:
        yield
    finally:
        _READING.depth -= 1
        if _READING.depth == 0:
            _READING.memo = None
            _READING.resources = None
            _READING.stack.close()


def reading_resource(factory):
    """Borrow a context manager's value on this thread until the outer reading ends."""
    resources = getattr(_READING, "resources", None)
    if resources is None:
        return None
    if factory not in resources:
        resources[factory] = _READING.stack.enter_context(factory())
    return resources[factory]


def memo_in_reading(fn):
    """Inside a reading, compute once per arguments and return a copy; outside, just call."""
    name = f"{fn.__module__}.{fn.__qualname__}"

    @_functools.wraps(fn)
    def wrapper(*args, **kwargs):
        memo = getattr(_READING, "memo", None)
        if memo is None:
            return fn(*args, **kwargs)
        key = (name, args, tuple(sorted(kwargs.items())))
        try:
            hash(key)
        except TypeError:
            return fn(*args, **kwargs)
        if key not in memo:
            memo[key] = fn(*args, **kwargs)
        return _copy.deepcopy(memo[key])
    return wrapper


def in_reading(fn):
    """Run the function as one reading."""
    @_functools.wraps(fn)
    def wrapper(*args, **kwargs):
        with reading_session():
            return fn(*args, **kwargs)
    return wrapper


def is_installed_mode() -> bool:
    """True if the package is installed rather than run from the source tree."""
    return _source_tree_root() is None


def repo_dir() -> Path:
    """Data root. Overridden by SCHOLION_REPO_DIR.

    From the source tree — its root (the previous behaviour). From an installed
    package — the user data directory.
    """
    from . import container as _container
    bound = _container.bound_path("repo")
    if bound is not None:
        return bound
    env = os.environ.get("SCHOLION_REPO_DIR")
    if env:
        return Path(env).expanduser().resolve()
    # 0.6.0: on a workstation with several people, the active container (or the
    # one `--patient` named). Without a workstation this is None and the data
    # directory is the one it always was (task 192, P1).
    profile = os.environ.get("SCHOLION_PROFILE_DIR")
    if profile:
        return _container.registered_profile_home(Path(profile)) or _container.legacy_dir()
    active = _container.active_dir()
    if active is not None:
        return active.resolve()
    return _container.legacy_dir()


def profile_dir() -> Path:
    """Profile directory. Overridden by SCHOLION_PROFILE_DIR."""
    from . import container as _container
    bound = _container.bound_path("profile")
    if bound is not None:
        return bound
    env = os.environ.get("SCHOLION_PROFILE_DIR")
    if env:
        return Path(env).expanduser().resolve()
    return repo_dir() / "profile"


def templates_dir() -> Path:
    """Profile templates that live inside the package (used by `scholion init`)."""
    return _PKG_DIR / "templates"


# ---- layout of the data directory ---------------------------------------
# The slot names are collected here instead of being scattered through the code for a
# concrete reason: at least four independent places know them — `.gitignore`, the audit
# of staged files, the sanitiser and the hygiene test. As long as each of them carries
# the name as its own literal, renaming a directory breaks **nothing**, and that is the
# danger: the checks keep passing, they merely stop catching. This happened already —
# after a rename the old `.gitignore` excluded the profile directory under its former
# name, and personal data in the folder with the new name was not excluded at all.
#
# The layout is described in `docs/DATA-LAYOUT.md`. In short, one
# question per directory: profile/genome — what the application knows; raw — what
# arrived from outside; work — what can be recomputed; archive — what used to be.
DATA_SLOTS = ("profile", "genome", "raw", "work", "archive")
RAW_KINDS = ("lab", "sequencing", "wearables", "reference")

# Slots that are allowed to be kept on another disk. `profile/` is deliberately
# not in the list: it is small, the application writes to it constantly, and it
# is what makes the data directory a data directory.
EXTERNAL_SLOTS = ("genome", "raw", "work")


def slot_dir(name: str) -> Path:
    """Directory of a layout slot, taking external storage into account.

    Resolution order — from the most explicit to the most general:
      1. `SCHOLION_<SLOT>_DIR` — one-off runs and tests;
      2. `profile/sources.json` — the person's permanent setting;
      3. `<data directory>/<slot>` — the default.

    Why a setting in a file and not only an environment variable: the
    application is started by a double click on a shortcut, and variables from
    `.zshrc` do not reach there. A setting that works only from the terminal is
    worse than no setting — it fires every other time, and it is unclear why.
    """
    env = patient_source_env(f"SCHOLION_{name.upper()}_DIR")
    if env:
        return Path(env).expanduser().resolve()
    if name in EXTERNAL_SLOTS:
        folder = (source_config() or {}).get(name)
        if folder:
            return Path(folder).expanduser()
    return repo_dir() / name


def raw_dir(kind: Optional[str] = None) -> Path:
    """Sources: what came from outside and does not change, it is only added to."""
    base = slot_dir("raw")
    return base / kind if kind else base


def work_dir() -> Path:
    """Intermediate results. Everything here must be recomputable by a command.

    This is a definition, not a wish: a file that cannot be restored belongs not
    here but in `raw/` or `profile/`.
    """
    return slot_dir("work")


def archive_dir() -> Path:
    """Retired versions of the profile files."""
    return slot_dir("archive")


def cache_dir() -> Path:
    """Cache of the external reference databases — one for the whole application.

    This expression used to be written out in five files in a row. It takes one
    of them diverging for the cache to end up in the code tree again, where
    nobody expects it and nobody cleans it up.

    The cache does NOT follow external storage, even if `work/` has been moved to
    another disk: a disconnected disk must not break an ordinary lookup in a reference
    database. That is why the path is computed from the data directory directly.
    """
    env = patient_source_env("SCHOLION_CACHE_DIR")
    if env:
        return Path(env).expanduser()
    new_path = repo_dir() / "work" / "cache"
    old_path = repo_dir() / ".cache"
    # A move without losing what has already accumulated: as long as the old directory
    # exists and the new one does not, the old way is kept. Dropping the cache silently
    # means making the person go to the network again for what has already been fetched.
    if old_path.is_dir() and not new_path.is_dir():
        return old_path
    return new_path


# ---- what a loader has already read ----------------------------------------
# `ingest-labs` and `ingest-studies` each keep a manifest — path → mtime of every
# file they have taken — so that a second run over the same folder reads only
# what changed. Both loaders carried a private copy of this code; the copies
# were identical, which is exactly how they would have drifted.

#: Written into the manifest's `_meta` so the file explains itself to whoever
#: opens it in the profile directory next to `labs.json`.
INGEST_MANIFEST_SHAPE = ("files: absolute path -> modification time of every file this "
                         "loader has already read; a file whose mtime is unchanged is "
                         "skipped on the next run, --force reads everything again")


def ingest_manifest_path(loader: str) -> Path:
    """Where the loader `loader` («labs», «studies») remembers what it has read.

    Beside the profile, not in the application-wide cache. The manifest is a
    statement ABOUT one profile — «these files went into this labs.json» — so
    it follows the profile: a second profile has its own, and a test that pins
    a temporary profile leaves no trace in anyone else's state. Until 0.4.9 it
    lived under `cache_dir()`, and every ingest test of the suite left its
    temporary folders in the owner's real list of processed files (task 133 —
    the same class of defect as task 125, a test touching state outside its
    fixture). The base name is kept from the old location on purpose: somebody
    who goes looking for `ingest_labs_manifest.json` where it used to be finds
    the same name one directory over, not a new word to learn.
    """
    return profile_dir() / f"ingest_{loader}_manifest.json"


def _manifest_files(data: Any) -> Dict[str, float]:
    """The path → mtime table out of either shape the file has had.

    The old file WAS the table. The new one is written into the profile, and
    `write_json` stamps a `_meta` block on everything written there — so the
    table moved under `files`, where a metadata key cannot be mistaken for a
    path that was read.
    """
    if not isinstance(data, dict):
        return {}
    files = data.get("files")
    if isinstance(files, dict):
        return dict(files)
    return {k: v for k, v in data.items() if not k.startswith("_")}


def read_ingest_manifest(loader: str) -> Dict[str, float]:
    """The table, or an empty one: a manifest that will not parse costs a
    re-read of the folder, which is idempotent, not a refusal to ingest."""
    f = ingest_manifest_path(loader)
    try:
        return _manifest_files(json.loads(f.read_text(encoding="utf-8"))) if f.exists() else {}
    except Exception:                                                # noqa: BLE001
        return {}  # quiet: an empty table re-reads the folder (idempotent); nothing is skipped


def manifest_lookup(files: Dict[str, float], path: Path) -> Tuple[str, Optional[float]]:
    """The name `path` is remembered under, and the mtime remembered for it.

    The name is the resolved absolute path. It used to be whatever string the
    caller had typed, and a relative one was then resolved against the working
    directory of whoever ran the command — which is not a property of the file
    at all. The owner's manifest held 184 keys of the shape `../<folder>/<name>`
    beside 3771 absolute ones. Two different folders reached by the same
    relative name, a file of the same name and the same mtime in each, and the
    second one is skipped as «unchanged» without ever having been read. The
    equal mtime is what makes it rare; copying is what makes it possible, since
    `cp -p`, rsync and every cloud sync carry the mtime over with the bytes.

    Resolving also gives one file one name where several paths lead to it — a
    symlinked folder, a directory that is itself a symlink (`/tmp` and `/var`
    on macOS), the same disk seen under two roots.

    A key written by an earlier version is honoured once and then renamed in
    place, so nothing is re-read because of this change and the old spelling
    leaves the file on the first run that walks past that file again. The
    table is mutated for exactly that reason; the caller is the one who saves it.
    """
    try:
        key = str(path.resolve())
    except OSError:
        key = str(path)      # a symlink loop, a parent that vanished: read it again
    if key in files:
        return key, files[key]
    typed = str(path)
    if typed != key and typed in files:
        files[key] = files.pop(typed)
        return key, files[key]
    return key, None


def write_ingest_manifest(loader: str, files: Dict[str, float],
                          previous: Optional[Dict[str, float]] = None,
                          content: Optional[Dict[str, str]] = None) -> None:
    """Merge this import's changes with checkpoints from other processes."""
    with profile_write_lock():
        current = read_ingest_manifest(loader)
        before = previous or {}
        for key in before.keys() - files.keys():
            if current.get(key) == before[key]:
                current.pop(key, None)
        current.update({key: value for key, value in files.items()
                        if key not in before or before[key] != value})
        path = ingest_manifest_path(loader)
        document = {"_meta": {"shape": INGEST_MANIFEST_SHAPE, "loader": loader}, "files": current}
        if content is not None:
            hashes = read_ingest_content(loader)
            hashes.update(content)
            document["content_sha256"] = {k: v for k, v in hashes.items() if k in current}
        write_json(path, document, indent=1)
        if previous is not None:
            previous.clear()
            previous.update(files)


def read_ingest_content(loader: str) -> Dict[str, str]:
    """Optional content fingerprints added without changing legacy path entries."""
    try:
        document = json.loads(ingest_manifest_path(loader).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    hashes = document.get("content_sha256") if isinstance(document, dict) else None
    return dict(hashes) if isinstance(hashes, dict) else {}


def adopt_ingest_manifest(loader: str) -> Optional[Dict[str, Any]]:
    """Carry the manifest over from where it used to live, once.

    Runs on every ingest and does something only while the profile has no
    manifest of its own and the cache still holds the old one. Without this,
    the first run after the move would find an empty table and read every file
    in the folder as new — idempotent for the profile, but a person watching
    «files processed: 212» after years of «skipped: 212» has been told that
    something changed, and nothing did.

    The old file is copied, not moved. One manifest served every profile that
    was ever pointed at through `SCHOLION_PROFILE_DIR`, so this function cannot
    tell whose it is running for — and a test with a temporary profile is one
    such caller. Deleting is the only irreversible step here, and the price of
    not taking it is a stale file in a cache, which is what a cache is for.

    Returns what was carried over — `from`, `to`, `entries` — so the loader can
    say so in its report, or None when there was nothing to do.
    """
    new = ingest_manifest_path(loader)
    if new.exists():
        return None
    old = cache_dir() / f"ingest_{loader}_manifest.json"
    try:
        if not old.is_file():
            return None
        files = _manifest_files(json.loads(old.read_text(encoding="utf-8")))
    except Exception:                                                # noqa: BLE001
        # Unreadable where it lies: nothing to carry. The loader starts an
        # empty table and reads the folder once more, which is what it would
        # have done with that file in the old place too.
        return None  # quiet: nothing carried over; the loader re-reads the folder, which is idempotent
    write_ingest_manifest(loader, files)
    if not new.exists():
        return None
    return {"from": str(old), "to": str(new), "entries": len(files)}


def source_status() -> List[Dict[str, Any]]:
    """Where each slot lies and whether it is connected.

    An external disk gets disconnected — that is a normal state, not a failure.
    The answer "the source is not connected, <path> was expected" is one a person
    can check; silent zeros in its place are the only truly bad outcome, because
    conclusions about one's own health are drawn from them.
    """
    cfg = source_config() or {}
    out = []
    for name in DATA_SLOTS:
        path = slot_dir(name)
        # These keys are published: the list goes out as `data_layout` in
        # `scholion assistant --json`, where a reader reaches for it with `jq`. A key is
        # an identifier, and identifiers in this project are English — not because
        # English is better, but because a key nobody can type is a key nobody uses.
        out.append({
            "slot": name,
            "path": str(path),
            "connected": path.is_dir(),
            "external": bool(cfg.get(name)) or bool(patient_source_env(f"SCHOLION_{name.upper()}_DIR")),
        })
    return out


def mkdir_private(path: Path) -> Path:
    """Create a directory closed to outsiders (0700 on POSIX) and return it.

    `mkdir` gives 0755 by default: on a shared machine any other user reads the
    contents. What lies here is the profile, the genome and the query caches —
    that is, derivatives of the same medical data. The permissions are set ONLY
    on creation: an already existing directory is left alone, the person may have
    configured access deliberately.
    """
    path = Path(path)
    if path.exists():
        return path
    path.mkdir(parents=True, exist_ok=True)
    if os.name == "posix":
        try:
            os.chmod(path, 0o700)
        except OSError:
            pass
    return path


import contextlib as _contextlib
import threading as _threading

try:
    import fcntl as _fcntl
except ImportError:                                   # Windows uses msvcrt byte locking
    _fcntl = None

_msvcrt: Any
try:
    import msvcrt as _msvcrt
except ImportError:
    _msvcrt = None

#: How long to wait for a lock somebody else holds before refusing. Long enough
#: to cover an ordinary write by the other process, short enough that a person
#: gets an answer rather than a hang.
_LOCK_WAIT = 5.0


class ProfileBusy(RuntimeError):
    """Another process is writing the profile, and this one will not guess.

    On a system with `flock` the second writer simply waits its turn. Windows
    has no `flock`, and the honest choices there are two: wait on a lock this
    program takes itself, or write anyway. Writing anyway is the option that
    loses data silently — the web server and a command line each read the file,
    change one field and write it back, and whoever finishes last erases the
    other's change with no error anywhere. That is the failure this whole lock
    exists to prevent, so on the platform without `flock` the answer is to say
    so and stop.
    """


@_contextlib.contextmanager
def _native_write_lock(path: Path):
    """Bounded OS lock, released by closing the handle even after process exit."""
    import errno
    import time
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(str(path), os.O_CREAT | os.O_RDWR, 0o600)
    except OSError as exc:
        raise ProfileBusy("Cannot open the profile write lock. No change was made.") from exc
    deadline = time.monotonic() + _LOCK_WAIT
    try:
        while True:
            try:
                if _fcntl is not None:
                    _fcntl.flock(fd, _fcntl.LOCK_EX | _fcntl.LOCK_NB)
                else:
                    os.lseek(fd, 0, os.SEEK_SET)
                    _msvcrt.locking(fd, _msvcrt.LK_NBLCK, 1)
                break
            except OSError as exc:
                if exc.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                    raise ProfileBusy("Cannot acquire the profile write lock. No change was made.") from exc
                if time.monotonic() >= deadline:
                    raise ProfileBusy("The profile is being updated by another process. Try again shortly.") from exc
                time.sleep(0.05)
        yield
    finally:
        # Closing releases flock and Windows byte locks. The persistent file
        # must not be unlinked while another process may be waiting on it.
        os.close(fd)


@_contextlib.contextmanager
def _exclusive_lockfile(path: Path):
    """Windows uses an OS lock. An unsupported platform refuses stale files."""
    import time
    if _msvcrt is not None:
        with _native_write_lock(path):
            yield
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    deadline = time.monotonic() + _LOCK_WAIT
    while True:
        try:
            fd = os.open(str(path), os.O_CREAT | os.O_EXCL | os.O_RDWR, 0o600)
            break
        except OSError as exc:
            if time.monotonic() >= deadline:
                raise ProfileBusy(
                    "Cannot acquire profile write lock " + str(path)
                    + ". No change was made. If no writer is running, inspect "
                    "and remove the abandoned lock before retrying.") from exc
            time.sleep(0.05)
    try:
        os.write(fd, f"pid {os.getpid()}".encode("utf-8"))
        yield
    finally:
        os.close(fd)
        path.unlink()


_WRITE_TLOCK = _threading.RLock()
_WRITE_DEPTH = _threading.local()


@_contextlib.contextmanager
def profile_write_lock():
    """Serialize the complete read-modify-write across threads and processes."""
    depth = getattr(_WRITE_DEPTH, "n", 0)
    if not depth:
        from . import container as _container
        _container.gate()
    if not _WRITE_TLOCK.acquire(timeout=_LOCK_WAIT):
        raise ProfileBusy("The profile is being updated by another thread. Try again shortly.")
    try:
        if depth:
            _WRITE_DEPTH.n = depth + 1
            try:
                yield
            finally:
                _WRITE_DEPTH.n = depth
            return
        lock = (_native_write_lock if _fcntl is not None else _exclusive_lockfile)
        with lock(profile_dir() / ".write.lock"):
            _WRITE_DEPTH.n = 1
            try:
                yield
            finally:
                _WRITE_DEPTH.n = 0
    finally:
        _WRITE_TLOCK.release()


def write_json(path: Path, data: Any, *, indent: int = 2) -> None:
    """Write JSON so that the file is never left half written.

    A direct rewrite (`write_text`) first truncates the file and only then writes
    the contents. An interruption in the middle — and this is `labs.json` with years
    of history — leaves truncated JSON that will not parse at all on the next read.
    The order here is different: a temporary file is written NEXT TO the target (the
    same directory, therefore the same file system, therefore an atomic rename), the
    buffers are flushed to the kernel, then `os.replace`. At any moment the target
    path holds either the old version whole or the new one whole.

    The `fsync` of the directory is a separate line and a separate `except`: it
    makes the rename resistant to a power cut, but it is not supported everywhere
    (network and synchronised directories are known to respond with a refusal),
    and failing because an ADDITIONAL guarantee is impossible is not acceptable.
    """
    path = Path(path)
    from . import container as _container
    _container.gate()
    # Everything written INTO the profile carries the version of the shape it was
    # written in. Stamped here rather than at each of the dozen call sites: a
    # number applied by half the writers is worse than none, because then its
    # absence means «old» in one file and «whoever wrote this forgot» in the next.
    # Caches and knowledge files are not the profile and are left alone.
    try:
        # `.resolve()` on both sides, and it is not tidiness. `profile_dir()`
        # resolves; a path handed in by a caller does not have to. On macOS
        # `/var` and `/tmp` are symlinks to `/private/...`, so a profile
        # directory reached the ordinary way compares UNEQUAL to itself, the
        # stamp is skipped, and the file is written with no version at all —
        # silently, which defeats the entire point of having one. Caught by the
        # package's own test run on the owner's machine while the same code was
        # green on Linux, which is the third time this project has paid for that
        # difference.
        into_profile = path.parent.resolve() == profile_dir()
        if isinstance(data, dict) and into_profile:
            data = stamp_profile_schema(data)
    except Exception:                                             # noqa: BLE001
        into_profile = False  # quiet: an unstamped file reads as schema 1, the current one; the data is written whole
    if into_profile:
        # The integrity gate (task 192): a write lands in the container that was
        # read, or nowhere. Outside the try on purpose — a refusal must refuse.
        _container.on_profile_write()
    path.parent.mkdir(parents=True, exist_ok=True)
    # The temporary name is unique per THREAD as well as per process. With the pid
    # alone, two server threads writing one file raced on one temporary name: the
    # second O_EXCL failed or, worse, one thread's rename carried the other's bytes.
    tmp = path.with_name(f".{path.name}.tmp-{os.getpid()}-{_threading.get_ident()}")
    # A new file is created closed (0600). A plain `open()` would give 0644, that
    # is, after every rewrite the lab history would become readable by any user of
    # the machine. For an existing file the mode is preserved: it is not the
    # business of a write to change the permissions the person set themselves.
    try:
        keep = os.stat(path).st_mode & 0o7777
    except OSError:
        keep = None
    try:
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=indent)
            f.flush()
            os.fsync(f.fileno())
        if keep is not None:
            os.chmod(tmp, keep)
        # Windows can refuse an atomic replacement while another process has
        # the previous file open for reading. Keep the complete temporary file
        # and retry short sharing conflicts; a lasting refusal still fails.
        import time
        for attempt in range(6):
            _container.gate()
            try:
                os.replace(tmp, path)
                break
            except PermissionError as exc:
                if getattr(exc, "winerror", None) not in (5, 32, 33) or attempt == 5:
                    raise
                time.sleep(0.02 * 2 ** attempt)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    try:
        dfd = os.open(str(path.parent), os.O_RDONLY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)
    except OSError:
        pass


_JSON_CACHE: Dict[str, Any] = {}   # str(path) -> (file witness, data)


def _read_json(path: Path) -> Dict[str, Any]:
    """Read JSON with invalidation by nanosecond timestamps, size and identity.

    The cache lives as long as the file has not changed on disk. That way the application
    always returns the ACTUAL data of the source (after edits from the UI, from a parallel
    branch or by hand) — without requiring a restart, without re-reading it on every request.
    """
    try:
        stamp = path.stat()
        witness = (stamp.st_mtime_ns, stamp.st_ctime_ns, stamp.st_size,
                   stamp.st_dev, stamp.st_ino)
    except (FileNotFoundError, NotADirectoryError):
        return {}
    key = str(path)
    hit = _JSON_CACHE.get(key)
    if hit is not None and hit[0] == witness:
        return hit[1]
    with path.open(encoding="utf-8") as f:
        data = json.load(f)
    _JSON_CACHE[key] = (witness, data)
    return data


# ---- the version of the profile format -----------------------------------
#: The version the code in this build writes and understands.
#:
#: Raised only when a file's SHAPE changes in a way an older build would read
#: wrongly — a renamed field, a changed nesting, a unit that now means something
#: else. Adding a field nobody reads yet is not a new version.
PROFILE_SCHEMA = 1

#: Where the number lives. The prose describing a file's layout used to live
#: under the same key, and the two are not the same thing: one is for a person
#: reading the file, the other is for code deciding whether it may read it at
#: all. The prose moved to `_meta.shape`.
_SCHEMA_FIELD = "schema"


def _profile_meta(data: Dict[str, Any]) -> Dict[str, Any]:
    """The metadata block, under either spelling.

    `pharmacogenomics.json` shipped with `meta` while every other profile file
    used `_meta`. Both are accepted on read — a file already on somebody's disk
    is not going to rename itself — and `_meta` is what gets written.
    """
    for key in ("_meta", "meta"):
        v = data.get(key)
        if isinstance(v, dict):
            return v
    return {}


def profile_meta(data: Dict[str, Any]) -> Dict[str, Any]:
    """The metadata block of a profile file, under either spelling.

    Public because callers outside this module need it and were reaching for
    `data["meta"]` directly — which is the older spelling, so a file written with
    `_meta` came back empty and a missing subject id was printed as «subject ?».
    """
    return _profile_meta(data)


def profile_is_synthetic() -> bool:
    """Is the profile now loaded a fictional person rather than somebody's own data?

    `scholion init --demo` writes `synthetic: true` into every file it lays down.
    Asking any one of them is enough, and pharmacogenomics.json is the file the
    subject id lives in. The answer travels to the interface so that the demo says
    so on every screen: on the first pass the only sign of it was the string
    «DEMO-0001» in the header, which reads like a laboratory accession number, and
    a reader who takes it for their own is exactly who this project must not fail.
    """
    try:
        return bool(_profile_meta(pharmacogenomics()).get("synthetic"))
    except Exception:                                        # noqa: BLE001
        # That one file would not read. `False` here was «this is your own
        # data» said of a demonstration whose badge could not be looked up —
        # the one direction this answer must not fail in. The other files
        # carry the same mark, and `subject` reads them one by one.
        from . import subject as _subject
        return _subject.profile_subject() == "demo"


def profile_schema_of(data: Dict[str, Any]) -> int:
    """The version a profile file declares. An undeclared file is version 1.

    Silence means «written before the number existed», which is exactly version
    1 — every file this project has ever written. Treating it as unknown and
    refusing would lock every existing user out of their own data on upgrade.
    """
    v = _profile_meta(data).get(_SCHEMA_FIELD)
    if isinstance(v, bool):          # a stray `true` is not a version
        return 1
    if isinstance(v, int) and v > 0:
        return v
    if isinstance(v, str) and v.strip().isdigit():
        return int(v.strip())
    return 1                          # prose, absent, or nonsense — the original shape


class ProfileFromTheFuture(RuntimeError):
    """A profile file written by a newer build than this one.

    Raised rather than shrugged off. The alternative is reading a shape the code
    does not know with rules that no longer apply — silently, on somebody's
    medical history, with no symptom until a number comes out wrong. Refusing
    names the file and the two versions; the person can update or keep a copy.
    """


def read_profile_json(path: Path) -> Dict[str, Any]:
    """Read one file of the profile, checking that this build may read it.

    Migration forward has nothing to do yet: version 1 is the only shape that
    has ever existed. The point of the check is the other direction — a file
    from a newer build must not be read by an older one. That direction cannot
    be added retroactively: by the time there is a version 2, the builds that
    would need to refuse it are already installed.
    """
    data = _read_json(path)
    if not data:
        return data
    found = profile_schema_of(data)
    if found > PROFILE_SCHEMA:
        raise ProfileFromTheFuture(
            f"{path.name} declares profile schema {found}; this build understands "
            f"{PROFILE_SCHEMA}. It was written by a newer version of Scholion. "
            f"Update, or keep this file aside — reading it here would apply rules "
            f"that no longer describe it.")
    return data


def stamp_profile_schema(data: Dict[str, Any]) -> Dict[str, Any]:
    """Put the current version into a structure about to be written to the profile.

    In place and idempotent. Called by the writers rather than left to each of
    them to remember, because a stamp applied by half the writers is worse than
    none: it makes the absence of a number meaningful in one file and accidental
    in the next.
    """
    if not isinstance(data, dict):
        return data
    meta = data.get("_meta")
    if not isinstance(meta, dict):
        legacy = data.get("meta")
        meta = dict(legacy) if isinstance(legacy, dict) else {}
        data["_meta"] = meta
        data.pop("meta", None)
    meta[_SCHEMA_FIELD] = PROFILE_SCHEMA
    # The build that wrote it, beside the shape it was written in. Without it a
    # release's «re-run the import» stays a request in a journal: nothing could
    # tell which of a person's files were written before that release (13.09.2026).
    try:
        from . import __version__ as _engine
        if _engine:
            meta["engine"] = _engine
    except Exception:                                             # noqa: BLE001
        pass  # quiet: only the build label is left out of _meta; the data itself is written unchanged
    return data


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


# ---- multilingual fields in the knowledge base ----------------------------
# A curated field may hold either a plain string or a per-language map:
#
#     "why": "the marker is out of range"
#     "why": {"en": "the marker is out of range", "ru": "показатель вне коридора"}
#
# Resolution falls back to the LANGUAGE OF THE SOURCE rather than to a key or an
# empty string: a phrase that exists only in Russian is printed in Russian inside
# an English report. That is deliberate. The alternative — printing nothing, or an
# identifier — hides a fact from someone reading about their own health, and a
# sentence in the wrong language is a far smaller problem than a missing one.
#
# The same rule scales past two languages: the catalogue of markers is not, and
# cannot be, exhaustive, so entries will keep arriving in whatever language their
# source spoke.
#
# Names of markers, units and other values that came from a person's own document
# are NOT in this list. They are printed as they were written — otherwise the
# report stops matching the paper the person is holding.
# The split is not "which fields hold text" but "who reads them".
#
# A field PRINTED TO THE PERSON is multilingual — it is the project speaking to
# someone about their health, and they should hear it in their language.
#
# A field that is a NOTE TO WHOEVER MAINTAINS THE FILE (`purpose`, `schema`,
# `generated`, `how_to_use`) is a comment that happens to live inside JSON. Like
# any comment in this project it is written in English and stays a plain string:
# making it multilingual would double the upkeep of text no user ever sees.
LOCALIZABLE_FIELDS = {
    # explanations and verdicts
    "note", "why", "reason", "action", "advice", "caveat", "comment",
    "interpretation", "patient_summary", "recommendation", "evidence_note", "validity_note",
    "limitations", "evidence_reason", "allele_note",
    "comparator", "study_scope", "study_summary", "study_allele", "measurement_context",
    "comparison_design", "gene_mapping_note", "normality_note", "direction_text", "genotype_label", "outcome_label", "applicability_note",
    "meaning", "effect", "mechanism", "manage", "claim", "effect_size", "context",
    "low_dose_note", "pharmacologic_dose", "verdict_rule", "population_caveat",
    "not_a_cpic_drug_pair", "guidance_gap_reason", "report_rule_note", "units_note",
    "would_close", "why_named_not_taken",
    "assembly_secondary_note", "assembly_secondary_open", "applies_to_sex_note",
    "zygosity_note", "loinc_note", "common_pitfalls", "hypothesis", "evidence",
    "text", "rule", "summary", "description", "condition_label",
    # Separate reference catalogue fields, never personal readings or findings.
    "reading", "possible_influence", "gene_function",
    # A phrase keyed by GENOTYPE STATE (system_gene_panels.json): `text` there is
    # not one language map but three — `text.absent`, `text.het`, `text.hom` —
    # each an author's sentence in both languages. The state names are curated
    # fields for that reason, and `_localize_tree` walks into a curated field
    # that turned out to be a container rather than leaving its maps raw.
    "absent", "het", "hom",
    # `hemi` is the fourth state (a man's single X, task 205 B), and the OTC
    # wording of the amino acid carrier classes is keyed by sex and by the
    # variant's class (task 205 F): each leaf is a sentence in both languages.
    "hemi", "male", "female", "sex_unknown", "pathogenic", "likely_pathogenic",
    # Why a system's genetic list is empty (system_gene_panels.json `_meta`,
    # system_disease_terms.json per system): a sentence the reader sees on the
    # card, so it is written in both languages since 12.09.2026 — the audit
    # found it printed in English inside a Russian card.
    "why_empty",
    # Task 200: the sentence of a correction route, what counts as a change when
    # it is rechecked, and what a load would reveal. All three are the product's
    # own prose in both languages, written beside the rule they belong to.
    "because", "what_counts_as_change", "what_it_reveals",
    # Task 199 F: why a panel is not on the radar — a sentence at the top of its card.
    "why_no_domain",
    # The legend of evidence levels (evidence_levels.json, task 199): the short
    # name of a level, what stands behind it, and what the product says at it.
    "short", "full", "says",
    # names and headings shown on screen
    "label", "display_name", "name", "title", "category", "phenotype",
    "suggest", "specialist", "source", "class", "nutritional_dose", "forms",
    "one_line", "melatonin", "metabolic", "pk",
    # Explicit bilingual display wording in goals/focus is resolved by their
    # dedicated readers; numeric target objects and raw observations stay intact.
    "best", "target", "headline", "cap", "tlabel", "year", "a_label", "b_label",
    # Unit labels in knowledge belong to the product. The resolver does not run
    # on labs, metrics or wearable observations; their original units survive.
    "unit",
}

# Deliberately NOT localizable, even though they are printed. Code compares these
# values literally — `quality_label` is ranked by `_QRANK`, `level` picks an icon,
# `severity` orders interactions. A translated value silently stops matching, and
# the failure is invisible: the ranking simply comes out wrong. A printed string
# that is also a key belongs in the message catalogue as a rendering of the key,
# never as a translation of the value.
COMPARED_NOT_TRANSLATED = {"quality_label", "level", "severity", "cpic_level",
                           "flag", "direction", "status", "verdict"}


def _localized(value: Any, lang: str) -> Any:
    """A per-language map → one string. Anything else is returned untouched."""
    if not isinstance(value, dict) or not value:
        return value
    # A language map is two-letter keys AND text values. Keys alone are not
    # enough: `{"ab": 1, "cd": 2}` is a lookup table that happens to have short
    # keys, and resolving it would replace a structure with one of its numbers.
    if not all(isinstance(k, str) and len(k) == 2 and k.isalpha() and isinstance(v, str)
               for k, v in value.items()):
        return value                      # an ordinary nested object, not a language map
    if lang in value:
        return value[lang]
    from .i18n import DEFAULT
    if DEFAULT in value:
        return value[DEFAULT]
    return next(iter(value.values()))     # the language of the source


# Objects whose KEYS are data and whose VALUES are prose: `alternatives` is keyed
# by the name of the alternative, `confidence_modifiers` by a ClinVar review
# status. A field-name rule cannot reach inside them — the field name is the
# datum. So the container is named instead, and every value inside it is
# resolved. Without this the text renders raw, and the failure is silent for
# whoever added a new alternative.
# `convert_refused` joins them: its keys are the unit surfaces a form may print
# (data — «mg/dL», «мг/дл») and its values are the sentence explaining why that
# unit cannot be converted. A field-name rule cannot reach inside a map keyed by
# data, which is what this set is for.
LOCALIZABLE_CONTAINERS = {"alternatives", "confidence_modifiers", "review_status",
                          "convert_refused", "patient_gene_roles", "genotypes",
                          # Task 200, keyed by a name the code compares and a
                          # phrase the reader sees: the chain links of a system,
                          # the routes protein arrives by, what each route state
                          # means, the load tests and the classes of what a
                          # genotype says about a route.
                          "links", "routes", "load_tests", "route_classes", "source_passport"}

# A language map whose values are STRUCTURE, not prose: `labels` in the marker
# dictionary holds, per language, a marker's display name together with the
# substrings that recognise it on a form. It must not go through `_localized` —
# that would collapse the whole per-language object down to one language's, and
# the parser would then look for Russian names only when the output language
# happens to be Russian. Reading it is the job of `marker_rules` (all languages at
# once, because a form does not know what the output language is) and
# `marker_display` (one language, with fallback).
#
# It is named here so that the audit of stray language maps can tell «resolved by
# a dedicated accessor» from «forgotten, and will print raw into a report». Being
# on this list is a claim that something reads the field deliberately.
# A phenotype code is two letters (RM, UM, PM) and so is a language code (en, ru):
# by shape alone they are indistinguishable, and `guidance_gaps`, keyed by
# phenotype, reads to the language audit as a map of translations. It is declared
# structural here — its values are objects, and the audit walks INTO them, so the
# prose inside still has to sit in a curated field.
# Diploid letter pairs are data keys too; personal_meaning reads their prose.
STRUCTURAL_LANGUAGE_MAPS = {"labels", "guidance_gaps", "genotypes"}


def _localize_tree(node: Any, lang: str) -> Any:
    if isinstance(node, dict):
        out: Dict[str, Any] = {}
        for k, v in node.items():
            # Clinical mechanism support requires both translations; ordinary
            # labels retain their fallback policy. Check before collapsing the map.
            supported_prose = (k == "note" and node.get("level") in ("high", "moderate", "low", "unknown")) or (k == "why" and "gene_role_basis" in node)
            supported_prose = supported_prose or (k == "effect" and "severity" in node) or (k == "manage" and "manage_basis" in node)
            supported_prose = supported_prose or (k == "why" and "labs" in node)
            if (k == "mechanism" or supported_prose) and isinstance(v, dict) and any(c in v for c in ("en", "ru")):
                if not all(isinstance(v.get(c), str) and v[c].strip() for c in ("en", "ru")):
                    out[k] = None
                    continue
            if k in LOCALIZABLE_FIELDS:
                # A curated field that holds a structure rather than a map —
                # `text` keyed by genotype state — is walked into, so the
                # phrases inside it are resolved instead of printing raw.
                out[k] = _localized(v, lang)
                if isinstance(out[k], dict):
                    out[k] = _localize_tree(out[k], lang)
            elif k in LOCALIZABLE_CONTAINERS and isinstance(v, dict):
                out[k] = {kk: _localized(vv, lang) for kk, vv in v.items()}
            else:
                out[k] = _localize_tree(v, lang)
        return out
    if isinstance(node, list):
        return [_localize_tree(v, lang) for v in node]
    return node


def knowledge_dir_local() -> Path:
    """Where a REFRESHED copy of a knowledge file lives, on this machine.

    The bundled `knowledge/` travels inside the package and is, after a
    `pip install`, usually read-only (site-packages) and replaced wholesale by
    the next upgrade. A catalogue refreshed from its upstream must therefore land
    beside the person's own data, not inside the wheel — otherwise «update the
    reference base» would mean «reinstall the program», and an upgrade would
    silently discard the refresh.
    """
    return repo_dir() / "knowledge"


_STAMP_CACHE: Dict[Tuple[str, int], Optional[str]] = {}


def knowledge_metadata(path: Path) -> Dict[str, Any]:
    """Read a leading metadata object without decoding a large reference body."""
    with path.open(encoding="utf-8") as stream:
        prefix = stream.read(65536)
    match = re.match(r'^\s*\{\s*"_meta"\s*:\s*', prefix)
    if match:
        try:
            metadata, _ = json.JSONDecoder().raw_decode(prefix, match.end())
            if isinstance(metadata, dict):
                return metadata
        except ValueError:
            pass
    value = json.loads(path.read_text(encoding="utf-8"))
    return (value.get("_meta") or {}) if isinstance(value, dict) else {}


def _knowledge_stamp(path: Path) -> Optional[str]:
    """The date a reference file says it was made — its import date or its curation date.

    Read once per (path, mtime): a knowledge file can run to megabytes, and this is
    asked every time a name is resolved while a local copy exists.
    """
    try:
        key = (str(path), path.stat().st_mtime_ns)
    except OSError:
        return None
    if key in _STAMP_CACHE:
        return _STAMP_CACHE[key]
    stamp = None
    try:
        meta = knowledge_metadata(path)
        imported_value = meta.get("imported")
        imported: Dict[str, Any] = imported_value if isinstance(imported_value, dict) else {}
        for c in (imported.get("fetched"), meta.get("fetched"), meta.get("updated"),
                  meta.get("catalog_updated")):
            if isinstance(c, str) and len(c) >= 10 and c[4] == "-" and c[7] == "-":
                stamp = c[:10]
                break
    except (OSError, ValueError, AttributeError):
        stamp = None
    _STAMP_CACHE[key] = stamp
    return stamp


@memo_in_reading
def knowledge_precedence(name: str) -> Dict[str, Any]:
    """Which copy of a reference file answers, and why — the one decision, stated.

    The local copy used to win by EXISTING. After `pip install --upgrade` a newer
    bundled copy then lost to a months-old local import, and nothing said so
    (13.09.2026). Now the newer stamp answers; a local copy with no stamp keeps
    the old precedence, and says that it could not be compared.
    """
    local = knowledge_dir_local() / name
    try:
        has_local = local.is_file()
    except OSError:
        has_local = False
    bs = _knowledge_stamp(_KNOWLEDGE_DIR / name)
    if not has_local:
        return {"answers": "bundled", "why": "no_local", "local_stamp": None, "bundled_stamp": bs}
    ls = _knowledge_stamp(local)
    if ls and bs and bs > ls:
        return {"answers": "bundled", "why": "bundled_newer", "local_stamp": ls, "bundled_stamp": bs}
    return {"answers": "local", "why": "local_newer" if (ls and bs) else "unstamped",
            "local_stamp": ls, "bundled_stamp": bs}


def knowledge_path(name: str) -> Path:
    """The file that answers for a knowledge name: the newer of a local refresh and the bundle.

    A local refresh is written by an import from the upstream source and stamped
    with its date; the bundled copy carries the date it was curated. The newer
    stamp wins — see `knowledge_precedence` — and `sources` prints which copy
    answered and why, so the precedence is visible rather than inferred.
    """
    if knowledge_precedence(name)["answers"] == "local":
        return knowledge_dir_local() / name
    return _KNOWLEDGE_DIR / name


def knowledge_is_local(name: str) -> bool:
    return knowledge_path(name) != _KNOWLEDGE_DIR / name


def write_knowledge_local(name: str, data: Any) -> Path:
    """Write a refreshed knowledge file to the LOCAL copy, next to the profile.

    Never into the package: see `knowledge_dir_local`. The write goes through
    `write_json`, so it is atomic — a knowledge file half-written by an
    interrupted import would be a reference base that fails to parse.
    """
    p = knowledge_dir_local() / name
    write_json(p, data)
    _KB_CACHE.clear()
    return p


_KB_CACHE: Dict[str, Any] = {}


def _read_knowledge(name: str) -> Dict[str, Any]:
    """A knowledge file with its curated fields resolved to the current language.

    Resolution happens once, here, rather than at every place that renders a
    field. Two dozen call sites would each have to remember the rule, and the one
    that forgot would print a raw `{'en': …, 'ru': …}` into a report.
    """
    from .i18n import lang as _lang
    path = knowledge_path(name)
    code = _lang()
    if name in ("cpic_drug_gene.json", "cpic_pairs.json"):
        from . import variant_annotations
        overlay = variant_annotations.cpic_override(name)
        if overlay is not None:
            token = variant_annotations.catalogue_metadata().get("accepted_preview")
            cache_key = f"{path}|{code}|reference-overlay"
            hit = _KB_CACHE.get(cache_key)
            if hit is not None and hit[0] == token:
                return hit[1]
            localized = _localize_tree(overlay, code)
            _KB_CACHE[cache_key] = (token, localized)
            return localized
    try:
        mt = path.stat().st_mtime
    except (FileNotFoundError, NotADirectoryError):
        return {}
    key = f"{path}|{code}"
    hit = _KB_CACHE.get(key)
    if hit is not None and hit[0] == mt:
        return hit[1]
    data = _localize_tree(_read_json(path), code)
    _KB_CACHE[key] = (mt, data)
    return data


# ---- reference data (knowledge/) -----------------------------------------
def cpic_kb() -> Dict[str, Any]:
    return _read_knowledge("cpic_drug_gene.json")


def test_rules() -> Dict[str, Any]:
    return _read_knowledge("test_rules.json")


def med_classes() -> Dict[str, Any]:
    """Public drug→class dictionary (for class-based rules). Not personal."""
    return _read_knowledge("med_classes.json")


def drug_interactions() -> Dict[str, Any]:
    """Public database of drug interactions by class. Not personal."""
    return _read_knowledge("drug_interactions.json")


def goal_targets() -> Dict[str, Any]:
    """Targets a clinical association has published, with the citation attached.

    Separate from `lab_markers.json` on purpose: that file holds reference
    INTERVALS, which say where most of a population sits. A target says where a
    body of physicians has argued a value should be brought, for a named
    population and a stated reason. The two disagree often — LDL-C sits inside
    the laboratory range at values every cardiology guideline calls too high —
    and a file that mixed them would make the difference impossible to show.
    """
    return _read_knowledge("goal_targets.json")


def longevity_directions() -> Dict[str, Any]:
    """Curated directions of longevity alleles — which allele the primary source
    calls favourable. Public reference data; it contains nobody's genotypes."""
    return _read_knowledge("longevity_directions.json")


def loci() -> Dict[str, Any]:
    """rsID → GRCh38 coordinate. The one place in this project where a position
    may be asserted; everything else asks here."""
    return _read_knowledge("loci.json")


def loinc_index() -> Dict[str, str]:
    """LOINC code → marker key, built from what the base actually carries.

    Task 60/21. A FHIR `Observation` names its analyte by LOINC code, so the
    reverse direction is what an import needs — and it did not exist. Built here
    rather than stored, because a second copy of a mapping drifts from the first.

    It is deliberately small: 33 of 408 markers carry a code today. That is the
    honest denominator, and `scholion sources` prints it as a fraction rather
    than letting the presence of an index imply completeness. A code arrives per
    marker with medical verification, or through the local overlay as a proposal
    somebody confirms — never from a guess, because a wrong code silently binds
    an incoming value to the wrong analyte.
    """
    out: Dict[str, str] = {}
    for key, meta in (lab_test_meta().get("tests") or {}).items():
        code = (meta or {}).get("loinc")
        if code:
            out[str(code)] = key
        # A LOINC code is not one per analyte: the same substance has a different
        # code by material and by method, and a dictionary that holds one code
        # per marker cannot place the others. Measured on a real bundle: four of
        # its unplaced observations were analytes this dictionary knows, under a
        # code it does not — glucose in whole blood against glucose in plasma,
        # LDL measured directly against LDL calculated.
        #
        # Every additional code carries its own `why`: the two are the same
        # measurement, or they are not, and that decision is medical. Whole blood
        # and plasma differ by about a tenth — pairing them «because the name
        # matches» would put a systematic error into somebody's series, which is
        # the one thing this index exists to prevent.
        for extra in (meta or {}).get("loinc_also") or []:
            if isinstance(extra, dict) and extra.get("code") and extra.get("why"):
                out.setdefault(str(extra["code"]), key)
    try:
        from . import markers_local as _ml
        for k, spec in (_ml.confirmed_markers() or {}).items():
            if spec.get("loinc"):
                out.setdefault(str(spec["loinc"]), k)
    except Exception:  # quiet: an unindexed code is skipped by name as loinc_not_in_catalogue, never stored
        pass
    return out


def loinc_coverage() -> Dict[str, Any]:
    """How much of the dictionary is reachable by LOINC code, as a fraction."""
    markers = lab_markers().get("markers") or {}
    idx = loinc_index()
    return {"coded": len(idx), "markers": len(markers),
            "pct": round(100.0 * len(idx) / len(markers), 1) if markers else 0.0}


def lab_test_meta() -> Dict[str, Any]:
    """Per-test metadata: biomaterial, tier, whether the test is taken fasting, LOINC.

    Read by the laboratory engine to know what a threshold PRESUMES about the
    draw. The base recorded «fasting: true» for years while the engine applied
    fasting thresholds to any measurement whatever the hour — the fact was held
    and never compared.
    """
    return _read_knowledge("lab_test_meta.json")


def markers_overlay_path() -> Path:
    """Where locally added marker entries live: beside the profile, in the profile.

    A separate file, never the shipped one. The overlay is how the dictionary
    grows from the person in front of it without the build lying about what it
    ships: an entry here is theirs until somebody reviews it, and an upgrade
    cannot silently overwrite or silently keep it.

    Until 0.5.5 it lived in `<data root>/knowledge/`, and the data root of a
    source checkout is the checkout itself: a proposal a model made about one
    person's form was written into the repository's root, kept out of git by one
    line of `.gitignore` and nothing else, and shared by every profile the same
    tree was pointed at with SCHOLION_PROFILE_DIR (task 177). Inside the profile
    it belongs to one person, travels with that person's data, and is behind the
    three guards every profile file is behind.
    """
    return profile_dir() / "lab_markers.local.json"


def markers_overlay_read_path() -> Path:
    """The overlay to read: the profile's own, or — until the first write — the one
    an earlier version left at the data root, so no proposal is lost by the move."""
    own = markers_overlay_path()
    legacy = knowledge_dir_local() / "lab_markers.local.json"
    return own if own.is_file() or not legacy.is_file() else legacy


def lab_markers() -> Dict[str, Any]:
    """Public dictionary for recognising lab markers, plus locally added entries.

    The overlay is MERGED, not substituted: a local file replacing the shipped
    dictionary would quietly drop four hundred markers to add one. Each merged
    entry keeps its `status` — `proposed` or `confirmed` — and every consumer that
    makes a claim about a value has to look at it.

    `proposed` exists because of what it prevents. When a row on a form matches no
    marker, the honest repair is a new dictionary entry; but an entry drafted from
    a single form, by a model or by a person in a hurry, is a guess about what the
    row means and what corridor belongs to it. Until a person confirms it the
    value is READ, STORED and SHOWN — it is not lost, which was the defect — and
    no statement of «above normal» is made on it. The same shape as
    `ref_sex_unknown`: keep the number, withhold the claim.
    """
    base = _read_knowledge("lab_markers.json")
    p = markers_overlay_read_path()
    try:
        if not p.is_file():
            return base
        extra = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return base
    from .i18n import lang as _lang
    merged = dict(base)
    markers = dict(base.get("markers") or {})
    for key, spec in (extra.get("markers") or {}).items():
        if key in markers:
            # A shipped proposal can be confirmed for THIS profile only. No
            # local names, units or bounds can shadow the shipped rule, and a
            # changed rule needs a new confirmation after an upgrade.
            raw = _read_knowledge_raw("lab_markers.json").get("markers", {}).get(key)
            if (markers[key].get("status") == "proposed" and spec.get("status") == "confirmed"
                    and spec.get("confirmed_rule") == raw):
                markers[key] = {**markers[key], "status": "confirmed"}
            # A local entry never overwrites a shipped one. The shipped
            # dictionary is reviewed; silently shadowing it from a file nobody
            # reviewed is how a curated base stops being curated.
            continue
        spec = _localize_tree(spec, _lang())
        spec.setdefault("status", "proposed")
        markers[key] = spec
    merged["markers"] = markers
    return merged


def proposed_markers() -> Dict[str, Any]:
    """Locally added entries that no person has confirmed yet."""
    return {k: v for k, v in (lab_markers().get("markers") or {}).items()
            if isinstance(v, dict) and v.get("status") == "proposed"}


def marker_rules(spec: Dict[str, Any], field: str) -> List[str]:
    """One recognition rule of a marker, gathered across every language it has.

    A form is printed in one language, so the other language's substrings simply
    do not occur in it — which is why matching all of them at once is safe and why
    it is also the only thing that works: the dictionary does not know in advance
    which language the next form will arrive in, and asking the caller to guess
    would put a language detector in front of every parse.

    Order is preserved per language so that the longest-name rule downstream keeps
    behaving the way it did when the lists were flat.
    """
    labels = spec.get("labels") or {}
    out: List[str] = []
    for lang in labels:
        vals = (labels.get(lang) or {}).get(field) or []
        out.extend(v for v in vals if isinstance(v, str))
    return out


def unit_table() -> Dict[str, Any]:
    """Labels for units, keyed by UCUM code (knowledge/units.json)."""
    return _read_knowledge("units.json").get("units", {})


def lab_comparator(sign: str) -> str:
    """Keep strict and inclusive bounds distinct across report layouts."""
    return {"≤": "<=", "≥": ">=", "не более": "<=", "не менее": ">=",
            "менее": "<", "более": ">"}.get(sign, sign)


@memo_in_reading
def unit_identity(surface: str) -> str:
    """Resolve a recorded label to an unambiguous unit without converting values."""
    if not surface or surface in unit_table():
        return surface
    normalized = _norm_unit(surface)
    raw = _read_json(knowledge_path("units.json")).get("units", {})
    matches = [key for key, spec in raw.items() if any(
        _norm_unit(spelling) == normalized for spelling in
        [key, *(spec.get("label") or {}).values(), *(spec.get("synonyms") or [])]
        if isinstance(spelling, str))]
    return matches[0] if len(matches) == 1 else surface


def unit_label(code: str, default: str = "") -> str:
    """What to print for a UCUM code, in the current output language.

    The code is the identity and the label is the rendering — which is why a
    marker's `unit` is `mmol/L` in every language and reads «ммоль/л» only on the
    way to a Russian screen. An unknown code prints as itself: a bare code beside
    a number is ugly and obvious, whereas an empty string is a number with no unit
    at all, and that is a number nobody can check.
    """
    entry = unit_table().get(unit_identity(code)) or {}
    lbl = entry.get("label")
    if isinstance(lbl, str) and lbl:
        return lbl                       # already resolved by _read_knowledge
    return code or default


def _norm_unit(s: str) -> str:
    """A unit string as written by a human, made comparable.

    Case and spacing vary between labs and between keyboards; the identity of the
    unit does not. µ and мк are NOT folded together — one is a Greek letter in a
    Latin string and the other two Cyrillic letters, and both appear in real
    forms, so both are listed instead of being guessed at.
    """
    for sp in (" ", " ", " ", " "):
        s = s.replace(sp, "")
    return s.strip().casefold()


def resolve_unit(spec: Dict[str, Any], given: str) -> Dict[str, Any]:
    """Can this value be stored under this marker, and multiplied by what?

    Returns `{"ok": True, "factor": …, "canonical": …}`, or `{"ok": False}` with
    the units that WOULD be accepted. The list matters as much as the refusal: an
    error that says only «unknown unit» leaves a person guessing at spelling,
    which is how a wrong unit gets typed a second time and accepted.

    The reason this exists at all: thresholds are stored in the canonical unit
    without naming it — glucose ≥ 5.6 means mmol/L — so a value arriving in mg/dL
    and stored as written is compared against arithmetic that belongs to somebody
    else. Nothing errors; the person is simply told the wrong thing, in a document
    that goes to their doctor.
    """
    canonical = spec.get("unit") or ""
    units = dict(spec.get("units") or {})
    # A CONFIRMED local unit form joins the gate; a proposed one deliberately
    # does not. A wrong marker entry costs a wrong corridor; a wrong factor costs
    # a wrong NUMBER, so nothing multiplies a value until a person has vouched
    # for the multiplier. The proposal travels in the refusal instead.
    try:
        from . import markers_local as _ml
        units.update(_ml.confirmed_units(spec.get("key") or spec.get("_key") or ""))
    except Exception:  # quiet: a unit not loaded is refused (ok False + accepted list), never converted
        pass
    g = _norm_unit(given or "")
    if not g:
        return {"ok": False, "canonical": canonical, "accepted": _accepted_units(spec),
                "reason": "no unit given"}

    # A unit refused deliberately answers with its reason. Silence here would send
    # the person looking for a spelling mistake in a spelling that is correct —
    # HbA1c in mmol/mol is a real unit, it simply cannot be converted by a factor.
    for surface, why in (spec.get("convert_refused") or {}).items():
        if _norm_unit(surface) == g:
            return {"ok": False, "canonical": canonical, "accepted": _accepted_units(spec),
                    "reason": why}

    # A unit that converts by a FORMULA rather than by a factor. HbA1c is the
    # case: the IFCC scale (mmol/mol) and the NGSP scale (%) are related by
    # `% = 0.09148 × mmol/mol + 2.152`, the NGSP master equation — affine, not
    # proportional. Multiplying 48 mmol/mol by anything gives the wrong number;
    # the right one is 6.5 %.
    #
    # It carries an `offset`, and every caller has to apply it. That «has to» is
    # the dangerous part: a caller reading only `factor` would store 48 as 48 %,
    # which is not a refusal but a silently wrong diabetic reading. So nothing
    # calls this and does the arithmetic itself any more — `convert_to_canonical`
    # below is the one place the law lives, and both entry points go through it.
    for surface, rule in (spec.get("convert_affine") or {}).items():
        if _norm_unit(surface) == g:
            return {"ok": True, "factor": float(rule["k"]), "offset": float(rule["b"]),
                    "affine": True, "canonical": canonical,
                    "note": rule.get("source")}

    # `convert` first, then `units`: the conversion table is written for typed
    # input and carries the full constants, while `units` exists for the parser
    # and rounds where a form's own precision makes rounding harmless.
    for source in (spec.get("convert") or {}, units):
        for surface, factor in source.items():
            if _norm_unit(surface) == g:
                return {"ok": True, "factor": float(factor), "offset": 0.0,
                        "canonical": canonical}

    if canonical and g == _norm_unit(canonical):
        return {"ok": True, "factor": 1.0, "offset": 0.0, "canonical": canonical}
    entry = (_read_knowledge_raw("units.json").get("units", {}).get(canonical) or {})
    labels = entry.get("label") or {}
    spellings = list(labels.values()) if isinstance(labels, dict) else []
    spellings.extend(entry.get("synonyms") or [])
    if any(isinstance(v, str) and _norm_unit(v) == g for v in spellings):
        return {"ok": True, "factor": 1.0, "offset": 0.0, "canonical": canonical}

    return {"ok": False, "canonical": canonical, "accepted": _accepted_units(spec),
            "reason": "unit not recognised"}


def convert_to_canonical(spec: Dict[str, Any], given: str, value: float) -> Dict[str, Any]:
    """A value in whatever unit it arrived in → the marker's canonical unit.

    THE ONE PLACE THE ARITHMETIC LIVES, and it exists because there are now two
    laws instead of one. Almost every unit converts by a factor; HbA1c in mmol/mol
    converts by `% = 0.09148 × mmol/mol + 2.152`, which is affine. A caller that
    knew only about factors and met the second law would multiply 48 by 1.0 and
    store 48 %, and nothing would error — the person would simply be told they
    have a catastrophic HbA1c. That is not a hypothetical failure mode; it is the
    same shape as the mg/dL glucose defect this gateway was built after.

    So the callers no longer multiply. They ask here, for the value and for each
    end of the reference range separately — a corridor printed on a form is in the
    same unit as the result, and converting one without the other reproduces the
    original defect one level down.

    Rounded to four decimals, as elsewhere: below every unit's reporting precision
    and above every threshold in the knowledge base, so it neither invents digits
    nor loses a comparison.
    """
    res = resolve_unit(spec, given)
    if not res.get("ok"):
        return res
    k, b = float(res.get("factor", 1.0)), float(res.get("offset", 0.0))
    if k == 1.0 and b == 0.0:
        return {**res, "value": value}
    return {**res, "value": round(value * k + b, 4)}


def _accepted_units(spec: Dict[str, Any]) -> List[str]:
    """Every spelling this marker would take, for the refusal message."""
    out: List[str] = []
    canonical = spec.get("unit") or ""
    if canonical:
        out.append(canonical)
        entry = _read_knowledge_raw("units.json").get("units", {}).get(canonical) or {}
        labels = entry.get("label") or {}
        if isinstance(labels, dict):
            out.extend(v for v in labels.values() if isinstance(v, str) and v not in out)
        out.extend(v for v in entry.get("synonyms") or [] if isinstance(v, str) and v not in out)
    for source in (spec.get("convert") or {}, spec.get("units") or {},
                   spec.get("convert_affine") or {}):
        for surface in source:
            if surface not in out:
                out.append(surface)
    return out


def _read_knowledge_raw(name: str) -> Dict[str, Any]:
    """The knowledge file WITHOUT language resolution.

    `_read_knowledge` collapses every per-language map to the output language,
    which is right for printing and wrong here: a unit typed by a Russian-speaking
    user must be recognised while the output language is English, and vice versa.
    Recognition reads all languages; rendering reads one.
    """
    path = knowledge_path(name)
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def marker_display(spec: Dict[str, Any], lang: str, default: str = "") -> str:
    """The marker's name for the screen, in `lang`, falling back to any language.

    Fallback rather than blank: a label that exists in one language only — a
    species name, a panel nobody has translated yet — must still be printed. The
    project's rule for multilingual fields is fallback to the source language, not
    replacement by silence.
    """
    labels = spec.get("labels") or {}
    got = (labels.get(lang) or {}).get("display")
    if got:
        return got
    for other in labels.values():
        if isinstance(other, dict) and other.get("display"):
            return other["display"]
    return default


def marker_name(m: Dict[str, Any]) -> str:
    """A measured marker's name in the reader's language: the dictionary's label
    over the one kept in the profile, the rule `marker_catalog` already follows.
    The kept name was captured off a form in that form's language; on the demo,
    whose forms are English, the Russian radar read «TSH» and «Free T4 · Anti-TPO
    antibodies» (found redrawing the radar, 27.09.2026). The profile's name
    survives for a marker the dictionary does not know."""
    from .i18n import lang as _lang
    if m.get("key") in ("systolic_bp", "waist_cm"):
        from .i18n import t
        return t("clinical.metric." + m["key"])
    known = (lab_markers().get("markers") or {}).get(m.get("key")) or {}
    return marker_display(known, _lang() or "en") or m.get("name") or m.get("key", "")


def drug_lab_monitoring() -> Dict[str, Any]:
    """Public map class→monitored lab tests. Not personal."""
    return _read_knowledge("drug_lab_monitoring.json")


def dose_evidence() -> Dict[str, Any]:
    """Public dose/critical-claim layer: dose thresholds, effect sizes, formulations.
    Not personal — the comparison with the patient's numbers is done by the engine."""
    return _read_knowledge("dose_evidence.json")


def clinical_thresholds() -> Dict[str, Any]:
    """Public map of CLINICAL ACTION THRESHOLDS (not of reference intervals). Not personal."""
    return _read_knowledge("clinical_thresholds.json")


def external_tools() -> Dict[str, Any]:
    """Command-line tools the data preparation needs: sets, reasons, package names.

    Public reference data like every other file here — the mapping from a binary
    (`bgzip`) to the package that carries it (`htslib`) is not something to keep
    in code, because it is corrected by whoever notices a manager renamed one.
    """
    return _read_knowledge("external_tools.json")


def wearable_metrics() -> Dict[str, Any]:
    """Public reference for interpreting wearable-device metrics. Not personal."""
    return _read_knowledge("wearable_metrics.json")


def wearable_trends() -> Dict[str, Any]:
    """PERSONAL historical lifestyle data (wearable devices): wearable_trends.json.
    Yearly trends: metric → {year: value}. Personal, only on the owner's machine."""
    p = profile_dir() / "wearable_trends.json"
    if not p.exists():
        return {}
    from . import wearables                      # local: wearables imports core
    return wearables.migrate(read_profile_json(p))


#: The reference superpopulations a polygenic percentile may be computed
#: against. Here rather than in the command line's `choices`, because three
#: faces offer this choice and a list typed in each of them is three lists: the
#: page would go on offering a population the engine had stopped accepting, and
#: the person would never learn which of the two was wrong.
ANCESTRIES = ("EUR", "AFR", "EAS", "SAS", "AMR")

#: «I do not wear one» — an ANSWER, and not the same state as an unanswered
#: question. Without it the two are one blank field, so anything that asks for
#: the missing preconditions asks a person who has no watch about their watch
#: for ever, and no answer they can give will stop it.
NO_WEARABLE = "none"


def ancestry_check() -> Dict[str, Any]:
    """What the person's OWN genome says about the reference panel, if it was asked.

    Nobody knows their 1000 Genomes superpopulation code, and being asked to
    choose one is being asked to guess. The genome answers it —
    `src/ingest/ancestry_check.py` compares a few hundred of the person's own
    genotypes against the five reference panels — and until now nothing in the
    product mentioned that the script exists. A remedy nobody is told about is
    not a remedy.

    Read, never applied. A percentile changes with the panel it is computed
    against, so which panel applies is the person's to confirm.
    """
    p = profile_dir() / "ancestry_check.json"
    if not p.exists():
        return {}
    try:
        return read_profile_json(p) or {}
    except Exception:                                            # noqa: BLE001
        return {}  # quiet: ancestry() then says None, printed as «panel not settled, a default was used»


def wearable_primary() -> Optional[str]:
    """Which device answers, when two of them measured the same thing.

    A person's own setting (`scholion profile --wearable whoop`), never a
    default: picking one silently is how a chart ends up showing a change of
    watch as a change of health.

    `NO_WEARABLE` reads as None here on purpose. There is then no device to
    prefer, which is exactly what None already means to every caller — a
    sentinel leaking out as if it were a device name would have `sources`
    printing «none» where a watch belongs. Whether the question was ANSWERED is
    a different question and has its own reader below.
    """
    v = str((metrics_json().get("profile") or {}).get("wearable_primary") or "").strip()
    return None if v in ("", NO_WEARABLE) else v


def wearable_answered() -> bool:
    """Has the person said anything about a wearable — including «I have none».

    Read by whatever asks for what the profile is missing. `wearable_primary()`
    cannot answer this: it says None both for «nobody asked» and for «there is
    no device», and only one of those is worth asking about again.
    """
    v = str((metrics_json().get("profile") or {}).get("wearable_primary") or "").strip()
    return bool(v)


def lifestyle_brief_src() -> Dict[str, Any]:
    """PERSONAL curated lifestyle brief (profile/lifestyle_brief.json).
    The wording is written by the assistant, the numbers are substituted by the engine from tokens. Personal."""
    p = profile_dir() / "lifestyle_brief.json"
    return read_profile_json(p) if p.exists() else {}


def studies() -> Dict[str, Any]:
    """PERSONAL instrumental studies (profile/studies.json): ECG, echocardiography, ultrasound, MRI.

    Introduced on 2026-08-14 after a failure: the conclusions lay only as prose in labs.md, the
    engine did not see them, and a study that had been done was twice called not done.
    """
    p = profile_dir() / "studies.json"
    return read_profile_json(p) if p.exists() else {}


def focus_src() -> Dict[str, Any]:
    """PERSONAL focus of attention (profile/focus.json): the one task the owner is
    concentrated on right now. Curated wording and levers; the numbers the engine takes live."""
    p = profile_dir() / "focus.json"
    from .i18n import lang
    return _localize_tree(read_profile_json(p), lang()) if p.exists() else {}


#: The yes/no fields a journal had before a profile could declare its own (task 176).
_LEGACY_FACTORS = ("atenolol", "late_meal")


def focus_factors() -> List[Dict[str, Any]]:
    """The yes/no factors the focus journal declares, as `[{key, label}]`.

    Read from `profile/focus.json` → `focus.journal.fields`, the entries whose
    type is bool. Two spellings are in use — `key`/`type` and `id`/`kind` — and
    both are read. A journal that declares none gets the two the product used to
    hard-code, so an older profile keeps what it had. The set is the person's:
    which drug they take as needed, and whether they log it, is not the build's
    business, and until 0.5.5 a public command-line flag was named after one
    person's prescription (task 176).
    """
    f = (focus_src().get("focus") or {})
    out = []
    for x in ((f.get("journal") or {}).get("fields") or []):
        if not isinstance(x, dict):
            continue
        key = x.get("key") or x.get("id")
        if key and (x.get("type") or x.get("kind")) == "bool":
            out.append({"key": str(key), "label": x.get("label") or str(key)})
    return out or [{"key": k, "label": k} for k in _LEGACY_FACTORS]


def focus_log() -> Dict[str, Any]:
    """PERSONAL journal of episodes for the focus (profile/focus_log.json): alcohol, drugs, dinner.
    Needed in order to separate factors that are superimposed on one another in passive data."""
    p = profile_dir() / "focus_log.json"
    return read_profile_json(p) if p.exists() else {}


def sleep_nightly() -> Dict[str, Any]:
    """PERSONAL per-night sleep data (profile/sleep_nightly.json): phases, falling asleep,
    awakenings. The granularity is one night, for n-of-1 analyses."""
    p = profile_dir() / "sleep_nightly.json"
    return read_profile_json(p) if p.exists() else {}


def prs_results() -> Dict[str, Any]:
    """PERSONAL aggregated polygenic scores (profile/prs_results.json). Personal."""
    p = profile_dir() / "prs_results.json"
    return read_profile_json(p) if p.exists() else {}


def prs_ancestry_sensitivity() -> Dict[str, Any]:
    """PERSONAL: the same polygenic scores placed against each of the five 1000G
    superpopulations (profile/prs_ancestry_sensitivity.json). Personal.

    Written by `src/ingest/prs_ancestry_sensitivity.py`; read by the report so
    that a percentile is printed beside how far it moves when the reference
    population is changed — the stability figure a bare percentile lacks."""
    p = profile_dir() / "prs_ancestry_sensitivity.json"
    return read_profile_json(p) if p.exists() else {}


def longevity_data() -> Dict[str, Any]:
    """PERSONAL longevity findings (profile/longevity_findings.json). Personal."""
    p = profile_dir() / "longevity_findings.json"
    return read_profile_json(p) if p.exists() else {}


def health_goals() -> Dict[str, Any]:
    """PERSONAL goal for the metrics (profile/health_goals.json): the wording, the anchor points,
    the reference values and the chart parameters. Current values/series are taken live from labs+wearable."""
    p = profile_dir() / "health_goals.json"
    from .i18n import lang
    return _localize_tree(read_profile_json(p), lang()) if p.exists() else {}


def clinician_targets() -> Dict[str, Any]:
    """PERSONAL targets a treating clinician set (profile/clinician_targets.json).

    The third kind of «normal», beside the corridor printed on the form and the
    person's own goal: the figure treatment is being steered toward at this
    stage, which usually lies INSIDE the laboratory corridor. Entered by the
    person from the clinician's word with who and when (task 170) — never
    derived here, and never a flag: standing outside it is a question for the
    appointment, not a deficit."""
    p = profile_dir() / "clinician_targets.json"
    return read_profile_json(p) if p.exists() else {}


def clinician_targets_by_marker() -> Dict[str, Dict[str, Any]]:
    """The same targets keyed by marker, one per marker (the writer keeps it so)."""
    out: Dict[str, Dict[str, Any]] = {}
    for tg in clinician_targets().get("targets") or []:
        if isinstance(tg, dict) and tg.get("marker"):
            out[str(tg["marker"])] = tg
    return out


def genome_dir() -> Path:
    """Directory with the personal genome database (genome/).

    `SCHOLION_GENOME_DIR` overrides the search. It is needed in exactly the same place as
    `SCHOLION_PROFILE_DIR`: otherwise a run on a synthetic profile would still mix in the
    REAL genome database of the owner that lies next to the repository, and the result would
    depend on whose machine it was run on.
    """
    env = patient_source_env("SCHOLION_GENOME_DIR")
    if env:
        return Path(env).expanduser()
    for base in (slot_dir("genome"), repo_dir() / "genome"):
        if base.exists():
            return base
    return slot_dir("genome")


def genome_bases() -> List[Path]:
    """Where to look for the files of the genome database, in order of priority.

    If `SCHOLION_GENOME_DIR` is set, the list consists ONLY of it: an explicit setting
    must switch off the search among the neighbours, otherwise an "empty" test folder is
    silently substituted by the owner's real database that lies next to the repository — and
    a run on synthetic data stops being synthetic.
    """
    env = patient_source_env("SCHOLION_GENOME_DIR")
    if env:
        return [Path(env).expanduser()]
    # `slot_dir` first: it is the declared location and honours external storage.
    # This used to end in `profile_dir().parent / "genome"` — a path built by
    # walking UP from where the profile is, the same shape that let the lab and
    # wearable searches reach into somebody's documents. Harmless here in
    # practice, because the parent is normally the data root anyway; removed
    # because "harmless in practice" is what the other two were until a
    # directory moved.
    return [slot_dir("genome"), repo_dir() / "genome"]


def whats_new() -> Dict[str, Any]:
    """Result of the last check for database updates (genome/whats_new.json).
    NOT cached — it is updated after every check."""
    p = genome_dir() / "whats_new.json"
    return read_profile_json(p) if p.exists() else {}


_CYR = "\u0430-\u044f"          # Russian lower case (after the yo→ye normalisation)
_WORD = _CYR + "a-z0-9"


def _norm_drug(s: str) -> str:
    """Normalisation of a drug name: lower case, yo→ye, any non-alphanumeric
    character (hyphen, bracket, comma, = sign) → space, collapsing of spaces.
    That way "Sea-Iodine 1000" and "sea iodine 1000" become one and the same."""
    s = (s or "").lower().replace("\u0451", "\u0435")
    s = re.sub(r"[^" + _WORD + r"]+", " ", s)
    return " ".join(s.split())


def _pattern_hits(text: str, pat: str) -> bool:
    """Whether the pattern occurs in the text as a WHOLE word (or phrase).

    On the left a boundary is always required. On the right: for a pattern ending in Cyrillic, up to
    three letters of Russian case inflection are allowed, so a name in its dictionary form still matches
    its inflected forms in the text; for Latin letters and digits an exact boundary is required — that
    is what separates "niacin" from "niacinamide", "b6" from "b60", "mk 7" from "mk 677"."""
    return bool(pat and _drug_pattern(pat).search(text))


@_functools.lru_cache(maxsize=1024)
def _drug_pattern(pat: str) -> re.Pattern:
    """Compile an exact reference pattern, without storing the person's drug name."""
    tail = "[" + _CYR + "]{0,3}" if re.search("[" + _CYR + "]$", pat) else ""
    rx = r"(?<![" + _WORD + r"])" + re.escape(pat).replace(r"\ ", r"\s+") + tail + r"(?![" + _WORD + r"])"
    return re.compile(rx)


@memo_in_reading
def _normalized_med_patterns() -> Dict[str, List[str]]:
    return {cls: [_norm_drug(c) for c in spec.get("names", [])]
            for cls, spec in med_classes().get("classes", {}).items()}


@memo_in_reading
def classify_drug(name: str) -> List[str]:
    """Classes of a drug by its name (public dictionary). For checking a new prescription.

    The matching is word by word and not by substring occurrence: previously "Niacinamide" was
    determined to be niacin, and any name containing the word for a statin inside another word was
    determined to be a statin. The reverse direction (a short query → a long class name) is kept but
    narrowed: only for a single-word query at least three characters long and only as a PREFIX of a
    word in the pattern, so that a three-letter query for iodine still finds a brand name starting with it."""
    n = _norm_drug(name)
    if not n:
        return []
    single = n if " " not in n and len(n) >= 3 else None
    out = []
    for cls, pats in _normalized_med_patterns().items():
        hit = any(_pattern_hits(n, p) for p in pats)
        if not hit and single:
            hit = any(tok.startswith(single) for p in pats for tok in p.split())
        if hit:
            out.append(cls)
    return out


def medication_classes(medication: Dict[str, Any]) -> List[str]:
    """Classify the name and explicitly listed ingredients, never free-text notes.

    Reported composition identifies possible class context; it does not verify
    ingredient amounts, equivalence to a prescription drug, or a clinical effect.
    """
    names = [medication.get("name") or ""]
    composition = medication.get("composition_as_reported")
    ingredients = composition.get("ingredients") if isinstance(composition, dict) else None
    if isinstance(ingredients, list):
        names.extend(x for x in ingredients if isinstance(x, str) and x.strip())
    return list(dict.fromkeys(c for name in names for c in classify_drug(name)))


# ---- source folders selected by the user (profile/sources.json) ----------
_DOMAIN_FILE = {"labs": "labs.json", "medications": "medications.json", "metrics": "metrics.json"}


class SourcesUnreadable(ValueError):
    """`profile/sources.json` is there and cannot be read.

    Absent is a state: every domain lives in the profile by default. Present
    and unreadable is not the same state, and reading it as absent was how a
    corrupt settings file used to turn into facts: labs kept in a chosen folder
    answered as «no labs», the genome file the person had named was replaced by
    whatever else lay in the genome folder — possibly another build, or another
    person — and `source_status` reported the defaults as connected. Raised, so
    that the answer says the settings could not be read instead.
    """


class PatientSourceConflict(SourcesUnreadable):
    """A personal data path resolves to a different patient's source."""


def _sources_file(directory: Optional[Path] = None) -> Dict[str, Any]:
    """The one reader of `profile/sources.json`.

    `{}` ONLY when the file does not exist. A file that does not parse, is not
    a JSON object, or has a section of the wrong shape raises `SourcesUnreadable`.
    """
    p = (directory or profile_dir()) / "sources.json"
    if not p.exists():
        return {}
    from .i18n import t as _t
    try:
        cfg = _read_json(p)
    except (OSError, ValueError) as exc:
        # An OSError's str() carries the absolute path; its strerror does not.
        why = (exc.strerror or type(exc).__name__) if isinstance(exc, OSError) else exc
        raise SourcesUnreadable(_t("core.sources_unreadable", error=why)) from exc
    if not isinstance(cfg, dict):
        raise SourcesUnreadable(_t("core.sources_unreadable",
                                   error=type(cfg).__name__))
    for section in ("folders", "external_sources"):
        if cfg.get(section) is not None and not isinstance(cfg.get(section), dict):
            raise SourcesUnreadable(_t("core.sources_unreadable",
                                       error=f"{section}: {type(cfg[section]).__name__}"))
    settings = {**(cfg.get("external_sources") or {}), **(cfg.get("folders") or {})}
    for key in _PRIVATE_INPUTS:
        value = cfg.get(key) if key in ("genome_bam", "genome_vcf") else settings.get(key)
        if value is not None and not isinstance(value, str):
            raise SourcesUnreadable(_t("core.sources_unreadable", error=key))
    return cfg


@memo_in_reading
def managed_patient_sources() -> bool:
    """A workstation selection (also when a worker pins its registered profile)."""
    from . import container
    if not container.explicit_environment():
        return container.in_use()
    # A standalone profile or isolated test retains its explicitly named inputs.
    return container.registered_profile_home(profile_dir()) is not None


_command_genome: ContextVar[Optional[Dict[str, str]]] = ContextVar("command_genome", default=None)


@_contextlib.contextmanager
def command_genome_input(vcf: Optional[str], sample: Optional[str]):
    """Bind explicit CLI inputs for this request only, including nested calls."""
    values = {}
    if vcf:
        if not patient_source_allowed("genome_vcf", Path(vcf).expanduser()):
            from .i18n import t
            raise SourcesUnreadable(t("store.source_patient_conflict"))
        values["SCHOLION_GENOME_VCF"] = vcf
    if sample:
        values["SCHOLION_GENOME_SAMPLE"] = sample
    if values and not managed_patient_sources():
        previous = {key: os.environ.get(key) for key in values}
        os.environ.update(values)
        try:
            yield
        finally:
            for key, old in previous.items():
                if old is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = old
        return
    if values:
        values["profile"] = str(profile_dir().resolve())
    token = _command_genome.set(values)
    try:
        yield
    finally:
        _command_genome.reset(token)


def patient_source_env(key: str) -> Optional[str]:
    """Settings inherited by the process cannot select a managed patient's inputs."""
    command = _command_genome.get()
    if command and key in command and command["profile"] == str(profile_dir().resolve()):
        return command[key]
    value = os.environ.get(key)
    return value if value and not managed_patient_sources() else None


_PRIVATE_INPUTS = {"genome", "genome_vcf", "genome_bam", "labs", "labs_docs", "raw", "work"}


def user_selected_path(value: str) -> Path:
    """Interpret an explicit local selection without looking up other accounts."""
    if not isinstance(value, str) or not value.strip() or "\x00" in value:
        raise ValueError("Invalid selected path")
    path = Path(value)
    if path.parts and path.parts[0] == "~":
        return Path.home().joinpath(*path.parts[1:])
    if path.parts and path.parts[0].startswith("~"):
        raise ValueError("Only the current user's home shortcut is supported")
    return path


@memo_in_reading
def _other_patient_homes(home: Path):
    from . import container
    return frozenset(p.resolve() for p in container.registry().values() if p.resolve() != home)


@memo_in_reading
def _other_patient_sources(homes):
    paths = set()
    for other in homes:
        cfg = _sources_file(other / "profile")
        folders = {**(cfg.get("external_sources") or {}), **(cfg.get("folders") or {})}
        for key in _PRIVATE_INPUTS:
            value = folders.get(key) if key not in ("genome_vcf", "genome_bam") else cfg.get(key)
            if value:
                path = Path(value).expanduser()
                paths.add((path / "labs.json" if key == "labs" else path).resolve())
    return paths


def patient_source_allowed(key: str, path: Path) -> bool:
    """Refuse inputs owned by a different registered patient, including old bindings."""
    if key == "genome_reference":
        # Assemblies can be shared outside private patient data. Check both
        # the selected FASTA and the adjacent index against private ownership.
        return (patient_source_allowed("genome", path)
                and patient_source_allowed("genome", Path(str(path) + ".fai")))
    if key not in _PRIVATE_INPUTS or not managed_patient_sources():
        return True
    home = profile_dir().parent.resolve()
    path = (path / "labs.json" if key == "labs" else path).resolve()
    homes = _other_patient_homes(home)
    # A workstation can place its patients directory inside its original container.
    owners = [root for root in homes | {home} if path.is_relative_to(root)]
    if any(other.is_relative_to(path) for other in homes):
        return False
    if owners:
        return max(owners, key=lambda root: len(root.parts)) == home
    for other in _other_patient_sources(homes):
        if path.is_relative_to(other) or other.is_relative_to(path):
            return False
        if path.is_file() and other.is_file() and path.samefile(other):
            return False
    return True


def source_config() -> Dict[str, str]:
    """User folders for the data domains (labs/medications/metrics/genome/…) and for
    personal external sources set under a name of the user's own choosing (see
    store.set_source_folder). Both live in profile/sources.json, under "folders" and
    "external_sources" respectively, and are merged here — the split between the two
    only matters when a folder is being SET, never when one is being read back.
    Empty = the data lies in the profile by default (the file is absent). A file
    that is present and unreadable raises `SourcesUnreadable`. Personal (in
    profile/sources.json)."""
    cfg = _sources_file()
    folders = {**(cfg.get("external_sources") or {}), **(cfg.get("folders") or {})}
    return {key: value for key, value in folders.items()
            if key not in _PRIVATE_INPUTS or patient_source_allowed(key, Path(value).expanduser())}


def conflicting_source(key: str) -> bool:
    cfg = _sources_file()
    value = cfg.get(key) if key in ("genome_vcf", "genome_bam", "genome_reference") else (cfg.get("folders") or {}).get(key)
    return bool(value and not patient_source_allowed(key, Path(value).expanduser()))


def _chosen_genome_path(key: str) -> Optional[str]:
    """One of the genome FILES the person named, from profile/sources.json.

    Three of them are files rather than folders — the reads themselves, the
    alignment they were called from, and the reference they were called against
    — so they sit at the top level of the same file rather than inside
    "folders", where a path that is not a folder is how the next reader gets it
    wrong. An unreadable file raises `SourcesUnreadable`: «no choice recorded»
    would let another file in the genome folder stand in for the person's own.
    """
    value = _sources_file().get(key)
    return value if value and patient_source_allowed(key, Path(value).expanduser()) else None


def chosen_genome_bam() -> Optional[str]:
    """The alignment the person named (`genome_bam`).

    Until 13.09.2026 nothing recorded it: the alignment was found by the layout
    the project's own pipeline happens to write, and anybody whose BAM lies
    elsewhere could only name it with an environment variable — for one run, on
    one machine, remembered by nobody. Every other input of this product is
    written down; this one now is too.
    """
    return _chosen_genome_path("genome_bam")


def chosen_genome_reference() -> Optional[str]:
    """The reference FASTA the person named (`genome_reference`)."""
    return _chosen_genome_path("genome_reference")


def chosen_genome_vcf() -> Optional[str]:
    """The genome file the person picked, from profile/sources.json → `genome_vcf`.

    A folder, not a file, is what `source_config` binds — every other domain is
    answered by a directory plus a known file name. The genome is the exception:
    the folder may hold the person's reads beside several extractions from them,
    and which one is theirs is a fact only they hold. It sits at the top level of
    the same file rather than inside "folders", because a path that is not a
    folder in a map called folders is how the next reader gets it wrong.
    """
    return _chosen_genome_path("genome_vcf")


def source_path(domain: str) -> Path:
    """Data file of a domain: <selected folder>/<file> if a folder is set, otherwise profile/<file>."""
    fname = _DOMAIN_FILE.get(domain)
    if not fname:
        return profile_dir()
    folder = source_config().get(domain)
    if folder:
        return Path(folder).expanduser() / fname
    path = profile_dir() / fname
    if domain == "labs" and path.is_symlink() and not patient_source_allowed("labs_docs", path):
        from .i18n import t
        raise PatientSourceConflict(t("store.source_patient_conflict"))
    return path


#: A status that means the person is taking it. A WHITE list, and that is the
#: whole design: a value nobody has taught this code about must not silently mean
#: «still taking it». `active`, `active_new` and `active_self` are the three the
#: profile writes today; anything else — `paused`, `not_in_scheme_2026-09-10`,
#: `historical`, a typo — is not current.
#:
#: `course` is current too, and it is here on purpose. A pulse course — an
#: azole taken one week in four — is a drug the person is on for the whole of
#: the course, gaps included, and the interaction that made the course worth
#: watching exists throughout it. The draw checklist has said so since 1.0.0,
#: with a dictionary of its own; the interaction check said the opposite with
#: this one. One dictionary now, and the checklist reads it from here.
ACTIVE_STATUS_PREFIXES = ("active", "course")

#: Statuses that begin like a current one and are not: a course that was put
#: off has not started. Checked BEFORE the prefix, so that `course_postponed`
#: does not become current by spelling.
DEFERRED_STATUSES = frozenset({"course_postponed", "paused", "not_started",
                               "planned_no_dose"})


def is_active_medication(med: Dict[str, Any]) -> bool:
    """Is this entry a prescription the person is on NOW?

    Until 10.09.2026 nothing asked. `medication_names()` returned every name in
    the file, and the interaction check compared a new prescription against all of
    them — so a drug the physician had stopped, one on pause, and one that had
    simply dropped out of the latest scheme all took part as equals. Found on a
    real question rather than in a test: a pulse course of an azole was replaced
    by a single tablet, the statin had left the scheme the same day, and the
    engine still printed «↑ statin concentration, risk of myopathy» — a warning
    about a pair that no longer existed, next to a second one about a probiotic
    paused six weeks earlier.

    ABSENT is not the same as unknown. An entry written before this field existed
    carries no status at all, and reading that as «stopped» would delete a real
    prescription from every check at once — silence where a warning belongs, which
    is the worse of the two mistakes by a distance. So a missing status counts as
    current, and `medications_without_status()` exists so that it can be said out
    loud rather than assumed.
    """
    # A recorded end date closes a course even if an old status still says active.
    end = str(med.get("end_date") or "")
    try:
        if len(end) == 10 and datetime.date.fromisoformat(end) < datetime.date.today():
            return False
        if len(end) == 7:
            datetime.date.fromisoformat(end + "-01")
            if end < datetime.date.today().isoformat()[:7]:
                return False
    except ValueError:
        pass  # An invalid date cannot silently stop a recorded prescription.
    if "status" not in med:
        return True
    status = str(med.get("status") or "").strip().lower()
    if not status:
        return True
    if status in DEFERRED_STATUSES:
        return False
    return status.startswith(ACTIVE_STATUS_PREFIXES)


def active_medications() -> List[Dict[str, Any]]:
    """The entries a comparison may use — named, so every caller uses one rule."""
    return [m for m in medications_json().get("medications", [])
            if m.get("name") and is_active_medication(m)]


def inactive_medications() -> List[Dict[str, Any]]:
    """What was left OUT of a comparison, and under which status.

    Returned rather than dropped: an interaction that stops being reported and an
    interaction nobody computed look identical on the page, and only one of them
    is good news.
    """
    return [m for m in medications_json().get("medications", [])
            if m.get("name") and not is_active_medication(m)]


def medications_without_status() -> List[Dict[str, Any]]:
    """Entries with no status recorded. Counted as current, and worth saying so.

    Not «entries that predate the field»: an entry added yesterday without
    `--status` looks exactly the same, and a sentence that dated it would be
    wrong about it.
    """
    return [m for m in medications_json().get("medications", [])
            if m.get("name") and ("status" not in m or not str(m.get("status") or "").strip())]


def medication_names() -> List[str]:
    """Names of the CURRENT prescriptions from profile/medications.json (lower case).

    Only real prescriptions — NOT the prose of medications.md (drug names occur there inside
    explanations, and the patient does not take those). This is a clean personal source of prescriptions.
    Current: see `is_active_medication` — a stopped or paused entry stays in the
    file, keeps its history, and takes no part in what the person is compared against.
    """
    return [m.get("name", "").strip().lower() for m in active_medications()]


def active_med_classes() -> List[str]:
    """Therapeutic classes among the patient's prescriptions (by the structured list + the dictionary)."""
    names = medication_names()
    out = []
    for cls, spec in med_classes().get("classes", {}).items():
        cnames = [n.lower() for n in spec.get("names", [])]
        if any(any(cn in mn or mn in cn for cn in cnames) for mn in names):
            out.append(cls)
    return out


# ---- profile -------------------------------------------------------------
def star_alleles_tsv() -> Dict[str, Any]:
    """`profile/pgx_star_alleles.tsv` → {gene: {diplotype, phenotype, cnv}}.

    This file is written by `src/ingest/pgx_star_alleles.sh` (PyPGx over a BAM:
    pileup, CNV model, 1KGP phasing) and, until now, was read by nothing. Star
    alleles for eighteen genes were computed and sat on disk while the engine
    answered from tag SNPs, because the only path into the engine was a hand
    edit of `pharmacogenomics.json` that nothing told the person to make.

    A row whose diplotype is `ERROR` or empty is skipped rather than carried: the
    pipeline writes that when a gene failed, and a failure is not a call.
    """
    p = profile_dir() / "pgx_star_alleles.tsv"
    if not p.is_file():
        return {}
    out: Dict[str, Any] = {}
    try:
        import csv as _csv
        with p.open(encoding="utf-8") as fh:
            for row in _csv.DictReader(fh, delimiter="\t"):
                gene = (row.get("gene") or "").strip().upper()
                dip = (row.get("diplotype") or "").strip()
                if not gene or not dip or dip.upper() == "ERROR":
                    continue
                out[gene] = {"diplotype": dip,
                             "phenotype": (row.get("phenotype") or "").strip(),
                             "cnv": (row.get("cnv") or "").strip() or None,
                             "source": "pgx_star_alleles.tsv"}
    except (OSError, ValueError):
        return {}
    return out


def pharmacogenomics() -> Dict[str, Any]:
    """The pharmacogenomic profile, with the star-allele TSV merged in.

    `pharmacogenomics.json` wins wherever it has a gene: it is what a person or
    another tool wrote deliberately. The TSV fills the rest, so an artefact the
    ingest layer produced reaches the reasoning layer without anyone having to
    know it exists. The two were connected by the filesystem and by convention,
    and the convention was checked nowhere — which is the single architectural
    cause the audit found behind four separate defects.
    """
    data = read_profile_json(profile_dir() / "pharmacogenomics.json")
    from_tsv = star_alleles_tsv()
    if not from_tsv:
        return data
    merged = dict(data or {})
    known = dict(merged.get("star_alleles") or {})
    for gene, call in from_tsv.items():
        known.setdefault(gene, call)
    merged["star_alleles"] = known
    return merged


def labs() -> Dict[str, Any]:
    try:
        p = source_path("labs")
    except PatientSourceConflict:
        return {"markers": {}, "reason": "source_claimed_by_another_patient"}
    return read_profile_json(p) if p.exists() else {"markers": {}}


def marker_catalog() -> List[Dict[str, Any]]:
    """Catalogue of the profile markers: key, name, unit, reference corridor.

    It lives here and not in the server: the CLI (`markers`) uses the same list,
    and duplicating it in two places is a sure way to get two different answers to
    one question. The corridor is taken from the user's lab form; the absence of
    bounds is a normal state, not an error (such a marker will carry no flag).
    """
    from .i18n import lang as _lang
    known = lab_markers().get("markers", {})
    out = []
    for k, m in labs().get("markers", {}).items():
        spec = known.get(k) or {}
        # The dictionary's label wins over the name stored in the profile: the
        # stored one was captured off a form years ago, in that form's language and
        # that lab's casing, and it does not change when the output language does.
        # The profile's own name survives for a marker the dictionary has never
        # heard of — one somebody added by hand, which has no other label.
        name = marker_display(spec, _lang()) or m.get("name", k)
        out.append({"key": k, "name": name, "unit": m.get("unit", ""),
                    "unit_display": unit_label(m.get("unit", "")),
                    "canonical_unit": spec.get("unit", ""),
                    "unit_label": unit_label(spec.get("unit", "")) if spec.get("unit") else "",
                    "ref_low": m.get("ref_low"), "ref_high": m.get("ref_high")})
    out.sort(key=lambda x: x["name"])
    return out


def resolve_marker(query: str) -> Dict[str, Any]:
    """A marker key from whatever a person typed, or the near misses.

    Returns `{"key": …}` on a single confident match, otherwise
    `{"key": None, "candidates": [{key, name}, …]}`.

    Matching goes exact key → exact label or name in ANY language → substring, and
    the «any language» is the point: somebody may know the marker as `glucose` or
    as «глюкоза», and which one they type has nothing to do with the language they
    have asked the output to be in.

    What this exists to prevent is not the typo but what used to follow it.
    `add-lab glocose …` created a marker called `glocose` with an empty history,
    and from then on one analyte had two series under two spellings — visible to
    nobody, because each looks perfectly ordinary on its own.
    """
    q = (query or "").strip().casefold()
    if not q:
        return {"key": None, "candidates": []}
    markers = lab_markers().get("markers", {})
    if query in markers:
        return {"key": query}
    if q in markers:
        return {"key": q}

    exact, partial = [], []
    for key, spec in markers.items():
        labels = spec.get("labels") or {}
        shown = [b.get("display", "") for b in labels.values() if isinstance(b, dict)]
        names = marker_rules(spec, "names")
        if any(s.casefold() == q for s in shown if s) or any(n.casefold() == q for n in names):
            exact.append(key)
        elif any(q in s.casefold() for s in shown if s) or any(q in n for n in names):
            partial.append(key)

    if len(exact) == 1:
        return {"key": exact[0]}
    hits = exact or partial
    if len(hits) == 1:
        return {"key": hits[0]}
    from .i18n import lang as _lang
    lang = _lang()
    if not hits:
        # Nothing contains the query: it is a misspelling rather than a vague
        # request. A refusal with no suggestion is the point at which a person
        # reaches for `--new`, and `--new` on a typo is exactly the second series
        # this gate exists to prevent — so the near misses are worth computing.
        import difflib
        pool: Dict[str, str] = {}
        for key, spec in markers.items():
            pool[key] = key
            for block in (spec.get("labels") or {}).values():
                if isinstance(block, dict) and block.get("display"):
                    pool[block["display"].casefold()] = key
                for n in (block or {}).get("names") or []:
                    pool[n] = key
        near = difflib.get_close_matches(q, list(pool), n=12, cutoff=0.75)
        seen: List[str] = []
        for n in near:
            if pool[n] not in seen:
                seen.append(pool[n])
        hits = seen[:5]
    return {"key": None,
            "candidates": [{"key": k, "name": marker_display(markers[k], lang, k)}
                           for k in sorted(hits)[:8]]}


def medications_json() -> Dict[str, Any]:
    """Editable list of prescriptions (medications.json). Added to through the UI."""
    p = source_path("medications")
    return read_profile_json(p) if p.exists() else {"medications": []}


def ancestry() -> Dict[str, Any]:
    """Which reference panel applies to a percentile, and where that came from.

    NOT a question for the person. Nobody knows their own 1000 Genomes
    superpopulation in those terms, and a field asking for one is a field asking
    them to guess — after which the guess is indistinguishable from a fact. The
    genome answers it: `src/ingest/ancestry_check.py` compares a few hundred of
    their own genotypes against the five panels, and that is a step of preparing
    a genome rather than a thing to be filled in.

    So the order is: what the person deliberately overrode, else what their
    genome determined, else nothing. `source` travels with the value because a
    report saying «against the European panel» owes the reader the difference
    between a panel measured from their own DNA and one they typed in.

    Nothing is remembered into the profile from here. The determination lives
    where the pipeline wrote it, and re-running the pipeline replaces it.
    """
    stated = (metrics_json().get("profile") or {}).get("ancestry")
    if stated in ANCESTRIES:
        return {"value": stated, "source": "stated"}
    check = ancestry_check()
    if check.get("status") not in (None, "determined"):
        return {"value": None, "source": None}
    if check.get("source_vcf"):
        from . import genome, population
        connected = genome.vcf_path()
        try:
            path = Path(check["source_vcf"])
            if check.get("source_rsmap") and population.fingerprint(Path(check["source_rsmap"])) != check.get("source_rsmap_sha256"):
                return {"value": None, "source": None}
            if connected and check.get("source_genome") and (str(connected.resolve()) != check["source_genome"] or population.genome_stamp(connected) != check.get("source_genome_stamp") or population.samples(connected) != check.get("source_genome_samples")):
                return {"value": None, "source": None}
            if population.fingerprint(path) != check.get("source_vcf_sha256") \
                    or (connected and connected.resolve().parent != path.resolve().parent):
                return {"value": None, "source": None}
        except (OSError, ValueError, TypeError):
            return {"value": None, "source": None}
    v = check.get("verdict_superpop")
    if v in ANCESTRIES:
        return {"value": v, "source": "genome", "date": check.get("date"),
                "posterior": (check.get("posterior") or {}).get(v)}
    return {"value": None, "source": None}


def profile_ancestry() -> Optional[str]:
    """The panel that applies, or None.

    None is the important value: it means a percentile printed for them was
    computed against a default, and the report has to say so rather than let the
    number stand as if the question had been settled.
    """
    return ancestry()["value"]


def age_from(prof: Dict[str, Any], on: Optional[str] = None) -> Optional[int]:
    """Age in whole years, from whichever birth field a profile carries.

    Both are real. `birth_year` is what the command line and the page write;
    `birth_date` is what the demonstration profile and an imported medical
    record write. One reader, used by the profile view and by the corridor
    rule alike, so the two cannot disagree about how old somebody is.
    """
    from datetime import date
    bd = str((prof or {}).get("birth_date") or "").strip()
    try:
        today = date.fromisoformat(on[:10]) if on is not None else date.today()
    except (ValueError, TypeError):
        return None
    if bd:
        try:
            y, m, d = (int(x) for x in bd.split("-")[:3])
            date(y, m, d)
            return today.year - y - ((today.month, today.day) < (m, d))
        except (ValueError, TypeError):
            pass
    try:
        by = (prof or {}).get("birth_year")
        return today.year - int(by) if by else None
    except (ValueError, TypeError):
        return None


def profile_age() -> Optional[int]:
    """The person's age in whole years, or None when no birth field is recorded.

    Read for the same reason as `profile_sex`: a reference interval for IGF-1 or
    DHEA-S is banded by age at every laboratory, and lending a band transcribed
    from one person's form to somebody of another age produces a verdict — the
    wrong one. An unrecorded age is None, never a guess.
    """
    return age_from(metrics_json().get("profile") or {})


def profile_sex() -> Optional[str]:
    """The person's sex as 'male'/'female', or None if not set or unrecognised.

    Lives in metrics.json → profile.sex. Read here, once, because the reference
    intervals for a dozen markers differ by sex (haemoglobin, ferritin, creatinine,
    testosterone…) and applying the male range to a woman prints false anaemia and
    false-normal testosterone. An unrecognised value is None, not a guess: a
    silent default to one sex is exactly the failure this exists to prevent.
    """
    return profile_sex_of((metrics_json().get("profile") or {}).get("sex"))


def profile_sex_of(raw: Any) -> Optional[str]:
    """The same recognition, applied to a value that is not in the file yet.

    Split out so that a face WRITING a sex answers by the same list the engine
    READS by. They were separate: the reader accepted six spellings and the
    writer accepted anything at all, so a third spelling could be stored and
    then read back as «not set» — the profile would show a sex and every
    sex-specific reference interval would go on being withheld.
    """
    v = str(raw or "").strip().lower()
    if v in ("m", "male", "man", "муж", "мужской", "м"):
        return "male"
    if v in ("f", "female", "woman", "жен", "женский", "ж"):
        return "female"
    return None


def metrics_json() -> Dict[str, Any]:
    """Personal health metrics (metrics.json): sleep, weight, height, mobility and so on.
    Added to through the UI. Personal. The structure is time series, as in labs.json."""
    p = source_path("metrics")
    return read_profile_json(p) if p.exists() else {"profile": {}, "metrics": {}}


def medications_text() -> str:
    """Text of the prescriptions (medications.md + medications.json). For drug triggers."""
    md = _read_text(profile_dir() / "medications.md").lower()
    js = " ".join(f"{m.get('name', '')} {m.get('note', '')}"
                  for m in medications_json().get("medications", [])).lower()
    return f"{md} {js}"


def _any_locus_called(rsids: List[str]) -> bool:
    """Was at least one of this gene's positions actually read?

    The condition used to be "the VCF file exists and the coordinates are in the
    catalogue" — which is a statement about two files, not about the person. With
    a VCF connected, every target gene left the gap list whether or not a single
    one of its positions had been called, and the report then said the gene was
    covered.

    `assumed_ref` does not count: it means there is no row at the position, which
    is either the reference or no coverage, and the file cannot tell them apart.
    """
    for rs in rsids:
        st = genotype_status(rs)
        if st and st.get("genotype") and st.get("confidence") != "assumed_ref":
            return True
    return False


def _genotyped_for(gene: str) -> bool:
    """Does the profile carry a genotype at any of this gene's model positions?

    The mapping rsID → gene lives in the pharmacogenetic catalogue, so a writer
    does not have to repeat it: requiring the gene name beside every genotype is
    a second source of truth for something the base already knows.
    """
    model = {m.get("rsid") for m in
             (((cpic_kb().get("genes") or {}).get(gene) or {}).get("markers") or [])
             if m.get("rsid")}
    if not model:
        return False
    for g in pharmacogenomics().get("genotypes", []) or []:
        if g.get("rsid") in model and g.get("genotype"):
            return True
    return False


def genome_gaps() -> List[str]:
    """Target genes not yet covered by the patient's data.

    Depersonalised: the list of targets is in the shared database (track2_targets). Covered
    or not is by the patient's data: first the Evogen profile, then the personal full VCF
    (if connected). A gene stops being a gap as soon as its loci become available in the VCF.
    """
    from . import genome  # lazy import (genome imports core)
    vcf_ready = genome.available()["ready"]
    gene_loci = {}
    for _rs, l in genome.loci().get("loci", {}).items():
        gene_loci.setdefault(l.get("gene", "").upper(), []).append(_rs)

    targets = cpic_kb().get("track2_targets", {})
    gaps = []
    for gene, meta in targets.items():
        if meta.get("needs_full_diplotype"):
            # e.g. CYP2D6 — PyPGx is needed even with a VCF; a diplotype the
            # profile already records (a PGx report) is that answer (0.6.0).
            if gene not in (pharmacogenomics().get("star_alleles") or {}):
                gaps.append(gene)
        elif (markers_for_gene(gene) or _genotyped_for(gene)
              or gene.upper() in {v["gene"] for v in profile_genotypes().values()}):
            # «Already in the report» OR «the profile carries a genotype at one of
            # this gene's model positions». The second half was missing, and it
            # cost a whole class of test its independence: an entry in
            # `genotypes` that does not repeat the gene NAME was invisible here,
            # even though the catalogue already knows which gene each rsID
            # belongs to. On the author's machine the gene was covered by his own
            # VCF, so the omission never showed; with the genome pointed at an
            # empty fixture — that is, on anybody else's machine — a gene with
            # explicit genotypes in the profile came back «not covered».
            continue
        elif vcf_ready and _any_locus_called(gene_loci.get(gene.upper()) or []):
            continue                                # closed by an actual reading at its positions
        else:
            gaps.append(gene)
    return gaps


@memo_in_reading
def profile_genotypes() -> Dict[str, Dict[str, Any]]:
    """Recorded PGx/longevity observations, including duplicates and conflicts.

    The flat fields are compatibility projections; ``observations`` retains
    source quality and provenance. Selection against current reads belongs to
    variant_readings.resolve, never to the screen that displays the result.
    """
    from .variant_readings import recorded_genotypes
    return recorded_genotypes()


def profile_genotype(rsid: str) -> Optional[Dict[str, Any]]:
    """Return one isolated record without copying the entire profile for each locus."""
    memo = getattr(_READING, "memo", None)
    if memo is None:
        return profile_genotypes().get(rsid)
    key = ("profile_genotype_index", profile_genotypes)
    if key not in memo:
        memo[key] = profile_genotypes()
    return _copy.deepcopy(memo[key].get(rsid))


def markers_for_gene(gene: str) -> List[Dict[str, str]]:
    """Markers found in the patient for a gene — from profile/pharmacogenomics.json (deduplicated by rsid)."""
    out, seen = [], set()
    for g in pharmacogenomics().get("genotypes", []):
        if g.get("gene", "").upper() != gene.upper():
            continue
        key = (g.get("rsid", ""), g.get("genotype", ""))
        if key in seen:
            continue
        seen.add(key)
        out.append({"rsid": g.get("rsid", ""), "genotype": g.get("genotype", ""),
                    "interpretation": g.get("interpretation", ""), "drug": g.get("drug", "")})
    return out


def genotype_status(rsid: str) -> Optional[Dict[str, Any]]:
    """Resolve current and recorded readings through the common source policy.

    Positive calls (including confirmed reference) are selected for display;
    absence never erases a recorded finding. Conflicts retain every observation
    and withhold automatic interpretation. The variant_readings module owns
    the source-resolution contract.
    """
    from . import genome
    from .variant_readings import resolve
    recorded = profile_genotypes().get(rsid.lower())
    try:
        called = genome.genotype_from_vcf(rsid)
    except Exception:                                        # noqa: BLE001
        called = None
    return resolve(rsid, called, recorded)


def _same_genotype(a: Optional[str], b: Optional[str]) -> bool:
    """Two genotype strings for the same call, phase and separators aside.

    «A/G», «AG» and «GA» are one genotype written three ways; a comparison that
    treated them as three would report a disagreement on every second marker and
    train the reader to ignore the flag.
    """
    from .variant_readings import same_genotype
    return same_genotype(a, b)


def genotype_at(rsid: str) -> Optional[str]:
    """The genotype as a bare string. Kept for the published contract.

    Prefer `genotype_status`: a caller that decides anything must see the
    confidence, and this function cannot show it.
    """
    st = genotype_status(rsid)
    from .variant_readings import permits_interpretation
    return st.get("genotype") if st and permits_interpretation(st) else None


def reset_cache() -> None:
    """Reset the file-reading cache (after a write from the UI/the ingest).
    Readers are now invalidated by mtime automatically — this is a forced reset just in case."""
    memo = getattr(_READING, "memo", None)
    if memo is not None:
        memo.clear()
    _JSON_CACHE.clear()
    _KB_CACHE.clear()
