"""The local web server (standard library, without dependencies).

Serves the frontend (web/index.html) and a JSON API on top of the core. Reads and (on
request) writes profile/. Run with: python3 -m scholion serve  →  http://127.0.0.1:1521

Local only (bind 127.0.0.1). The data does not leave the machine.

The language of a reply is a property of the REQUEST, not of the server. The page
appends `?lang=xx` to every call, the handler hands that to `i18n.set_lang()` for
the duration of the request, and nothing is remembered afterwards: two browser
tabs may read the same profile in two languages at the same time, and neither
knows about the other. An absent or unknown value means English.
"""
from __future__ import annotations
import json
import hashlib
import os
import shutil
import subprocess
import sys
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, List
from urllib.parse import urlparse, parse_qs

from . import engine, store, core, i18n
from . import __version__ as VERSION
from .i18n import t as _t

# VERSION is imported, not written here. A hand-kept build string said
# «2026-07-30 · radar dynamics + tab freshness» while the package was 0.2.2 —
# a changelog line frozen in the header of a medical application, and wrong.

# The request body limit. Everything the application accepts over POST is a lab point,
# a drug or a path to a folder: kilobytes. Without a limit, `rfile.read(n)` will allocate
# as much memory as the header asks for.
def _profile_identity() -> str:
    """Opaque profile identity, stable across edits and distinct across roots."""
    return hashlib.sha256(str(core.profile_dir().resolve()).encode()).hexdigest()


def _profile_revision() -> str:
    """Opaque local input identity; no paths or health values leave this endpoint."""
    root = core.profile_dir().resolve()
    stamps: List[Any] = [str(root)]
    for path in sorted(root.glob("*.json")):
        try:
            st = path.stat()
            stamps.append((path.name, st.st_mtime_ns, st.st_ctime_ns, st.st_size, st.st_ino))
        except OSError:
            continue
    return hashlib.sha256(repr(stamps).encode()).hexdigest()


_MAX_BODY = 1 << 20        # 1 MiB

# The names under which the server may be addressed. The check is needed not against a
# «hacker on the network» — the socket is open on loopback only anyway — but against a
# foreign page in the browser: it cannot read our reply (CORS forbids that), but it can
# send a POST, and the profile would change. At the same time this is protection against
# DNS rebinding, where a foreign name resolves to 127.0.0.1.
_LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1", "[::1]"}


def _host_is_local(raw: str) -> bool:
    """`Host:` without the port is in the list of local names."""
    h = (raw or "").strip()
    if not h:
        return False
    h = (h.split("]")[0] + "]") if h.startswith("[") else h.split(":")[0]
    return h in _LOCAL_HOSTS


_WEB = Path(__file__).resolve().parent / "web"
_INGEST = Path(__file__).resolve().parent.parent / "ingest"

# The state of the background check for database updates (ClinVar × genome).
# `hint` holds a catalogue KEY, not a phrase: the check is started by one browser
# tab and may be watched from another one set to a different language, so the
# wording is chosen when the status is read, not when it is written.
_UPD = {"running": False, "rc": None, "log": "", "hint": ""}


def _update_refusal():
    """Why this delivery cannot refresh ClinVar from the page — a catalogue key, or None.

    The refresh drives a shell script of the genome-preparation toolkit, and a
    pip install does not carry that toolkit (the wheel is `src/scholion` alone).
    Until 13.09.2026 the button ran anyway and answered «not found:
    …/site-packages/ingest/update_check.sh» — a path inside somebody's Python
    installation, shown to a person as the reason. The refusal is now a sentence
    that says where the step is done, and it names no file.
    """
    if core.is_installed_mode() or not (_INGEST / "update_check.sh").exists():
        return "server.update.not_in_this_delivery"
    if shutil.which("bash") is None:
        return "server.update.no_shell"
    return None


def _run_update_bg():
    """In the background: update ClinVar and re-check the genome (update_check.sh)."""
    import threading

    def worker():
        _UPD["running"] = True
        _UPD["rc"] = None
        _UPD["log"] = ""
        _UPD["hint"] = ""
        script = _INGEST / "update_check.sh"
        refusal = _update_refusal()
        if refusal:
            _UPD["log"] = ""
            _UPD["hint"] = refusal
            _UPD["rc"] = 5 if refusal == "server.update.not_in_this_delivery" else 6
            _UPD["running"] = False
            return
        if shutil.which("bash") is None:
            # Said plainly rather than raised: this is a shell script, and a
            # machine without a shell cannot run it. Everything else the server
            # does works there, so the answer is «this button, not this program».
            _UPD["log"] = ("this update runs a shell script, and there is no "
                           "`bash` on this machine. Everything else works; the "
                           "ClinVar refresh has to be run where a shell is.")
            _UPD["rc"] = 6
            _UPD["running"] = False
            return
        if not script.exists():
            # The log is the raw output of a shell script, so it is not a catalogue
            # phrase; the line the server adds itself stays in one language.
            _UPD["log"] = f"not found: {script}"
            _UPD["rc"] = 5
            _UPD["running"] = False
            return
        try:
            env = dict(os.environ)
            # APPEND the common brew locations, do not prepend: prepending puts
            # user-writable directories ahead of the system ones, so anyone who can
            # write to /opt/homebrew/bin could shadow a system binary the shell then
            # runs. Appended, they are still found when nothing earlier provides the
            # tool, and system binaries keep precedence.
            # `os.pathsep`, not ":" — on Windows the separator is ";" and a
            # colon-joined PATH turns the whole variable into one nonsense entry,
            # so every tool the script looks for goes missing at once.
            env["PATH"] = os.pathsep.join(
                [env.get("PATH", ""), "/opt/homebrew/bin", "/usr/local/bin"])
            env["PROJECT_DIR"] = str(_INGEST.parent.parent)
            # `with`: the pipe is closed when the script ends. Without it the
            # handle outlived the thread, and the suite printed a ResourceWarning
            # from inside threading.py that pointed nowhere near here.
            with subprocess.Popen(["bash", str(script)], stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, env=env, text=True, bufsize=1) as p:
                for line in p.stdout:
                    _UPD["log"] = (_UPD["log"] + line)[-4000:]
                p.wait()
            _UPD["rc"] = p.returncode
            if p.returncode == 3:
                _UPD["hint"] = "server.update.no_bcftools"
        except Exception as e:  # noqa
            _UPD["rc"] = 1
            _UPD["log"] += f"\n{e}"
        finally:
            _UPD["running"] = False

    threading.Thread(target=worker, daemon=True).start()

# The prompt of the native folder dialog, by data domain. Keys, not phrases: the
# dialog is opened for the browser tab that asked, in that tab's language.
_PICK_PROMPTS = {
    "labs": "server.pick.labs",
    "labs_docs": "server.pick.labs_docs",
    "medications": "server.pick.medications",
    "med_docs": "server.pick.med_docs",
    "metrics": "server.pick.metrics",
    "genome": "server.pick.genome",
}


def _choose_folder_native(prompt: str) -> dict:
    """A local native dialog with a manual-entry fallback on every platform."""
    from .folder_picker import choose
    return choose(prompt)


def _marker_catalog():
    """The list of markers for the add forms. The implementation lives in the core, so that
    the web and the CLI (`markers`) answer with one and the same list, not two similar ones."""
    return core.marker_catalog()


class Handler(BaseHTTPRequestHandler):
    # Derived from VERSION for the same reason the header at the top of this file
    # is — see the note there. This line said `Scholion/0.1` from 0.1 until 0.4.4,
    # which is the identical mistake one screen further down: a number written by
    # hand once and true for one release. Nothing depends on it (`_already_ours`
    # asks /api/ping, not this), so it was wrong quietly, which is the only way a
    # string like this is ever wrong.
    server_version = f"Scholion/{VERSION}"

    def handle(self):
        try:
            return super().handle()
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            # Only transport errors escape the route's own error handling.
            # A tab may close while headers or the next request are being read.
            self.close_connection = True

    def _send_body(self, body: bytes):
        try:
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            # The response has no recipient. Never try to send an error response
            # on the same closed socket, and never cancel an already saved write.
            self.close_connection = True

    # ---- utilities ----
    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        if code < 400:
            from . import container
            container.gate()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        self._send_body(body)

    def _download(self, text: str | bytes, filename: str, content_type="text/plain; charset=utf-8"):
        """A file the browser saves rather than shows."""
        raw = text.encode("utf-8") if isinstance(text, str) else text
        from . import container
        container.gate()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        self._send_body(raw)

    def _html(self, text: str):
        """A page this build composed, as opposed to a file it hands over."""
        raw = text.encode("utf-8")
        from . import container
        container.gate()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self._send_body(raw)

    def _file(self, path: Path, ctype: str):
        if not path.exists():
            self._json({"error": "not found"}, 404)
            return
        body = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        self._send_body(body)

    def _lang(self, query: dict) -> str:
        """Fix the language of THIS request from `?lang=`, and answer with the code chosen.

        Called before anything else is done with the request, including the refusal
        checks, so that a refusal is worded in the language the page asked for. The
        choice is not stored anywhere: `set_lang` writes into thread-local state,
        and the thread ends together with the request.
        """
        return i18n.set_lang((query.get("lang") or [""])[0])

    def _deny(self, state_changing: bool):
        """The reason for refusal, or None. Checked before any work with the request.

        `state_changing` is not only about writing to the profile: /api/diag never
        touches a file, but it does make an outbound network request on the
        caller's behalf, and that costs something even though CORS keeps a
        foreign page from reading the reply — the request itself already went
        out. `do_GET` passes True for that one route for exactly this reason.
        """
        if not _host_is_local(self.headers.get("Host", "")):
            return _t("server.deny.foreign_host")
        if state_changing:
            origin = (self.headers.get("Origin") or "").strip()
            # curl and the CLI have no Origin — they are not a browser, and there is
            # nothing to forge there. If it is present, it must be ours: a cross-site POST
            # from an attacker's page carries that page's own Origin.
            #
            # «Ours» is the whole origin, port included. The check used to compare the
            # host name only, so any other server on this machine — a dev server on
            # localhost:3000, a page some other tool serves — could POST here and did
            # (a medication was added that way). The Host header is what the browser
            # addressed; an Origin of our own page names the same host and port.
            if origin:
                host = (self.headers.get("Host") or "").strip().lower()
                o = urlparse(origin)
                if o.scheme not in ("http", "https") or o.netloc.lower() != host \
                        or not _host_is_local(o.netloc):
                    return _t("server.deny.cross_site")
            # A browser also says where a request came from without an Origin: a
            # cross-site GET carries `Sec-Fetch-Site: cross-site` / `same-site`.
            site = (self.headers.get("Sec-Fetch-Site") or "").strip().lower()
            if site in ("cross-site", "same-site"):
                return _t("server.deny.cross_site")
        return None

    def _read_body(self):
        """The request body as an object. `None` — the body was rejected, a reply was already sent."""
        lengths = (self.headers.get_all("Content-Length", [])
                   if hasattr(self.headers, "get_all") else
                   [self.headers["Content-Length"]] if "Content-Length" in self.headers else [])
        if "Transfer-Encoding" in self.headers or len(lengths) > 1:
            # Unsupported framing must never become an empty mutating request.
            self.close_connection = True
            self._json({"error": _t("server.bad_body")}, 400)
            return None
        raw = self.headers.get("Content-Length", "")
        try:
            n = int(raw or 0)
        except ValueError:
            self._json({"error": _t("server.bad_content_length")}, 400)
            return None
        if n < 0:
            self._json({"error": _t("server.bad_content_length")}, 400)
            return None
        if n > _MAX_BODY:
            self._json({"error": _t("server.body_too_large", bytes=_MAX_BODY)}, 413)
            return None
        if not n:
            return {}
        # A body that does not parse is refused, not read as `{}`. An empty body
        # is not an empty request on every route: `/api/goal` with no `keys`
        # adopts every proposal, and `/api/choose-genome` with nothing in it
        # clears the genome path — a typo in a request rewrote the profile.
        try:
            return json.loads(self.rfile.read(n).decode("utf-8"))
        except Exception:
            self._json({"error": _t("server.bad_body")}, 400)
            return None

    def _fail(self, exc: BaseException):
        """An internal error: the details go to the owner's console, a generic one goes out.

        The `str(exc)` of a file error is an absolute path, that is, the home directory
        and the user name inside the body of an HTTP response. It should be read by the
        person who started the server, not by the one who sent the request.
        """
        from . import container as _container
        from .engine.visit import VisitSelectionChanged
        from .visit_focus import VisitFocusInvalid
        if isinstance(exc, VisitFocusInvalid):
            return self._json({"error": str(exc)}, 400)
        if isinstance(exc, VisitSelectionChanged):
            return self._json({"error": _t("visit.selection_changed")}, 409)
        if isinstance(exc, _container.ContainerError):
            # Which person's data a request may touch: a refusal the page shows,
            # with its code, so it can tell «the patient changed» from the rest.
            return self._json({"error": str(exc), "container": exc.code}, 409)
        if isinstance(exc, core.ProfileBusy):
            return self._json({"error": _t("server.profile_busy"), "reason": "profile_busy"}, 409)
        if isinstance(exc, core.SourcesUnreadable):
            # Not an internal error: the person's own settings file does not
            # read, and every answer would otherwise be about the wrong files.
            # The message names the file relative to the profile, not a path.
            return self._json({"error": str(exc), "sources_unreadable": True}, 500)
        traceback.print_exc()
        return self._json({"error": _t("server.internal_error")}, 500)

    def log_message(self, *a):  # quieter in the console
        pass

    def _wrong_view_profile(self) -> bool:
        expected = self.headers.get("X-Scholion-View-Profile")
        return bool(expected and expected != _profile_identity())

    # ---- routes ----
    def do_GET(self):
        from . import container
        try:
            with container.pinned():
                return self._do_get()
        except container.ContainerError as exc:
            return self._fail(exc)

    def _do_get(self):
        u = urlparse(self.path)
        p, q = u.path, parse_qs(u.query)
        chosen = self._lang(q)
        # /api/diag is the one GET with a real side effect off the machine — see
        # the note on _deny. Every other GET here only reads the profile.
        # /api/version/check is the second GET that leaves the machine: one request
        # to the package registry, and only because a person pressed the button.
        # And three more that were not gated at all: the drug and prescription
        # questions reach RxNorm and CPIC on the caller's behalf, and the genome
        # question answers by rsID or gene — a foreign page could not read the
        # reply, but could make the requests and time them. They take the same
        # gate as a write.
        deny = self._deny(state_changing=(p in ("/api/diag", "/api/version/check", "/api/drug",
                                                "/api/prescription-check", "/api/genome")))
        if deny:
            return self._json({"error": deny}, 403)
        if p.startswith('/api/') and p not in ('/api/ping', '/api/i18n') and self._wrong_view_profile():
            return self._json({"ok": False, "error": _t("web.context.changed"), "reason": "profile_changed"}, 409)
        try:
            if p.startswith('/api/') and p != '/api/i18n':
                from . import lifecycle
                lifecycle.record_current('read', 'web')
            if p == "/api/ping":
                # `synthetic` travels with the ping because the answer has to be true on
                # EVERY tab, not only where /api/overview happens to be fetched. A demo
                # that does not announce itself is a demo somebody mistakes for themselves.
                return self._json({"app": "Scholion", "ok": True, "version": VERSION,
                                   "synthetic": core.profile_is_synthetic(), "profile_revision": _profile_revision(),
                                   "profile_identity": _profile_identity()})
            if p == "/api/i18n":
                # The whole catalogue in one reply: the page renders its own labels
                # from the same source the reports are rendered from, so a phrase
                # cannot exist in the interface and be missing from a report.
                return self._json({"lang": chosen, "available": list(i18n.available()),
                                   "messages": i18n.messages(chosen)})
            if p == "/api/diag":
                from . import net
                # A NAME of a probe, not an address. `?url=` is gone on purpose:
                # a route reachable from any page must not accept an address to
                # fetch, and accepting one «only from the allowlist» made the
                # check a race with whoever composes the string.
                which = (q.get("target") or [""])[0]
                return self._json(net.diagnose(which) if which else net.diagnose())
            if p in ("/", "/index.html"):
                return self._file(_WEB / "index.html", "text/html; charset=utf-8")
            if p == "/doc" or p.startswith("/doc/"):
                # The documents the product's own output points at, opened where
                # the person is reading rather than at a terminal they may not
                # have. `scholion doc <name>` is the same nine files; the name
                # is resolved by the same function, which is why that function
                # now refuses anything that is not one file name.
                from . import docpage
                return self._html(docpage.page(p[5:]))
            if p == "/icon.svg":
                return self._file(_WEB / "icon.svg", "image/svg+xml")
            if p == "/dna.svg":
                return self._file(_WEB / "dna.svg", "image/svg+xml")
            if p == "/view-lifecycle.js":
                return self._file(_WEB / "view-lifecycle.js", "application/javascript; charset=utf-8")
            if p == "/system-views.js":
                return self._file(_WEB / "system-views.js", "application/javascript; charset=utf-8")
            if p == "/system-views.css":
                return self._file(_WEB / "system-views.css", "text/css; charset=utf-8")
            if p == "/measurements.js":
                return self._file(_WEB / "measurements.js", "application/javascript; charset=utf-8")
            if p == "/gene-cards.js":
                return self._file(_WEB / "gene-cards.js", "application/javascript; charset=utf-8")
            if p == "/gene-cards.css":
                return self._file(_WEB / "gene-cards.css", "text/css; charset=utf-8")
            if p == "/chart.min.js":
                return self._file(_WEB / "chart.min.js", "application/javascript; charset=utf-8")
            if p in ("/body-male.webp", "/body-female.webp"):
                # The two silhouettes the Overview draws its figure from. Files
                # rather than data inlined in the page: they are artwork under a
                # licence of their own, and a file keeps that visible.
                return self._file(_WEB / p.lstrip("/"), "image/webp")
            # The style layer (0.6.0): Crossread, the product's own, and Pico
            # fenced by `:where(.pico)`, which styles bare elements only inside `.pico`
            # while the screens not yet redrawn live there. Both vendored, so the
            # page keeps working with no network at all.
            if p == "/crossread.css":
                return self._file(_WEB / "crossread.css", "text/css; charset=utf-8")
            if p == "/favicon.ico":
                return self._file(_WEB / "favicon.ico", "image/x-icon")
            if p in ("/favicon.png", "/favicon-32.png", "/favicon-16.png", "/apple-touch-icon.png"):
                return self._file(_WEB / p.lstrip("/"), "image/png")
            if p == "/api/overview":
                period = int(q.get("period", ["365"])[0])
                if q.get("view") == ["dashboard"]:
                    return self._json(engine.overview(period, dashboard=True))
                return self._json(engine.overview(period))
            if p == "/api/insight-snapshot":
                from .insight_history import review_snapshot
                return self._json(review_snapshot())
            if p == "/api/visit-sheet":
                return self._json(engine.visit_sheet(q.get("reference", [""])[0] == "1",
                    q.get("item", []) if q.get("selection") == ["explicit"] else q.get("item"),
                    compact=q.get("compact") == ["1"],
                    visit_systems=q.get("system", []) if q.get("focus_selection") == ["explicit"] else q.get("system"),
                    visit_panels=q.get("panel"), visit_focus=q.get("focus", [""])[0]))
            if p == "/api/goal":
                return self._json(engine.goal_dashboard())
            if p == "/api/goal-suggest":
                return self._json(engine.suggest_goal_targets())
            if p == "/api/targets":
                # The route that OWNS the list «inside the corridor, outside the
                # clinician's target» (task 170); the page reads it from here.
                return self._json(engine.targets.clinician_targets_view())
            if p == "/api/labs":
                return self._json(engine.analyze_labs())
            if p == "/api/drug":
                return self._json(engine.check_drug_gene((q.get("name") or [""])[0]))
            if p == "/api/suggest-tests":
                return self._json(engine.suggest_tests())
            if p == "/api/genome":
                return self._json(engine.genome_lookup(
                    rsid=(q.get("rsid") or [None])[0], gene=(q.get("gene") or [None])[0]))
            if p == "/api/gene-knowledge":
                from . import variant_annotations
                result = variant_annotations.reference(
                    (q.get("gene") or [""])[0], (q.get("variant") or [""])[0],
                    offset=int((q.get("offset") or ["0"])[0]),
                    limit=int((q.get("limit") or ["20"])[0]),
                    kind=(q.get("kind") or ["natural"])[0], query=(q.get("query") or [""])[0])
                if result.get("kind") == "gene_review_table":
                    from . import gene_review_table
                    if (q.get("format") or [""])[0] == "xlsx":
                        from . import gene_review_xlsx
                        return self._download(gene_review_xlsx.workbook(result), "scholion-gene-review.xlsx",
                                              "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                    if (q.get("format") or [""])[0] == "grid":
                        return self._json(gene_review_table.grid(result))
                return self._json(result)
            if p == "/api/y-lineage":
                from . import y_lineage
                return self._json(y_lineage.report())
            if p == "/api/mitochondria":
                from . import mitochondria
                return self._json(mitochondria.report())
            if p == "/api/genome-status":
                return self._json({**engine.genome_status(), "gaps": core.genome_gaps()})
            if p == "/api/second-opinion":
                return self._json(engine.second_opinion())
            if p == "/api/radar":
                return self._json(engine.health_radar())
            if p == "/api/prescription-check":
                return self._json(engine.check_new_prescription((q.get("name") or [""])[0]))
            if p == "/api/medications":
                return self._json(engine.medications_view())
            if p == "/api/limits":
                from . import limits as _lim
                return self._json(_lim.report())
            if p == "/api/limits/bed":
                # Task 5: the same list the command writes. JSON by default so
                # the page can say what it holds before offering it; `?download=1`
                # is the file itself, named for the person who will receive it.
                from . import limits as _lim
                panels = [x.strip() for v in q.get("panel", []) for x in v.split(",") if x.strip()]
                exact = (q.get("exact") or [""])[0] == "1"
                res = _lim.weak_regions_bed(panels, exact=True) if exact else _lim.weak_regions_bed(panels)
                if (q.get("download") or [""])[0] == "1" and res.get("ok") and res.get("bed"):
                    return self._download(res["bed"], "scholion_exact_gaps.bed" if exact else "scholion_weak_genes.bed")
                return self._json(res)
            if p == "/api/evidence-levels":
                from .engine import panel_gate as _pg
                return self._json(_pg.legend())
            if p == "/api/markers":
                return self._json({"markers": _marker_catalog()})
            if p == "/api/metrics":
                return self._json(engine.metrics_summary())
            if p == "/api/focus":
                return self._json(engine.focus_dashboard())
            if p == "/api/lifestyle-brief":
                return self._json(engine.lifestyle_brief())
            if p == "/api/panel":
                # The panel as the catalogue describes it: references, no person.
                return self._json(engine.panel_description((q.get("key") or [""])[0] or None))
            if p == "/api/brief-review":
                # What arrived since a brief block was read, and the request a
                # person hands to the assistant. Reads; the verdict stays theirs.
                return self._json(engine.brief_review((q.get("block") or [""])[0] or None))
            if p == "/api/lifestyle":
                return self._json(engine.lifestyle((q.get('cgm_report') or [''])[0]))
            if p == "/api/screen":
                return self._json(engine.screen((q.get("class") or [""])[0] or None))
            if p == "/api/systems":
                view = q.get("view", [""])[0]
                if view in ("navigation", "summary"):
                    return self._json(engine.systems(view=view))
                return self._json(engine.systems((q.get("register") or [None])[0]))
            if p == "/api/system":
                # One system as a card; the register is the density, never
                # the verdict. With no key the answer names the systems.
                return self._json(engine.system((q.get("key") or [""])[0],
                                                (q.get("register") or ["patient"])[0]))
            if p == "/api/acmg":
                return self._json(engine.acmg_findings())
            if p == "/api/clinvar":
                return self._json(engine.clinvar_findings(int((q.get("limit") or ["200"])[0])))
            if p == "/api/prs":
                return self._json(engine.prs_findings())
            if p == "/api/lipid-genetics":
                return self._json(engine.lipid_genetics())
            if p == "/api/longevity":
                return self._json(engine.longevity_findings())
            if p == "/api/version":
                from . import updates as _upd
                return self._json(_upd.status())
            if p == "/api/version/check":
                from . import updates as _upd
                return self._json(_upd.check_registry())
            if p == "/api/recompute":
                from . import recompute as _rc
                return self._json(_rc.plan())
            if p == "/api/recompute/status":
                from . import recompute as _rc
                return self._json(_rc.status())
            if p == "/api/genome-updates":
                refusal = _update_refusal()
                return self._json({**engine.genome_updates(), "running": _UPD["running"],
                                   "can_refresh": refusal is None,
                                   "refresh_refusal": _t(refusal) if refusal else None})
            if p == "/api/update-status":
                return self._json({"running": _UPD["running"], "rc": _UPD["rc"],
                                   "tail": _UPD["log"],
                                   "hint": _t(_UPD["hint"]) if _UPD["hint"] else ""})
            if p == "/api/sources":
                return self._json(engine.provenance())
            if p == "/api/reference-updates":
                from . import reference_updates
                from .net import reference_error
                try:
                    token = (q.get("token") or [""])[0]
                    return self._json(reference_updates.diff(token,
                        int((q.get("offset") or ["0"])[0]), int((q.get("limit") or ["20"])[0]))
                        if token else reference_updates.status())
                except core.ProfileBusy:
                    raise
                except (ValueError, RuntimeError) as exc:
                    return self._json({"error": reference_error(exc)}, 400 if isinstance(exc, ValueError) else 409)
            if p == "/api/patients":
                from . import container as _container
                return self._json(_container.listing())
            if p == "/api/source-config":
                return self._json({"folders": core.source_config()})
            if p == "/api/assistant":
                from . import assistant
                return self._json(assistant.status())
            return self._json({"error": "unknown route"}, 404)
        except Exception as e:
            return self._fail(e)

    def do_POST(self):
        # The integrity gate (task 192): whatever this request writes goes into
        # the container that was active when it arrived, or is refused.
        from . import container as _container
        try:
            if urlparse(self.path).path in ("/api/use", "/api/export", "/api/erase"):
                return self._do_post()  # selection itself intentionally changes the context
            with _container.pinned():
                return self._do_post()
        except _container.ContainerError as e:
            return self._fail(e)

    def _do_post(self):
        u = urlparse(self.path)
        self._lang(parse_qs(u.query))
        deny = self._deny(state_changing=True)
        if deny:
            return self._json({"error": deny}, 403)
        if u.path not in ("/api/use", "/api/export", "/api/erase") and self._wrong_view_profile():
            return self._json({"ok": False, "error": _t("web.context.changed"), "reason": "profile_changed"}, 409)
        body = self._read_body()
        if body is None:
            return None
        try:
            if u.path == "/api/prs/compare":
                from .pgs_runs import dispatch
                return self._json(dispatch(body))
            if u.path not in ('/api/export', '/api/erase', '/api/use'):
                from . import lifecycle
                lifecycle.record_current('write', 'web')
            if u.path == "/api/export":
                from . import lifecycle
                return self._json(lifecycle.export(str(body.get("id") or ""),
                                                   str(body.get("to") or ""), surface="web"))
            if u.path == "/api/erase":
                from . import lifecycle
                return self._json(lifecycle.erase(str(body.get("id") or ""),
                                                  confirm=str(body.get("confirm") or ""),
                                                  digest=str(body.get("digest") or ""), surface="web"))
            if u.path == "/api/y-lineage":
                from . import y_lineage
                return self._json(y_lineage.analyze(body.get("confirm") is True, body.get("cancel") is True,
                                                   body.get("prepare_data") is True))
            if u.path == "/api/mitochondria":
                from . import mitochondria
                return self._json(mitochondria.analyze(body.get("confirm") is True,
                                                     body.get("cancel") is True,
                                                     annotations_only=body.get("annotations_only") is True,
                                                     sample_material=body.get("sample_material"),
                                                     sample_date=body.get("sample_date")))
            if u.path == "/api/reference-updates":
                from . import reference_updates
                from .net import reference_error
                try:
                    action = body.get("action")
                    if action == "check":
                        return self._json(reference_updates.start())
                    if action == "accept":
                        return self._json(reference_updates.accept(str(body.get("token") or "")))
                    if action in ("cancel", "discard"):
                        return self._json(reference_updates.cancel(discard=action == "discard"))
                    if action == "schedule":
                        return self._json(reference_updates.configure(body.get("enabled"), body.get("interval_months", 3)))
                    return self._json({"error": "Unknown reference update action"}, 400)
                except core.ProfileBusy:
                    raise
                except (ValueError, RuntimeError) as exc:
                    return self._json({"error": reference_error(exc)}, 400 if isinstance(exc, ValueError) else 409)
            if u.path == "/api/labs":
                return self._json(store.add_lab_point(
                    body.get("marker", ""), body.get("date", ""), body.get("value"),
                    name=body.get("name"), unit=body.get("unit"),
                    ref_low=body.get("ref_low"), ref_high=body.get("ref_high"),
                    direction=body.get("direction"), date_source="manual",
                    confirm_exact=body.get("confirm_exact") is True,
                    subject="owner"))
            if u.path == "/api/use":
                # A person picked another patient. The server keeps no copy of
                # the old one: every path is resolved again on the next request.
                from . import container as _container
                try:
                    return self._json(_container.use(str(body.get("id") or ""), surface='web'))
                except _container.ContainerError as e:
                    # A refusal the person can act on — an unknown ID, one
                    # machine with one person — in the shape of every write.
                    return self._json({"ok": False, "error": str(e), "container": e.code})
            if u.path == "/api/version/seen":
                # A person pressed «Understood» under the update note: the data is
                # now used with this build. The only write, and it is a marker.
                from . import updates as _upd
                return self._json(_upd.mark_seen())
            if u.path == "/api/update":
                # A person pressed «Install» in the menu and confirmed it: the newer
                # build goes into the environment this server runs from. The body
                # must say so — a bare POST installs nothing.
                from . import upgrade as _upg
                from . import format as _fmt
                res = _upg.install(confirm=body.get("confirm") is True)
                return self._json({**res, "report": _fmt.update_install_report(res)})
            if u.path == "/api/targets":
                if body.get('action') == 'origin':
                    return self._json(store.set_goal_origin(body.get('goal_id'), body.get('origin'), body.get('reason')))
                # Entered, never derived: the body carries who set it and when,
                # and the store refuses a target without either.
                return self._json(store.set_clinician_target(
                    body.get("marker", ""), low=body.get("low"), high=body.get("high"),
                    value=body.get("value"), unit=body.get("unit"),
                    set_by=body.get("set_by") or "", set_on=body.get("set_on") or "",
                    note=body.get("note") or "", subject="owner"))
            if u.path == "/api/targets/remove":
                return self._json(store.remove_clinician_target(body.get("marker", "")))
            if u.path == "/api/brief-reviewed":
                # The wording was read against the newer numbers and still holds.
                # Only a person can say that, which is why it is a button and not
                # a rule.
                r = store.mark_brief_reviewed(body.get("block", ""))
                core.reset_cache()
                return self._json(r)
            if u.path == "/api/secondary-standard":
                from .secondary_findings import choose
                if body.get("confirm") is not True:
                    return self._json({"ok": False, "reason": "confirmation_required",
                                       "message": _t("acmg.standard.confirm")}, 400)
                return self._json(choose(str(body.get("standard") or "")))
            if u.path == "/api/choose-genome":
                # The one question about the genome that a program may not answer
                # for the person, asked where they are already looking at the
                # names.
                path = body.get("path", "") if "path" in body or not ("bam" in body or "reference" in body) else None
                r = store.connect_genome(path, bam=body.get("bam") if "bam" in body else None,
                                         reference=body.get("reference") if "reference" in body else None)
                core.reset_cache()
                return self._json(r)
            if u.path == "/api/goal":
                # The keys the reader ticked, not the whole proposal set: the
                # choice of which targets to adopt is theirs, and a POST that
                # wrote all of them would have made the tick boxes decoration.
                want = set(body.get("keys") or [])
                sug = engine.suggest_goal_targets()
                picked = [p for p in sug["proposals"] if p["key"] in want] if "keys" in body \
                    else sug["proposals"]
                return self._json(store.write_goal_targets(picked))
            if u.path == "/api/insight-snapshot":
                from .insight_history import review_snapshot
                return self._json(review_snapshot(str(body.get("confirm") or "")))
            if u.path == "/api/medications":
                return self._json(store.add_medication(
                    body.get("name", ""), body.get("dose", ""), body.get("note", ""),
                    status=body.get("status"), start_date=body.get("start_date"),
                    control=body.get("control"), subject="owner"))
            if u.path == "/api/medications/remove":
                return self._json(store.remove_medication(body.get("name", "")))
            if u.path == "/api/metrics":
                return self._json(store.add_metric_point(
                    body.get("metric", ""), body.get("date", ""), body.get("value"),
                    name=body.get("name"), unit=body.get("unit"),
                    ref_low=body.get("ref_low"), ref_high=body.get("ref_high"),
                    direction=body.get("direction"), subject="owner"))
            if u.path == "/api/focus/log":
                return self._json(store.add_focus_entry(
                    body.get("date", ""), alcohol=body.get("alcohol") or "",
                    atenolol=bool(body.get("atenolol")), late_meal=bool(body.get("late_meal")),
                    note=body.get("note") or "",
                    factors=[str(x) for x in (body.get("factors") or []) if isinstance(x, str)],
                    response=body.get("response")))
            if u.path == "/api/metrics/profile":
                return self._json(store.update_metric_profile(body))
            if u.path == "/api/pick-folder":
                domain = body.get("domain", "")
                from . import container as _container
                expected = body.get("container_id")
                if expected is not None and expected != _container.named().get("id"):
                    return self._json({"ok": False, "reason": "container_changed", "error": _t("folder.context_changed")})
                # the path can be passed directly (manual entry), otherwise the native dialog
                if not isinstance(domain, str) or not domain.strip():
                    return self._json({"ok": False, "reason": "invalid_domain", "error": _t("store.unknown_source")})
                if "path" in body:
                    path = body["path"]
                    if isinstance(path, str) and path.strip():
                        from .folder_picker import probe
                        checked = probe(path)
                        if not checked["ok"]:
                            return self._json(checked)
                    return self._json(store.set_source_folder(domain, path))
                res = _choose_folder_native(_t(_PICK_PROMPTS.get(domain, "server.pick.default")))
                if not res.get("ok"):
                    return self._json(res)
                if body.get("preview") is True:
                    return self._json(res)
                saved = store.set_source_folder(domain, res["path"])
                return self._json({**saved, "path": res["path"]})
            if u.path == "/api/clear-folder":
                return self._json(store.clear_source_folder(body.get("domain", "")))
            if u.path == "/api/recompute":
                # Nothing starts without the confirmation the page asks for: a
                # recompute rewrites profile files for minutes.
                from . import recompute as _rc
                if body.get("confirm") is not True:
                    return self._json({"started": False, "reason": "not_confirmed", "plan": _rc.plan()})
                return self._json(_rc.start_in_background())
            if u.path == "/api/recompute/stop":
                from . import recompute as _rc
                return self._json(_rc.stop())
            if u.path == "/api/run-update":
                refusal = _update_refusal()
                if refusal:
                    return self._json({"started": False, "reason": refusal.rsplit(".", 1)[-1],
                                       "message": _t(refusal)})
                if _UPD["running"]:
                    return self._json({"started": False, "busy": True})
                _run_update_bg()
                return self._json({"started": True})
            if u.path == "/api/wearable-primary":
                # Which device answers where two of them measured the same thing.
                # Validated against the devices this build can read, so a typo
                # cannot silently mean «nobody», which looks identical on screen.
                from . import store as _st, wearables as _wear
                name = (body.get("device") or "").strip()
                # `none` passes too: «I do not wear one» is an answer, and the
                # page has to be able to give it. Everything else is still a typo
                # until proven otherwise.
                if name not in {k["source"] for k in _wear.KINDS} | {core.NO_WEARABLE}:
                    return self._json({"ok": False, "error": _t("wearables.unknown_device",
                                                                name=name or "—")})
                return self._json(_st.update_metric_profile({"wearable_primary": name}))
            if u.path == "/api/ingest-wearable":
                from . import wearables as _wear
                return self._json(_wear.reingest(body.get("path") or None,
                                                 source=body.get("device") or None))
            if u.path == "/api/ingest-garmin":
                from . import garmin
                return self._json(garmin.reingest(body.get("path") or None))
            if u.path == "/api/ingest-studies":
                folder = body.get("path") or core.source_config().get("labs_docs")
                if not folder:
                    return self._json({"ok": False, "error": _t("server.no_studies_folder")})
                from . import ingest_studies
                return self._json(ingest_studies.ingest(folder, force=bool(body.get("force")),
                     dry_run=bool(body.get("preview")), approval=str(body.get("confirm") or "")))
            if u.path == "/api/ingest-labs":
                folder = body.get("path") or core.source_config().get("labs_docs")
                if not folder:
                    return self._json({"ok": False, "error": _t("server.no_labs_folder")})
                from . import ingest_labs
                if ("approve" in body and not body.get("approve")) or (
                        (body.get("dry_run") or body.get("approve")) and
                        (body.get("archive_preview") or body.get("approve_archive"))):
                    return self._json({"ok": False, "error": _t("archive.changed")})
                if body.get("archive_preview") or body.get("approve_archive"):
                    from . import lab_archive
                    return self._json(lab_archive.run(folder, approval=body.get("approve_archive") or ""))
                return self._json(ingest_labs.ingest(folder, force=bool(body.get("force")),
                                  dry_run=bool(body.get("dry_run")), approval=body.get("approve") or ""))
            if u.path == "/api/assistant/context":
                # POST, not GET: the reply contains personal data, and a method that
                # changes or hands out state must not be callable by an image on a foreign
                # page. The file is written next to the profile so that the text can be
                # opened and read with one's own eyes before pasting it into a model.
                from . import assistant
                txt = assistant.context_bundle()
                out = Path(core.profile_dir()) / "assistant_context.txt"
                try:
                    out.write_text(txt, encoding="utf-8")
                    if os.name == "posix":
                        os.chmod(out, 0o600)   # the file contains personal data
                    saved = str(out)
                except OSError as e:
                    saved = _t("server.context_not_saved", error=e)
                return self._json({"ok": True, "text": txt, "chars": len(txt), "saved": saved})
            return self._json({"error": "unknown route"}, 404)
        except Exception as e:
            return self._fail(e)


class _Server(ThreadingHTTPServer):
    allow_reuse_address = True   # reuse a socket in TIME_WAIT
    daemon_threads = True


def _already_ours(host: str, port: int) -> bool:
    """Is it OUR Scholion that is already sitting on the port?"""
    import urllib.request
    try:
        with urllib.request.urlopen(f"http://{host}:{port}/api/ping", timeout=1.5) as r:
            if (r.headers.get("Content-Type", "").split(";", 1)[0] != "application/json"
                    or not r.headers.get("Server", "").startswith("Scholion/")):
                return False
            body = r.read(4097)
            if len(body) > 4096:
                return False
            data = json.loads(body)
            return (isinstance(data, dict) and data.get("app") == "Scholion"
                    and data.get("ok") is True and data.get("version") == VERSION)
    except Exception:  # quiet: a failed probe means «not ours»: another port is taken, no data is read
        return False


def warm_up() -> int:
    """Prepare bounded indexed positions, never all invisible system cards.

    Building every detailed panel competed with the requested first screen for
    CPU and disk. Panels still read their full data when opened. Return the
    number of cached region results, or zero on an optional warm-up failure.
    """
    try:
        from . import genome as _genome
        with core.reading_session():
            _genome._prefetch_catalogue_rows()
        return len(_genome._REGION_CACHE)
    except Exception as exc:                                         # noqa: BLE001
        # Named on stderr rather than hidden: a warm-up that fails costs the
        # person nothing, but the reason is a defect worth reading.
        print(f"warm-up skipped: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
        return 0


def _startup_selfcheck(profile: Path, repo: Path) -> None:
    """Keep PDF reconciliation off the web interpreter, with its data root fixed."""
    environment = dict(os.environ)
    environment["SCHOLION_PROFILE_DIR"] = str(profile)
    environment["SCHOLION_REPO_DIR"] = str(repo)
    # Use this exact source tree or installed wheel, even when serve was called
    # from elsewhere. No source-only helper is needed in the installed package.
    environment["PYTHONPATH"] = str(Path(__file__).resolve().parent.parent)
    program = ("from scholion import reconcile; "
               "print(reconcile.selfcheck_summary(reconcile.reconcile()), flush=True)")
    try:
        result = subprocess.run([sys.executable, "-c", program], env=environment,
                                capture_output=True, text=True, timeout=300,
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if result.returncode != 0:
            raise RuntimeError((result.stderr or result.stdout).strip()[:300])
        print(result.stdout.rstrip(), flush=True)
    except Exception as exc:                                         # noqa: BLE001
        # Optional startup reporting must not stop serving; the failure is named.
        print(_t("server.selfcheck_skipped", error=exc), flush=True)


def serve(host: str = "127.0.0.1", port: int = 1521, open_browser: bool = True, tries: int = 12) -> None:
    """Bring the server up. If the port is taken by OUR own older instance — open the browser on it.
    If it is taken by something else — take the next free port. The browser opens automatically."""
    import errno
    import threading
    import webbrowser

    # The bind address is a security boundary, not a convenience. The README says
    # the data does not leave the machine, and that promise is only kept while the
    # socket listens on loopback. A non-loopback host (0.0.0.0, a LAN address)
    # exposes the whole profile to the network — and the Host-header check is not a
    # substitute, because Host is set by the client. So a non-loopback bind is
    # refused unless the person says out loud, in the environment, that they mean
    # it — the same shape as SCHOLION_TLS_INSECURE elsewhere.
    if host not in _LOCAL_HOSTS and os.environ.get("SCHOLION_ALLOW_REMOTE", "").strip() not in ("1", "true", "yes"):
        raise SystemExit(_t("server.remote_bind_refused", host=host))

    # A settings file that does not read is said at start-up, before anything
    # is answered from the wrong files; every API call repeats it (see _fail).
    try:
        core.source_config()
    except core.SourcesUnreadable as e:
        print(f"⚠️  {e}", flush=True)

    # Parsing PDFs shares the interpreter lock even on a background thread.
    # Pin the selected roots before starting the separate reconciliation process.
    threading.Thread(target=_startup_selfcheck,
                     args=(core.profile_dir().resolve(), core.repo_dir().resolve()), daemon=True).start()

    # 1) our instance is already running on the requested port → open the browser
    if _already_ours(host, port):
        url = f"http://{host}:{port}"
        print(_t("server.already_running", url=url))
        if open_browser:
            webbrowser.open(url)
        return

    # 2) find a free port (the requested one or the next)
    httpd = None
    chosen = None
    for p in range(port, port + tries):
        try:
            httpd = _Server((host, p), Handler)
            chosen = p
            break
        except OSError as e:
            if e.errno in (errno.EADDRINUSE, 48, 98):
                continue
            raise
    if httpd is None:
        print(_t("server.no_free_port", first=port, last=port + tries - 1))
        return

    url = f"http://{host}:{chosen}"
    if chosen != port:
        print(_t("server.port_busy", wanted=port, chosen=chosen))
    print(_t("server.listening", url=url))
    print(_t("server.profile", path=core.profile_dir()))

    threading.Thread(target=warm_up, daemon=True).start()
    from . import reference_updates
    reference_updates.start_scheduler()
    if open_browser:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n" + _t("server.stopped"))
        httpd.shutdown()
