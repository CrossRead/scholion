"""One request contract for opt-in PRS work across the local interfaces."""
from __future__ import annotations

import json
import secrets
import threading
import time
from datetime import datetime, timezone

from . import container, core, i18n, pgs_catalog as catalog, pgs_compare
from .i18n import t
from .pgs_validation import refusal_note

_lock = threading.Lock()
_jobs: dict = {}


def _scope():
    pin = container.capture()
    return catalog.digest(json.dumps([pin["profile"], pin["id"]], default=str).encode())


def _history(result=None):
    root = core.work_dir() / "pgs-runs"
    path = root / (_scope() + ".json")
    if path.is_symlink() or root.is_symlink():
        raise ValueError("Invalid history path")
    with _lock:
        rows = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []
        if not isinstance(rows, list) or not all(isinstance(x, dict) for x in rows):
            raise ValueError("Invalid history")
        if result is not None:
            row = {key: result[key] for key in ("status", "primary", "alternative", "population", "assembly")}
            row.update(time=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                       snapshot=catalog.index()["_meta"]["released"],
                       models=[{key: m.get(key) for key in ("pgs_id", "percentile", "reasons", "model_sha256",
                                "reference_panel", "weight_mass_coverage", "blocker_evidence")} for m in result["models"]])
            root.mkdir(mode=0o700, parents=True, exist_ok=True)
            core.write_json(path, [row, *rows])
    if result is None:
        for entry in rows:
            for model in entry.get("models") or ():
                if isinstance(model.get("blocker_evidence"), dict):
                    model["message"] = refusal_note(model["blocker_evidence"])
    return catalog.response("history", runs=rows)


def _calculate(body, progress=None, stop=None):
    single = body.get("explore") is not None
    result = pgs_compare.compare(body.get("explore") if single else body.get("primary"),
                                 alternative=body.get("alternative"), single=single,
                                 confirm=body.get("confirm") is True, bam=body.get("bam") is True,
                                 progress=progress, stop=stop)
    container.gate()
    if body.get("remember") is True and result["status"] in ("scored", "withheld", "compared", "incomplete"):
        try:
            _history(result)
            result["history_saved"] = True
        except (OSError, ValueError):
            result.update(history_saved=False, message=result["message"] + " " + t("prs.catalog.history_error"))
    return result


def _background(body):
    pin, language = container.capture(), i18n.lang()
    token, owner = secrets.token_hex(16), _scope()
    cancel = threading.Event()
    job = dict(owner=owner, cancel=cancel, result=None, progress={})

    def tick(done, total, item):
        job["progress"] = dict(done=done, total=total, item=item)

    def work():
        with container.pinned(pin):
            i18n.set_lang(language)
            try:
                result = _calculate(body, tick, cancel.is_set)
            except Exception:
                result = catalog.response("failed")
            with _lock:
                job.update(result=result, ended=time.monotonic())

    with _lock:
        for key, old in list(_jobs.items()):
            if old["result"] is not None and time.monotonic() - old["ended"] > 600:
                del _jobs[key]
        if len(_jobs) >= 64 or any(j["owner"] == owner and j["result"] is None for j in _jobs.values()):
            return catalog.response("busy")
        _jobs[token] = job
    threading.Thread(target=work, daemon=True).start()
    return catalog.response("running", job=token)


def dispatch(body):
    """Polling is profile-bound and cannot initiate new work."""
    with container.pinned():
        container.gate()
        if not isinstance(body, dict):
            return catalog.response("invalid")
        keys = [k for k in ("job", "search", "primary", "explore") if body.get(k) is not None]
        keys += [k for k in ("history", "review_catalog") if body.get(k) is True]
        if len(keys) != 1:
            return catalog.response("invalid")
        if "job" in keys:
            token = body["job"]
            owner = _scope()
            with _lock:
                job = _jobs.get(token) if isinstance(token, str) else None
                if not job or job["owner"] != owner:
                    return catalog.response("invalid")
                if job["result"] is not None:
                    del _jobs[token]
                    return job["result"]
                if body.get("stop") is True:
                    job["cancel"].set()
                return catalog.response("running", job=token, **job["progress"])
        if "search" in keys:
            return catalog.search(body["search"], body.get("offset", 0))
        if "review_catalog" in keys:
            return catalog.changes()
        if "history" in keys:
            try:
                return _history()
            except (ValueError, OSError):
                return catalog.response("history_error")
        if body.get("background") is True and body.get("confirm") is True:
            return _background(body)
        return _calculate(body)
