"""Bridge to just-prs-mcp (polygenic risks, PGS Catalog) — WITHOUT dependencies.

Privacy architecture: the heavy PRS computation is done by a separate process
`uvx just-prs-mcp stdio` (Python 3.13, its own isolated env). Our module is only
a thin MCP client over stdio built on the standard library, and runs under the
application's Python 3.11. The genome does NOT leave the machine: only the local
path to the VCF is passed to just-prs; only public PGS Catalog scoring files go out.

Required on the machine: `uv`/`uvx` (https://docs.astral.sh/uv). The package is
installed and cached automatically on the first call.

CLI:
    python3 -m scholion.prs selftest              # transport check (offline)
    python3 -m scholion.prs report --vcf VCF.gz   # PRS over the trait catalogue
"""
from __future__ import annotations
import json
import os
import subprocess
import re
from pathlib import Path
from typing import Callable, Optional

from .i18n import plural as _plural, t as _t
from .pgs_validation import model_matches_outcome, number, orientation_unresolved, reference_snapshot, validate
from .pgs_scoring import ScoringVCF, product_model
from .pgs_reference import calibration_for, has_independent_reference
from .pgs_reference_revision import calibration as corrected_calibration, reuse_complete_score, model as reference_model

_DEFAULT_PKG = "just-prs-mcp@0.5.0"
PRS_PYTHON = "3.13"
PRS_LIBRARY_PIN = "just-prs==0.12.7"


def _prs_pkg() -> str:
    """The uvx package spec, pinned by default and validated if overridden.

    PRS_MCP_PKG existed as an undocumented override, and uvx runs whatever spec
    it is given — so an attacker who can set one environment variable could point
    it at an arbitrary package and gain code execution. The override stays (it is
    useful for testing a local build) but only a bare `name` or `name@version`
    of the ordinary character set is accepted; anything else falls back to the
    pinned default rather than being run.
    """
    raw = os.environ.get("PRS_MCP_PKG", "").strip()
    if raw and re.match(r"^[A-Za-z0-9][A-Za-z0-9._-]*(@[A-Za-z0-9][A-Za-z0-9._+-]*)?$", raw):
        return raw
    return _DEFAULT_PKG


PKG = _prs_pkg()
_TRAITS = Path(__file__).resolve().parent / "knowledge" / "prs_traits.json"

#: What the sidecar's own dependency declaration leaves open, closed here.
#: just-prs-mcp 0.1.3 declares `fastmcp[tasks]>=3.4.2` with no upper bound. Since
#: 17.08.2026 the index carries fastmcp 4.x, where the tasks extension is a
#: separate distribution that the server has to register itself — and 0.1.3,
#: written against 3.x, does not. Left to resolve freely, every fresh uvx cache
#: took 4.x and the server died at start-up, before the first request, taking
#: the whole PRS layer with it (`prs`, `/api/prs`, the monthly reanalysis).
#: Observed on 05.09.2026; with the constraint the resolution is fastmcp 3.4.7
#: and the control trait reproduces the August number exactly (task 129).
#: `src/ingest/prs_constraints.txt` carries the same lines with the full account,
#: for the shell path; a test holds the two copies together.
PRS_CONSTRAINTS = ("fastmcp<4", PRS_LIBRARY_PIN)


def _constraint_file() -> Path:
    """The file `uv` reads through UV_CONSTRAINT — written from PRS_CONSTRAINTS.

    An installed copy has no `src/ingest` beside it (the wheel carries only this
    package), so the file is written into a private, uniquely named temporary
    file and removed when the sidecar closes. The tree's own copy is not read — one source of truth, and the
    test is what keeps the shell copy in step with it.
    """
    import tempfile
    fd, name = tempfile.mkstemp(prefix="scholion-prs-constraints-", suffix=".txt")
    p = Path(name)
    with os.fdopen(fd, "w", encoding="utf-8") as out:
        out.write("".join(f"{c}\n" for c in PRS_CONSTRAINTS))
    return p


class PrsUnavailable(RuntimeError):
    """uvx/the server is unavailable — we show a tidy placeholder in the UI."""


class PrsCancelled(RuntimeError):
    """A requested stop interrupted the isolated scorer."""


class PrsToolError(RuntimeError):
    """The sidecar answered with an error for a requested model operation."""


class _MCP:
    """A minimal synchronous MCP client over stdio (line-delimited JSON-RPC)."""

    def __init__(self, mode: str = "essentials", timeout: float = 600.0,
                 cancelled: Optional[Callable[[], bool]] = None):
        self.timeout = timeout
        self.cancelled = cancelled
        from . import net as _net
        if _net.offline():
            # SCHOLION_OFFLINE=1 must be a single, honest switch: uvx would reach
            # PyPI to fetch/refresh the package, so «offline» has to stop it here
            # too, not only the direct urllib calls.
            raise PrsUnavailable(_t("prs.offline"))
        env = dict(os.environ)
        env.setdefault("PRS_MCP_MODE", mode)
        # Cold sidecar installations fetch many public wheels. Bound parallel
        # transfers and allow a slow network to recover; respect explicit uv settings.
        env.setdefault("UV_CONCURRENT_DOWNLOADS", "4")
        env.setdefault("UV_HTTP_TIMEOUT", "90")
        env.setdefault("UV_HTTP_CONNECT_TIMEOUT", "30")
        env.setdefault("UV_HTTP_RETRIES", "5")
        # The model header read here must be the file the sidecar actually uses.
        env["PRS_MCP_CACHE_DIR"] = str(_cache_root())
        # setdefault, not assignment: an owner who has pointed UV_CONSTRAINT at
        # their own file (a newer sidecar, a local build) is not overruled.
        self._owned_constraint = None
        if "UV_CONSTRAINT" not in env:
            self._owned_constraint = _constraint_file()
            env["UV_CONSTRAINT"] = str(self._owned_constraint)
        self._constraint = env["UV_CONSTRAINT"]
        # Only the audited reference-quality contract can establish provenance.
        # A custom dependency resolution remains usable for diagnostic scores.
        try:
            pins = {line.strip() for line in Path(self._constraint).read_text(encoding="utf-8").splitlines()
                    if line.strip() and not line.lstrip().startswith("#")}
        except (OSError, UnicodeError):
            pins = set()
        self.reference_contract_verified = PKG == _DEFAULT_PKG and PRS_LIBRARY_PIN in pins
        try:
            # stderr is inherited → the server's logs/progress are visible live (it does not «hang silently»)
            self.p = subprocess.Popen(
                ["uvx", "--python", PRS_PYTHON, PKG, "stdio"],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=None,
                env=env, text=True, bufsize=1,
            )
        except FileNotFoundError as e:
            self.close()
            raise PrsUnavailable(_t("prs.no_uvx")) from e
        except Exception:
            self.close()
            raise
        import queue
        import threading
        self._closed = threading.Event()
        self._lines: queue.Queue[str] = queue.Queue()
        def read_lines():
            try:
                while not self._closed.is_set():
                    line = self.p.stdout.readline()
                    if not isinstance(line, str):
                        line = ""
                    self._lines.put(line)
                    if not line:
                        break
            finally:
                self._lines.put("")
        threading.Thread(target=read_lines, daemon=True).start()
        self._id = 0
        try:
            self._init()
        except Exception:
            self.close()
            raise

    def _send(self, obj):
        self.p.stdin.write(json.dumps(obj) + "\n")
        self.p.stdin.flush()

    def _read_id(self, want):
        import queue
        import time
        deadline = time.monotonic() + self.timeout
        for _ in range(10000):
            if self.cancelled is not None and self.cancelled():
                raise PrsCancelled(_t("prs.recompute.stopped"))
            if time.monotonic() >= deadline:
                raise PrsUnavailable(_t("prs.server_timeout"))
            try:
                line = self._lines.get(timeout=0.25)
            except queue.Empty:
                continue
            if not line:
                # The server's own last words went to stderr, which is inherited
                # and therefore already on the owner's screen — but the exception
                # is what reaches the log and the UI, and «exited without an
                # answer» named no cause. The one cause seen so far is named
                # here, with the constraint that is meant to prevent it, so that
                # a recurrence reads as «the pin was not applied» rather than as
                # a server that fell silent for no reason.
                code = self.p.poll()
                raise PrsUnavailable(_t("prs.server_silent_why",
                                        code="?" if code is None else code,
                                        constraint=" ".join(PRS_CONSTRAINTS)))
            try:
                msg = json.loads(line)
            except ValueError:
                continue
            if msg.get("id") == want:
                if "error" in msg:
                    raise RuntimeError(msg["error"].get("message", "MCP error"))
                return msg.get("result", {})

    def _init(self):
        self._id += 1
        self._send({"jsonrpc": "2.0", "id": self._id, "method": "initialize",
                    "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                               "clientInfo": {"name": "scholion", "version": "1"}}})
        self._read_id(self._id)
        self._send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def call(self, name, args):
        """Use the pinned sidecar's job protocol and explicit called-site policy."""
        if PKG != _DEFAULT_PKG:
            return self._call(name, args)
        import time
        args = dict(args)
        if name in ("compute_prs", "compute_prs_by_trait"):
            args.update(reference_restoration="off", genotype_input_mode="all_sites")
        if name == "compute_prs" and args.get("genome_build") in ("GRCh37", "GRCh38"):
            from .prs_recompute import _model_file
            _model_file(args["pgs_id"], args["genome_build"], self.cancelled)
        if name == "compute_prs_by_trait":
            path = args.pop("vcf_path")
            args.pop("genotypes_path", None)
            args["samples"] = ["sample=" + path]
            args.setdefault("profile", "curated")
        result = self._call(name, args)
        if name not in ("normalize_vcf", "compute_prs_by_trait"):
            return result
        deadline = time.monotonic() + self.timeout
        while isinstance(result, dict) and result.get("status") in ("queued", "running"):
            if time.monotonic() >= deadline:
                raise PrsUnavailable(_t("prs.server_timeout"))
            result = self._call("prs_job_status", {"job_id": result["job_id"], "wait_seconds": 10})
        if isinstance(result, dict) and result.get("status") == "failed":
            raise PrsToolError(str(result.get("error") or result.get("message")))
        if isinstance(result, dict) and result.get("status") == "done" and "job_id" in result:
            result = result.get("result")
        if name == "compute_prs_by_trait" and isinstance(result, dict) and "reports" in result:
            reports = result["reports"]
            if len(reports) != 1:
                raise PrsToolError("Expected one sample in the trait report")
            result = reports[0]
        return result

    def _call(self, name, args):
        self._id += 1
        self._send({"jsonrpc": "2.0", "id": self._id, "method": "tools/call",
                    "params": {"name": name, "arguments": args}})
        res = self._read_id(self._id)
        # FastMCP marks a tool error with isError=true (argument validation, an
        # unknown tool and so on) — we raise it as an exception, not an «empty» reply.
        if isinstance(res, dict) and res.get("isError"):
            txt = ""
            for item in (res.get("content") or []):
                if item.get("type") == "text":
                    txt += item.get("text", "")
            raise PrsToolError(txt or "tool error")
        # either a structured result or textual JSON in content[]
        if isinstance(res, dict) and res.get("structuredContent") is not None:
            sc = res["structuredContent"]
            if isinstance(sc, dict) and "job_id" in sc and "status" in sc:
                return sc
            return sc.get("result", sc) if isinstance(sc, dict) else sc
        for item in (res.get("content") or []):
            if item.get("type") == "text":
                try:
                    return json.loads(item["text"])
                except ValueError:
                    return item["text"]
        return res

    def close(self):
        if getattr(self, "_closed", None) is not None:
            self._closed.set()
        try:
            self.p.terminate()
            try:
                self.p.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.p.kill()
                self.p.wait()
        except Exception:  # quiet: best-effort cleanup of the helper process after the call
            pass
        if self._owned_constraint is not None:
            self._owned_constraint.unlink(missing_ok=True)
            self._owned_constraint = None


class _DeferredMCP:
    """Use the sidecar only for operations lacking a local implementation."""

    def __init__(self, cancelled=None):
        self.cancelled = cancelled
        self.client = None

    @property
    def reference_contract_verified(self):
        return bool(self.client and getattr(self.client, "reference_contract_verified", True))

    def call(self, name, args):
        if self.client is None:
            self.client = _MCP(cancelled=self.cancelled) if self.cancelled is not None else _MCP()
        return self.client.call(name, args)

    def close(self):
        if self.client is not None:
            self.client.close()


def selftest() -> dict:
    """Transport check without the network: assess_quality is pure logic."""
    m = _MCP()
    try:
        return {"ok": True, "assess": m.call("assess_quality",
                {"match_rate": 0.98, "auroc": 0.65, "percentile": 88})}
    finally:
        m.close()


def _load_traits():
    """The curated panel, with the printed fields already in the current language.

    Through `core`, and not by reading the file, because `label` and `category` are
    per-language maps: read raw, a map would travel into prs_results.json and print
    there as `{'en': …}`.
    """
    if _TRAITS.exists():
        from .core import _read_knowledge
        return _read_knowledge("prs_traits.json").get("traits", [])
    return []


def _extract_path(res):
    """Pull the path to the normalised Parquet out of the normalize_vcf reply."""
    if isinstance(res, str):
        return res if res.endswith(".parquet") else None
    if isinstance(res, dict):
        for k in ("genotypes_path", "output_path", "parquet_path", "normalized_path", "path"):
            v = res.get(k)
            if isinstance(v, str) and v.endswith(".parquet"):
                return v
        for k in ("genotypes_path", "output_path", "parquet_path", "normalized_path", "path"):
            v = res.get(k)
            if isinstance(v, str) and v:
                return v
    return None


def _num(x, default=0.0):
    return x if isinstance(x, (int, float)) else default


def _rows_of(rep):
    if isinstance(rep, dict):
        return rep.get("rows") or []
    return []


_QRANK = {"High": 3, "Moderate": 2, "Low": 1, "Very Low": 0}


def _cache_root() -> Path:
    import sys
    configured = os.environ.get("PRS_MCP_CACHE_DIR") or os.environ.get("PRS_CACHE_DIR")
    if configured:
        return Path(configured).expanduser()
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Caches" / "just-prs"
    if sys.platform == "win32":
        return Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))) / "just-prs" / "Cache"
    return Path(os.environ.get("XDG_CACHE_HOME", str(Path.home() / ".cache"))) / "just-prs"


def _cache_child(root: Path, *parts: str) -> Path:
    """Keep cache reads and writes under the configured, resolved cache root."""
    try:
        path = root.joinpath(*parts)
        contained = path.resolve().is_relative_to(root.resolve())
    except RuntimeError as error:
        raise ValueError("Invalid symbolic link in scoring cache") from error
    if not contained:
        raise ValueError("Scoring cache path is outside the configured cache")
    return path


def _model_cache_paths(pgs_id: str, build: str) -> tuple[Path, Path]:
    """Construct names from a checked numeric ID and a supported assembly."""
    if not isinstance(pgs_id, str) or not re.fullmatch(r"PGS[0-9]+", pgs_id):
        raise ValueError("Invalid score ID")
    if build not in ("GRCh37", "GRCh38"):
        raise ValueError("Invalid genome assembly")
    suffix = pgs_id[3:]
    model_number = int(suffix)
    assembly = "GRCh37" if build == "GRCh37" else "GRCh38"
    name = f"PGS{model_number:0{len(suffix)}d}_hmPOS_{assembly}.txt.gz"
    cache = _cache_root()
    return (_cache_child(cache, "scholion-models", name),
            _cache_child(cache, "scores", name))


def _model_path(pgs_id: str, build: str) -> Path:
    """The exact source gzip survives the sidecar's parquet-only cache policy."""
    path, legacy = _model_cache_paths(pgs_id, build)
    return legacy if not path.is_file() and legacy.is_file() else path


def _model_build(pgs_id: str, build: str, *, require_identity: bool = False) -> dict:
    """Read public header metadata only; model weights never enter the profile."""
    import gzip
    if not re.fullmatch(r"PGS\d+", str(pgs_id)) or build not in ("GRCh37", "GRCh38"):
        return {}
    header = {}
    try:
        path = _model_path(pgs_id, build)
        with gzip.open(path, "rt", encoding="utf-8") as handle:
            for line in handle:
                if not line.startswith("#"):
                    break
                if "=" in line:
                    key, value = line.lstrip("#").strip().split("=", 1)
                    header[key] = value
    except (OSError, EOFError, UnicodeError, ValueError, RuntimeError):
        return {}
    if require_identity and (header.get("pgs_id") != pgs_id or header.get("HmPOS_build") != build):
        raise ValueError("Unverified scoring file identity or assembly")
    return {"model_original_build": header.get("genome_build"),
            "model_weight_type": header.get("weight_type"),
            "model_harmonized_build": header.get("HmPOS_build"),
            "model_format_version": header.get("format_version"),
            "model_trait_id": header.get("trait_efo")}


def _score_row(m, row: dict, source: ScoringVCF, build: str, population: str, *, model_file=None) -> dict:
    """Replace the sidecar's sum with called-allele scoring before calibration."""
    got = dict(row)
    pid = str(got.get("pgs_id") or "")
    if not re.fullmatch(r"PGS\d+", pid):
        raise ValueError("Invalid PGS identifier")
    from .prs_recompute import _model_file
    model = model_file if model_file is not None else _model_file(pid, build, None)
    got["sidecar_diagnostic_score"] = got.get("score")
    from . import pgs_manifest
    from .pgs_scoring import _sha
    exact = None
    formula_mismatch = False
    manifest = pgs_manifest.descriptor(pid, build)
    if not has_independent_reference(pid, build, population, _sha(model)) and not product_model(pid, _model_build(pid, build).get("model_weight_type")):
        try:
            def check():
                cancelled = getattr(m, "cancelled", None)
                if callable(cancelled) and cancelled() is True:
                    raise PrsCancelled("PGS calculation stopped")
            exact = pgs_manifest.score_model(source, model, build, pid, _cache_root(), check)
        except PrsCancelled:
            raise
        except pgs_manifest.UnsupportedReferenceFormula as error:
            formula_mismatch = True
            got["manifest_error"] = str(error)
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
            got["manifest_error"] = str(error)
    got.update(exact if exact is not None else source.score(model, build, expected_id=pid))
    if reference_model(pid).get("manifest") and not has_independent_reference(pid, build, population, got["scoring_validation"]["model_sha256"]):
        from .pgs_reference_revision import release
        state = "verified" if exact is not None else "formula_mismatch" if formula_mismatch else "unavailable"
        if build == "GRCh38" and manifest and manifest.get("scoring_source_sha256") != got["scoring_validation"]["model_sha256"]:
            state = "source_mismatch"
        elif build == "GRCh37" and exact is None:
            state = "build_mismatch"
        got["reference_manifest_attempt"] = {"revision": release().get("_meta", {}).get("reference_revision"), "status": state}
    for key in ("percentile", "diagnostic_percentile", "reliable", "calibration_error",
                "quality_summary", "error", "integrity_note", "validity_note"):
        got.pop(key, None)
    got.update(_model_build(pid, build))
    got.setdefault("genome_build", build)
    got.setdefault("detected_genome_build", build)
    got.pop("matched_research", None)
    if pid == "PGS000319":
        from .pgs_matched_rank import compute
        receipt = compute(got, population, model, _cache_root())
        if receipt:
            got["matched_research"] = receipt
    calibration = calibration_for(got, population) or corrected_calibration(got, population)
    from . import net
    if calibration is None and (product_model(pid, got.get("model_weight_type")) or reference_model(pid).get("manifest")):
        return validate(got, expected_build=build, expected_ancestry=population)
    if calibration is None:
        try:
            calibration = m.call("percentile", {"pgs_id": pid, "prs_score": got["score"],
                "superpopulation": population, "weight_mass_coverage": got["weight_mass_coverage"]})
        except PrsUnavailable as error:
            if not net.offline():
                raise
            got["calibration_error"] = str(error)
            return validate(got, expected_build=build, expected_ancestry=population)
        except PrsToolError as error:
            # An explicit refusal for this model is distinct from a lost scorer.
            # Keep the validated allele evidence so other models can still finish.
            got["calibration_error"] = str(error)
            return validate(got, expected_build=build, expected_ancestry=population)
    # A percentile of the partial sum is not an earlier personal result.
    got["percentile"] = None if orientation_unresolved(got) else calibration.get("percentile")
    return _verify_row(m, got, got, build, population, calibration=calibration)


def _pinned_models() -> dict:
    from .core import _read_knowledge
    return _read_knowledge("prs_models.json").get("models") or {}


def alternative_models(pin: dict, population: str, *, replacements_only: bool = False) -> dict[str, str]:
    """Reviewed model IDs and exact catalogue trait IDs for this population."""
    from .pgs_validation import scientific_selection
    main = scientific_selection(pin, population)[0] if pin.get("scientific_review") else None
    return {entry["pgs_id"]: entry["trait_id"] for entry in pin.get("alternatives", [])
            if population in entry["populations"] and not (replacements_only and
                (entry.get("comparison_only") or (main is not None and entry["pgs_id"] not in main)))}


def _score_alternatives(m, row, source, build, population, pin, available, previous, saved_scores=None,
                        prepared_models=None, reused_models=None, record_score=None):
    """Retain the pin when its percentile is usable, otherwise try reviewed models."""
    primary = row["chosen"]
    results = [primary]
    attempted = {}
    for pid, trait_id in alternative_models(pin, population).items():
        if pid not in available:
            attempted[pid] = ["model_unavailable"]
            continue
        if not model_matches_outcome(_model_build(pid, build), trait_id):
            attempted[pid] = ["trait_mismatch"]
            continue
        try:
            from .prs_recompute import _model_file
            model = (prepared_models or {}).get(pid) or _model_file(pid, build, None)
            saved = (saved_scores or {}).get(pid)
            result = (reused_models or {}).get(pid)
            if result is None and saved:
                result = reuse_complete_score(saved, source, model, build, population)
            if result is None:
                result = _score_row(m, {"pgs_id": pid}, source, build, population, model_file=model)
                if record_score is not None:
                    record_score(result)
        except PrsCancelled:
            raise
        except (RuntimeError, OSError, ValueError, EOFError):
            attempted[pid] = ["calculation_unavailable"]
            continue
        results.append(result)
        reasons = list(result["calibration"]["reasons"])
        if not reasons and not result["reliable"] and not result["reading"]["sufficient"]:
            reasons.append("insufficient_reading")
        attempted[pid] = reasons
    row["models"] = _models_summary({"rows": results, "n_failed": len(attempted) + 1 - len(results)},
                                    len(attempted) + 1, keep_single=bool(pin.get("scientific_review")))
    row["result"] = {"rows": results}
    row["alternative_attempts"] = attempted
    if not primary["reliable"]:
        replacements = alternative_models(pin, population, replacements_only=True)
        verified = {r["pgs_id"]: r for r in results[1:] if r["reliable"] and r["pgs_id"] in replacements}
        alternative = verified.get(previous) or next(iter(verified.values()), None)
        if alternative is not None:
            row.update(chosen=alternative, selection="reviewed_alternative", primary_model=primary)


def _verify_row(m, row: dict, context: dict, build: str, population: str, *, calibration=None) -> dict:
    """Ask for the actual calibration, then apply Scholion's independent gate."""
    got = dict(row)
    got.update(_model_build(str(got.get("pgs_id") or ""), build))
    got["genome_build"] = context.get("genome_build") or build
    got["detected_genome_build"] = context.get("detected_genome_build") or build
    got["build_mismatch"] = bool(context.get("build_mismatch") or row.get("build_mismatch"))
    if number(got.get("score")) is not None and got.get("pgs_id"):
        try:
            independent = calibration_for(got, population) or corrected_calibration(got, population)
            if independent is not None:
                calibration = independent
                # This is an explicit replacement calibration, not a repair of
                # missing provenance in an old percentile or a changed model.
                got["percentile"] = independent["percentile"]
            if calibration is None:
                if product_model(got.get("pgs_id"), got.get("model_weight_type")):
                    return validate(got, expected_build=build, expected_ancestry=population)
                calibration = m.call("percentile", {
                    "pgs_id": got["pgs_id"], "prs_score": got["score"],
                    "superpopulation": population, "weight_mass_coverage": got.get("weight_mass_coverage")})
            # Do not silently replace a number obtained with a different cache.
            # The consistency gate below compares the original percentile with
            # the current reference parameters and withdraws stale results.
            for key in ("z_score", "reference_mean", "reference_std",
                        "reference_panel", "reference_panel_ancestry"):
                got[key] = calibration.get(key)
            got["percentile_method"] = calibration.get("method")
            got["percentile_caveat"] = calibration.get("caveat")
            got["percentile_reliable"] = calibration.get("reliable") is True
            got["reference_validation"] = {
                "checked": PKG == _DEFAULT_PKG and getattr(m, "reference_contract_verified", True)
                and calibration.get("method") == "reference_panel",
                "quality": "passed" if calibration.get("method") == "reference_panel" else "unavailable",
                "source": "just-prs.percentile (quality-filtered reference)",
                "sidecar": PKG, "library": PRS_LIBRARY_PIN,
                "snapshot_sha256": reference_snapshot(got)}
            got["reference_validation"]["scale_accepted"] = calibration.get("reliable") is True
            if independent is not None:
                got["reference_validation"] = dict(independent["validation"],
                                                   snapshot_sha256=reference_snapshot(got))
        except (RuntimeError, TypeError, ValueError, AttributeError) as error:
            got["calibration_error"] = str(error)
    return validate(got, expected_build=build, expected_ancestry=population)


def _pick_covered(rows):
    """Choose from the computed models the best COVERED and HIGH-QUALITY one (rather than
    the server's top, which ranks a «reliable percentile» above coverage and sometimes
    returns a genome-wide model with ~20% coverage; and not the «most covered» one
    blindly — among equally covered ones there can be an outlier model with percentile
    0/100). Priority: match_rate≥0.9 → reliable percentile → quality (High>…>Very Low) →
    higher weight_mass_coverage → higher match_rate."""
    if not rows:
        return None
    good = [r for r in rows if _num(r.get("match_rate")) >= 0.9]
    pool = good or rows
    return max(pool, key=lambda r: (
        validate(r).get("reliable") is True,
        _QRANK.get(r.get("quality_label"), -1),
        _num(r.get("weight_mass_coverage")),
        _num(r.get("match_rate")),
    ))


def _search_scores_fallback(m, term, geno, vcf_path, max_variants=50000, log=lambda s: None,
                            genome_build=None, population="EUR", source=None):
    """A fallback path for traits where the trait did not resolve or all models are
    genome-wide: we search for models by text, take the best COVERABLE one (≤max_variants)
    and compute it directly via compute_prs."""
    try:
        sc = m.call("search_scores", {"query": term, "limit": 25})
    except Exception as e:  # noqa
        return None, f"search_scores: {e}"
    items = sc.get("scores") if isinstance(sc, dict) else sc
    if not isinstance(items, list):
        return None, _t("prs.search_empty")
    cand = []
    for s in items:
        if not isinstance(s, dict):
            continue
        vn = s.get("variants_number")
        pid = s.get("pgs_id") or s.get("id")
        # A null count in the sidecar summary is not proof that no model exists.
        if pid and number(vn) is None:
            from . import net
            meta = net.get_json(f"https://www.pgscatalog.org/rest/score/{pid}") or {}
            vn = meta.get("variants_number")
            if not s.get("trait_reported"):
                s = dict(s, trait_reported=meta.get("trait_reported"))
        endpoint = str(s.get("trait_reported") or "").strip().casefold()
        if pid and number(vn) is not None and 1 <= vn <= max_variants and endpoint == term.strip().casefold():
            cand.append((vn, pid, s))
    if not cand:
        return None, _t("prs.no_coverable_models")
    # Calibration and measured coverage decide; size only caps preparation cost.
    cand.sort(reverse=True)
    own_source = source is None
    computed, failures = [], []
    try:
        if own_source:
            source = ScoringVCF(vcf_path)
        for vn, pid, meta in cand[:3]:
            args = {"pgs_id": pid, "vcf_path": vcf_path, "attach_performance": True,
                    "genome_build": genome_build}
            if geno:
                args["genotypes_path"] = geno
            try:
                raw = m.call("compute_prs", args)
                pr = _score_row(m, raw, source, genome_build, population)
                computed.append({"via": "search_scores", "pgs_id": pid,
                                 "variants_number": vn, "score_meta": meta, "result": pr})
            except (RuntimeError, TypeError, ValueError, OSError) as error:
                failures.append(f"compute_prs({pid}): {error}")
        best = _pick_covered([c["result"] for c in computed])
        if best is None:
            return None, "; ".join(failures) or _t("prs.no_coverable_models")
        chosen = next(c for c in computed if c["result"] is best)
        log(_t("prs.fallback_chosen", pgs_id=chosen["pgs_id"], variants=int(chosen["variants_number"]),
               rate=f"{_num(best.get('match_rate')):.2f}"))
        chosen["candidates_checked"] = [c["pgs_id"] for c in computed]
        return chosen, None
    finally:
        if own_source and source is not None:
            source.close()


def _sex_filtered(traits):
    """Traits for organs the person does not have are not scored at all.

    This module did not contain the word `sex` anywhere, so a woman with a VCF
    was handed a prostate-cancer percentile as an ordinary line of the report —
    a number about an organ she does not have, printed with the same confidence
    as the rest. The guard is symmetric, and it also withholds on an UNRECORDED
    sex: guessing which way to resolve it is the same failure in a different
    direction, and this is the third place in the project where the answer to
    «we do not know» has had to be «then we do not say» rather than a default.

    Returns (kept, withheld) — withheld is carried into the result, because a
    trait that silently vanishes from a panel is indistinguishable from a trait
    that was never in it.
    """
    from . import core
    sex = core.profile_sex()
    kept, withheld = [], []
    for t in traits:
        need = t.get("applies_to_sex")
        if need and need != sex:
            withheld.append({"label": t.get("label"), "term": t.get("term"),
                             "applies_to_sex": need,
                             "reason": "sex_not_recorded" if not sex else "other_sex"})
            continue
        kept.append(t)
    return kept, withheld


def resolve_superpopulation(asked=None):
    """Which reference panel this run scores against, and where that came from.

    `EUR` used to be a default in a signature, which is the quietest way a
    parameter of a medical answer can be chosen: a percentile is a position
    within a population, and the population was picked by whoever wrote the
    default. Now the order is what the person overrode, else what their genome
    determined, else an unresolved sentinel. report() prepares the population before scoring
    and refuses the run if that sentinel remains.

    Returned with its source because the number is the same either way and what
    may be claimed about it is not.
    """
    if asked:
        return {"value": asked, "source": "asked"}
    try:
        from . import core
        got = core.ancestry()
    except Exception:                                            # noqa: BLE001
        got = {"value": None, "source": None}
    if got.get("value"):
        return {"value": got["value"], "source": got["source"]}
    return {"value": "EUR", "source": "default"}


def _models_summary(rep: dict, requested: int, *, same_trait: bool = True, keep_single=False) -> dict:
    """What the server did with the trait's candidate models, in numbers the
    report can carry — and the rule behind the largest of them, named.

    Task 131c. A run printed `n_skipped: 85` for coronary artery disease — 88
    candidates, 85 not scored — and nothing said by what rule. The rule is not
    the server's: it is this client's `limit` (`--models`), and the server's own
    summary line says so («skipped by limit»). So the number travels with its
    reason, as a field a report can print, rather than as a count somebody has
    to go and explain.

    The percentile spread is over the rows whose percentile the server itself
    calls reliable; a model whose reference distribution is missing has no
    percentile to spread.
    """
    rows = _rows_of(rep)
    checked = [r for r in rows if validate(r).get("reliable") is True]
    pct = [float(r["percentile"]) for r in checked]
    n = {k: rep.get(k) for k in ("n_scored", "n_returned", "n_skipped", "n_failed")} \
        if isinstance(rep, dict) else {}
    scored = n.get("n_scored") if isinstance(n.get("n_scored"), int) else len(rows)
    not_scored = n.get("n_skipped") if isinstance(n.get("n_skipped"), int) else 0
    failed = n.get("n_failed") if isinstance(n.get("n_failed"), int) else 0
    summary = {"validated": True, "requested": requested, "scored": scored,
            "returned": n.get("n_returned") if isinstance(n.get("n_returned"), int) else len(rows),
            "failed": failed, "not_scored": not_scored,
            # The one rule: candidates beyond `--models` are not scored. Stored as
            # a token, phrased by the renderer in the reader's language.
            "not_scored_rule": "limit",
            "candidates": scored + not_scored + failed,
            "pgs_ids": [r.get("pgs_id") for r in rows if r.get("pgs_id")],
            "percentiles": [round(p, 1) for p in pct],
            "spread_pp": round(max(pct) - min(pct), 1) if len(pct) >= 2 else None}
    if same_trait:
        from .pgs_results import KEEP
        refused = [r for r in rows if r.get("pgs_id") and r not in checked]
        if refused:
            summary["refused_rows"] = [{k: r[k] for k in ("pgs_id", *KEEP) if k in r}
                                       for r in refused]
    if same_trait and (len(checked) >= 2 or (keep_single and checked)):
        # The legacy parallel arrays have different lengths for rejected models.
        # Keep each percentile attached to its own ID and validation evidence.
        summary["comparison_rows"] = [{k: r[k] for k in ("pgs_id", *KEEP) if k in r}
                                      for r in checked if r.get("pgs_id")]
    return summary


def _rejected_keys(error_text: str, extra: dict) -> set:
    """Which of `extra` the server refused, read from its own message.

    0.1.3 answers `unexpected_keyword_argument 'profile'` — one name per
    refusal. When the message names none of the keys that were sent, every
    optional one is treated as refused: the alternative is to keep sending them
    and keep being refused, which is the double call this exists to end.
    """
    named = {k for k in extra if f"'{k}'" in error_text or f'"{k}"' in error_text}
    return named or set(extra)


def report(vcf_path: str, traits=None, superpopulation=None,
           only=None, normalize: bool = True, models_per_trait: int = 3,
           profile: str = "curated", include_children: bool = False,
           pick: str = "server", min_match_rate=None, fallback: bool = False,
           progress=None, stop=None, available_alternatives=None, previous_models=None, saved_scores=None,
           prepared_models=None, run_index=None, reused_traits=None, record_score=None) -> dict:
    """Normalise the VCF once → compute_prs_by_trait(interpret) for each trait.

    only — a list of substrings to filter traits (a quick test on a single one).
    models_per_trait — how many PGS models to compute per trait (limit).
    profile — 'curated' (default) or 'all' (more candidate models). NOT accepted
        by the pinned just-prs-mcp 0.1.3: it is offered once, refused, and not
        offered again in the run — the setting is honoured only by a newer server.
    include_children — include models of child traits (a wider pool). Same
        standing as `profile`: not accepted by 0.1.3.
    pick — 'server' (top by the server's ranking) or 'covered' (the best covered here).
    min_match_rate — filter models by coverage on the server side.
    fallback — when a model is missing or poorly covered, look for one via search_scores.
    """
    panel = resolve_superpopulation(superpopulation)
    superpopulation = panel["value"]
    traits = traits or _load_traits()
    traits, withheld = _sex_filtered(traits)
    if only:
        only = [o.lower() for o in only]
        traits = [t for t in traits
                  if any(o in (str(t.get("label", "")) + str(t.get("term", ""))).lower() for o in only)]
    if not traits:
        return {"ok": False, "error": _t("prs.no_traits")}
    if not Path(vcf_path).exists():
        return {"ok": False, "error": _t("prs.vcf_not_found", path=vcf_path)}
    from . import genome
    assembly = genome.assembly_evidence(vcf_path)
    build = assembly.get("assembly")
    if build not in ("GRCh37", "GRCh38"):
        return {"ok": False, "status": "build_unknown", "assembly": assembly,
                "error": _t("prs.validation.build_unknown")}
    if panel["source"] == "default":
        from . import population_preparation
        assignment = population_preparation.prepare(genome.vcf_path() or Path(vcf_path))
        panel = resolve_superpopulation()
        if panel["source"] == "default":
            return {"ok": False, "status": "population_unresolved",
                    "population_assignment": assignment,
                    "error": _t("prs.population.unresolved", reason=_t("prs.population.reason." + assignment["status"]))}
        superpopulation = panel["value"]
    if panel["source"] == "genome":
        from . import core, population
        check = core.ancestry_check()
        if check.get("samples") and population.samples(Path(vcf_path)) != check["samples"]:
            return {"ok": False, "status": "population_unresolved",
                    "population_assignment": {"status": "sample_mismatch", "verdict_superpop": None},
                    "error": _t("prs.population.unresolved", reason=_t("prs.population.reason.sample_mismatch"))}
    def _log(msg):
        import sys as _s
        print(msg, file=_s.stderr, flush=True)

    m = _DeferredMCP(cancelled=stop)
    out = []
    geno = None
    source = None
    pins = _pinned_models()
    # Parameters the server has refused ONCE are not offered again in this run.
    # Before this, `profile` and `include_children` — which the pinned 0.1.3 does
    # not accept — were sent with every trait, refused with every trait, and
    # every call went twice: a whole panel cost double for a setting that was
    # never in force (task 131a). The retry itself stays, for a newer server
    # that does accept them; what changes is that the lesson is kept.
    unsupported: set = set()
    try:
        # normalise the VCF ONCE and reuse it for all traits
        if normalize:
            _log(_t("prs.normalising"))
            try:
                nz = m.call("normalize_vcf", {"vcf_path": vcf_path, "genome_build": build})
                geno = _extract_path(nz)
                _log(_t("prs.normalised", path=geno))
            except Exception as e:  # noqa
                geno = None
                _log(_t("prs.normalise_failed", error=e))
        if run_index is not None:
            source = run_index.lazy(vcf_path)
        for i, t in enumerate(traits, 1):
            pin = pins.get(t.get("term")) or {}
            label = pin.get("label") or t.get("label")
            if progress is not None:
                progress(i - 1, len(traits), label or t.get("term"))
            _log(_t("prs.scoring_progress"))
            row = {"label": label, "category": t.get("category"), "term": t.get("term")}
            try:
                if pin.get("pgs_id"):
                    args = {"pgs_id": pin["pgs_id"], "vcf_path": vcf_path,
                            "genome_build": build, "attach_performance": True}
                    if geno:
                        args["genotypes_path"] = geno
                    if source is None:
                        source = ScoringVCF(vcf_path)
                    pid = pin["pgs_id"]
                    from .prs_recompute import _model_file
                    model = (prepared_models or {}).get(pid) or _model_file(pid, build, stop)
                    saved = (saved_scores or {}).get(pid)
                    reused_models = (reused_traits or {}).get(t["term"])
                    pinned_chosen = (reused_models or {}).get(pid)
                    if pinned_chosen is None and saved:
                        pinned_chosen = reuse_complete_score(saved, source, model, build, superpopulation)
                    if pinned_chosen is None:
                        from . import net
                        if (has_independent_reference(pid, build, superpopulation)
                                or product_model(pid, _model_build(pid, build).get("model_weight_type"))
                                or reference_model(pid).get("manifest")):
                            raw = {"pgs_id": pid}
                        else:
                            try:
                                raw = m.call("compute_prs", args)
                            except PrsUnavailable:
                                if not net.offline() or not reference_model(pid):
                                    raise
                                raw = {"pgs_id": pid}
                        pinned_chosen = _score_row(m, raw, source, build, superpopulation, model_file=model)
                        if record_score is not None:
                            record_score(pinned_chosen)
                    if pin.get("trait_id") and not model_matches_outcome(pinned_chosen, pin["trait_id"]):
                        raise ValueError(_t("prs.validation.model_outcome_mismatch", model=pin["pgs_id"]))
                    row.update(status="ok", chosen=pinned_chosen, selection="pinned",
                               result={"rows": [pinned_chosen]},
                               models=_models_summary({"rows": [pinned_chosen]}, 1))
                    if available_alternatives is not None:
                        alternatives = alternative_models(pin, superpopulation)
                        if alternatives:
                            _score_alternatives(m, row, source, build, superpopulation,
                                                pin, available_alternatives,
                                                (previous_models or {}).get(t["term"]), saved_scores, prepared_models,
                                                reused_models, record_score)
                    out.append(row)
                    continue
                efo = t.get("efo_id")
                if not efo:
                    found = m.call("search_traits", {"term": t["term"], "limit": 1, "include_pgs_ids": False})
                    hits = found.get("traits") if isinstance(found, dict) else found
                    if hits:
                        efo = (hits[0].get("trait_id") or hits[0].get("efo_id")
                               or hits[0].get("id"))
                if efo:
                    # base parameters — guaranteed to be supported by 0.1.3
                    base = {"trait_id": efo, "vcf_path": vcf_path, "interpret": True,
                            "genome_build": build,
                            "superpopulation": superpopulation,
                            "limit": models_per_trait,
                            # Every model the server SCORES comes back. `top_n=1`
                            # used to trim the answer to the server's favourite —
                            # three models computed, one seen, and the spread
                            # between them, which for a trait whose score
                            # explains five per cent of the variance is half the
                            # answer, never reached the page (task 131b).
                            "top_n": models_per_trait}
                    if geno:
                        base["genotypes_path"] = geno
                    # optional ones — only if set (present in newer server versions)
                    extra = {}
                    if profile and profile != "curated":
                        extra["profile"] = profile
                    if include_children:
                        extra["include_children"] = True
                    if min_match_rate is not None:
                        extra["min_match_rate"] = min_match_rate
                    extra = {k: v for k, v in extra.items() if k not in unsupported}
                    try:
                        rep = m.call("compute_prs_by_trait", {**base, **extra})
                    except RuntimeError as e:
                        if extra and "keyword" in str(e).lower():
                            gone = _rejected_keys(str(e), extra)
                            unsupported.update(gone)
                            _log(_t("prs.args_rejected", args=sorted(gone)))
                            rep = m.call("compute_prs_by_trait",
                                         {**base, **{k: v for k, v in extra.items()
                                                     if k not in gone}})
                        else:
                            raise
                    rows = []
                    for candidate in _rows_of(rep):
                        if source is None:
                            source = ScoringVCF(vcf_path)
                        rows.append(_score_row(m, candidate, source, build, superpopulation))
                    rep["rows"] = rows
                    # An uncalibrated model must not win by its spurious P100.
                    usable = [r for r in rows if r.get("reliable")]
                    pool = usable or rows
                    chosen = _pick_covered(pool) if pick == "covered" else (pool[0] if pool else None)
                    row["efo_id"] = efo
                    row["result"] = rep
                    row["chosen"] = chosen
                    row["models"] = _models_summary(rep, models_per_trait, same_trait=not include_children)
                    _log(_t("prs.models_line",
                            scored=_plural(row["models"]["scored"], "count.models"),
                            candidates=_plural(row["models"]["candidates"], "count.candidates"),
                            not_scored=row["models"]["not_scored"], limit=models_per_trait))
                    row["status"] = "ok"
                else:
                    row["status"] = "trait_not_found"
                # the fallback path: no trait, or the chosen model is poorly covered
                need_fb = not efo or (fallback and _num((row.get("chosen") or {}).get("match_rate")) < 0.9)
                if need_fb:
                    fb, err = _search_scores_fallback(m, t["term"], geno, vcf_path, log=_log,
                                                    genome_build=build, population=superpopulation, source=source)
                    if fb:
                        prev = _num((row.get("chosen") or {}).get("match_rate"))
                        new = _num((fb.get("result") or {}).get("match_rate"))
                        # take the fallback only if it is better covered
                        if new > prev and (fb.get("result") or {}).get("reliable"):
                            row["fallback"] = fb
                            row["chosen"] = fb["result"]
                            row["status"] = "ok_fallback"
                    else:
                        row.setdefault("fallback_error", err)
            except PrsCancelled:
                raise
            except Exception as e:  # noqa
                row["status"] = "error"; row["error"] = str(e)
            out.append(row)
        if progress is not None:
            progress(len(traits), len(traits), None)
        return {"ok": True, "vcf": vcf_path, "genotypes_path": geno,
                "genome_build": build, "assembly_evidence": assembly,
                "superpopulation": superpopulation,
                # Travels with the number for the rest of its life: everything
                # downstream prints the panel, and «EUR» chosen by a default and
                # «EUR» measured from this person's own DNA are not the same
                # claim about the percentile beside it.
                "superpopulation_source": panel["source"], "pick": pick,
                "profile": profile, "traits": out,
                # Named, not dropped: a trait that vanishes from the panel in
                # silence looks exactly like a trait that was never in it.
                "withheld_by_sex": withheld}
    finally:
        if source is not None and run_index is None:
            source.close()
        m.close()


def _main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(prog="scholion.prs")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("selftest")
    r = sub.add_parser("report")
    r.add_argument("--vcf", required=True)
    r.add_argument("--pop", default=None, choices=("AFR", "AMR", "EAS", "EUR", "SAS"),
                   help="override the reference panel. Left alone, the panel determined "
                        "from the genome is used; unresolved assignments stop scoring")
    r.add_argument("--only", nargs="*", default=None,
                   help="substrings to filter the traits by (a quick test, e.g. --only diabetes)")
    r.add_argument("--models", type=int, default=3,
                   help="how many PGS models per trait (3 by default; more = slower)")
    r.add_argument("--profile", default="curated", choices=["curated", "all"],
                   help="'all' — a wider pool of candidate models (for fixing disputed traits)")
    r.add_argument("--children", action="store_true",
                   help="include the models of child traits (a wider candidate pool)")
    r.add_argument("--pick", default="server", choices=["server", "covered"],
                   help="'covered' — pick the best-covered model instead of the server's top one")
    r.add_argument("--min-match-rate", type=float, default=None, dest="min_match_rate",
                   help="filter models by coverage on the server side (e.g. 0.9)")
    r.add_argument("--fallback", action="store_true",
                   help="on poor coverage or a missing model, search through search_scores")
    a = ap.parse_args(argv)
    try:
        res = (selftest() if a.cmd == "selftest"
               else report(a.vcf, superpopulation=a.pop, only=a.only, models_per_trait=a.models,
                           profile=a.profile, include_children=a.children, pick=a.pick,
                           min_match_rate=a.min_match_rate, fallback=a.fallback))
    except PrsUnavailable as e:
        res = {"ok": False, "unavailable": True, "error": str(e)}
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(_main())
