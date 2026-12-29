"""reconcile.py — an audit of the completeness of labs.json against the source PDFs (READ ONLY).

Why: the main lesson is that a form can lie in the folder while its data never reaches the
structured profile (labs.json), and nobody finds out. Especially when the PDF is a scan
without a text layer or an iCloud «placeholder» that cannot be read. `ingest-labs` skips
such files silently and marks them processed. reconcile closes that hole.

What it does:
  - walks ALL PDFs in the folder (no skip manifest — it always re-reads everything);
  - extracts markers with the same dictionary knowledge/lab_markers.json;
  - checks them against labs.json and sorts them into:
      missing    — the value is in the PDF but not in the profile (a candidate for entry);
      mismatch   — the date matches but the value diverges (an error / a unit conflict → manual check);
      unreadable — the PDF gave up no text (a scan / a placeholder) — EXPLICITLY, not silently;
      covered    — matched the profile (a self-check: trust in the extraction of that marker);
  - writes the provenance profile/labs_coverage.json (marker → date → source file).

Writes NOTHING into labs.json. Run: python -m scholion reconcile [--lab-dir PATH] [--json]
"""
from __future__ import annotations
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import core, ingest_labs
from .lab_observations import parse_observations, equivalent
from .i18n import t as _t

_MIN_TEXT = 200  # less than this counts as «no text layer» (a scan / a placeholder)


_LAB_FOLDER_NAMES = ("Лабораторные исследования", "Лабораторные_исследования")
# The candidate names are PATHS on somebody's disk, not text: they are what the
# folder is actually called, and renaming them in a translation would stop it
# being found.


def _default_lab_dir() -> Optional[Path]:
    """Where the PDF forms are, when nobody said. Never outside the data directory.

    This function used to look at `repo_dir().parent` — one directory ABOVE the
    project. It was harmless while the delivery had a container level, whose
    parent held nothing but the delivery. When v2.6.0 removed that level "so that
    the build root is the project", the package moved one directory up and its
    parent became the folder where the owner keeps everything, the real forms
    included. An unpacked package, exercised in place, read 570 KB of one
    person's lab history and wrote the provenance back inside itself.

    The first repair gated the outside search on "does this profile hold real
    data", and the next run leaked again — into `demo/profile/`, because the demo
    profile is synthetic AND filled, so the heuristic said yes. That second
    failure is the useful one: the fault was never the condition, it was having a
    condition at all. A guess about somebody's disk that ends in reading medical
    documents cannot be made safe by making it cleverer.

    So there is no guess. Outside the data directory requires an answer:
    `--lab-dir`, `SCHOLION_LABS_DIR`, or putting the forms in `raw/lab/`, which
    is the slot the data layout declares for exactly this. What is lost is one
    convenience for one existing setup; `selfcheck` names the candidate it can
    see and asks, instead of reading it.

      1. `SCHOLION_LABS_DIR` — always honoured, it is a decision;
      2. `profile/sources.json` — the person's own permanent setting;
      3. `raw/lab/` — the declared slot, wherever that slot points;
      4. a folder by name INSIDE the data directory.

    Step 2 is what makes the refusal usable rather than merely safe. `set-folder
    labs_docs` already existed and was already honoured by `ingest-labs` — but
    not here, so the first version of this repair left `reconcile` and
    `selfcheck` with no way at all to be told where the forms are. Removing a
    guess without leaving an answer in its place is not a fix, it is a smaller
    product.
    """
    env = core.patient_source_env("SCHOLION_LABS_DIR")
    if env and Path(env).expanduser().is_dir():
        return Path(env).expanduser()

    chosen = core.source_config().get("labs_docs")
    if chosen and Path(chosen).expanduser().is_dir():
        return Path(chosen).expanduser()

    lab_slot = core.raw_dir("lab")
    if lab_slot.is_dir() and any(lab_slot.iterdir()):
        return lab_slot

    data = core.repo_dir()
    for name in _LAB_FOLDER_NAMES:
        cand = data / name
        if cand.is_dir():
            return cand
    return None


def nearby_candidate() -> Optional[Path]:
    """A folder of forms that is visible but will NOT be read without being named.

    Kept apart from `_default_lab_dir` on purpose: this one only ever produces a
    sentence for a person to read, never a path the code opens. That separation
    is the whole point — the discoverability survives, the automatic reading does
    not.
    """
    parent = core.repo_dir().parent
    for name in _LAB_FOLDER_NAMES:
        cand = parent / name
        if cand.is_dir():
            return cand
    return None


def _ym(date: Optional[str]) -> Optional[str]:
    """YYYY-MM-DD | YYYY-MM -> YYYY-MM (the granularity of the profile)."""
    if not date:
        return None
    m = re.match(r"(\d{4})-(\d{2})", date)
    return f"{m.group(1)}-{m.group(2)}" if m else None


def same_draw(a: Optional[str], b: Optional[str]) -> bool:
    """Whether two dates can name one draw: equal, or one a coarser form of the other.

    `2024-03` covers `2024-03-14`, which covers `2024-03-14T08:20`. Two different
    days, or two different clock times on one day, are two draws.
    """
    if not a or not b:
        return False
    return a.startswith(b) or b.startswith(a)


def _close(a: float, b: float) -> bool:
    return abs(a - b) <= max(0.05, abs(b) * 0.02)


def _audit_text(text):
    """Normalise explicit spellings only for replay of an existing citation."""
    text = text.replace("10⁹/л", "10^9/л")
    from .lab_cells import join_vitamin_d
    text = join_vitamin_d(text)
    # Micro-IU per millilitre and milli-IU per litre have the same scale.
    text = re.sub(r"(?im)^(пролактин\b[^\n]*?\s)мкме/мл(?!\w)", r"\1мМЕ/л", text)
    # Rejoin a complete name, never a free-standing number.
    return re.sub(r"(?i)([aаα]-аминомасляная)[ \t]*\r?\n[ \t]*(кислота\s*\(aaba)", r"\1 \2", text)


def _stool_continuation(pages, page):
    """Carry a section heading, never another page's measurements."""
    first = pages[0]
    form = ingest_labs._STOOL_FORM.search(first)
    if not form or page == 1:
        return ""
    tables = ingest_labs.lab_pdf_tables
    orders = set(tables._ORDER.findall(first))
    names = tables._PATIENT.findall(first.lower())
    if (len(orders) != 1 or len(names) != 1 or len(ingest_labs._form_stamps("\n".join(pages))) != 1
            or not ingest_labs._form_stamps(first)):
        return ""
    surname, given, family = names[0]
    for part in pages[1:page]:
        identities = tables._PATIENT.findall(part.lower())
        if len(identities) != 1 or set(tables._ORDER.findall(part)) != orders:
            return ""
        last, g, f = identities[0]
        if (surname != last or not given.startswith(g) or not family.startswith(f)
                or re.search(r"Биоматериал:\s*(?!\s|кал\b|фекал)", part, re.I)):
            return ""
    headers = [line for line in first.splitlines() if ingest_labs._DATE.search(line)]
    sections = [pattern.search(line) for part in pages[:page - 1] for line in part.splitlines()
                for pattern in (ingest_labs._SEC_MACRO, ingest_labs._SEC_MICRO)]
    last_section = next((match[0] for match in reversed(sections) if match), "")
    return "\n".join([*headers, form[0], "Биоматериал: кал", last_section, ""])


def _page_readings(text, path, markers, page):
    """One labelled section on the cited page, with no neighbour-row inference."""
    pages = str(text).split("\f")
    page_text = _stool_continuation(pages, page) + pages[page - 1]
    result: dict = {}
    seen = set()
    for part in ingest_labs.lab_documents(_audit_text(page_text)):
        if part.get("problem"):
            continue
        stamp, values = ingest_labs.parse_report(
            part["text"], markers, source=str(path), audit_rows=True,
            date_hint=part.get("date_hint") or getattr(text, "stamp", None))
        for key, reading in values.items():
            ident = (stamp, key)
            if ident in seen:
                result.pop(ident, None)
                continue
            seen.add(ident)
            result[ident] = (reading, part.get("section"))
    return result


def _native_readings(text, path, markers):
    """Replay the full form with its own section, method and collection date."""
    result: dict = {}
    seen = set()
    for part in ingest_labs.lab_documents(text):
        if part.get("problem"):
            continue
        evidence: dict = {}
        stamp, values = ingest_labs.parse_report(
            part["text"], markers, source=str(path), date_hint=part.get("date_hint"), audit_rows=True, evidence=evidence)
        for key, reading in values.items():
            ident = (stamp, key)
            if ident in seen:
                result.pop(ident, None)
                continue
            seen.add(ident)
            if (reading.get("source_record") or {}).get("pages"):
                pages = reading["source_record"]["pages"]
            else:
                line = evidence.get(key)
                if not line:
                    continue
                pages = [n for n, body in enumerate(text.split("\f"), 1)
                         if line.strip() in (row.strip() for row in body.splitlines())]
                if len(pages) != 1:
                    continue
            result[ident] = (reading, part.get("section"), pages)
    return result


def _same_scale(spec, recorded, expected):
    if core.unit_identity(recorded or "") == core.unit_identity(expected or ""):
        return True
    if not recorded or not expected or spec.get("unit") != expected:
        return False
    conversion = core.resolve_unit(spec, recorded)
    return (conversion.get("ok") and conversion.get("factor") == 1
            and conversion.get("offset") == 0 and conversion.get("canonical") == expected)


class CitedForms:
    """Verify existing PDF citations only. No fallback results enter the importer."""

    def __init__(self, lab_dir, markers):
        self.root = Path(lab_dir).expanduser() if lab_dir else _default_lab_dir()
        self.markers = markers
        self.files: dict = {}
        self.pages: dict = {}
        self.archived_locators: dict = {}

    def archived_root(self, raw):
        """Resolve each absolute citation once within this patient's review."""
        if not isinstance(raw, str):
            return None
        if raw not in self.archived_locators:
            source = Path(raw)
            root = None
            if source.is_absolute():
                path = source.resolve()
                archive_root = core.raw_dir("lab").resolve()
                if (path.is_relative_to(archive_root) and core.patient_source_allowed("raw", archive_root)
                        and core.patient_source_allowed("labs_docs", path)):
                    root = archive_root
            self.archived_locators[raw] = root
        return self.archived_locators[raw]

    def _read(self, path, digest):
        if ingest_labs._content_hash(path) != digest:
            return None, {}
        text = ingest_labs._read_pdf(path)
        if not text or ingest_labs._content_hash(path) != digest:
            return None, {}
        return text, _native_readings(text, path, self.markers)

    def _comment_files(self, root, stamp):
        from . import lab_comments
        for raw, digest in lab_comments.sources(stamp):
            try:
                path = (root / raw).resolve()
                if (not path.is_relative_to(root) or path.suffix.casefold() != ".pdf"
                        or not path.is_file() or not core.patient_source_allowed("labs_docs", path)):
                    continue
                identity = (path, digest)
                if identity not in self.files:
                    self.files[identity] = self._read(path, digest)
                text, _ = self.files[identity]
                if text:
                    yield digest, text
            except (OSError, RuntimeError, ValueError):
                continue

    def check(self, key, point, unit):
        record = point.get("source_record")
        if not isinstance(record, dict) or not ("source_sha256" in record or "path" in record):
            return None
        raw, digest, pages = (record.get(k) for k in ("path", "source_sha256", "pages"))
        if not (self.root and isinstance(raw, str) and isinstance(digest, str)
                and re.fullmatch("[a-f0-9]{64}", digest) and isinstance(pages, list) and pages
                and all(type(p) is int and p > 0 for p in pages)):
            return {}
        try:
            root = self.root.resolve()
            path = (root / raw).resolve()
            # Imports retained in the current patient's declared raw/lab slot
            # remain exact citations even when new forms are read elsewhere.
            # Only an absolute recorded locator may select this second root.
            if not path.is_relative_to(root):
                archive_root = self.archived_root(raw)
                if archive_root is not None and core.patient_source_allowed("raw", archive_root):
                    root = archive_root
            if (not path.is_relative_to(root) or path.suffix.casefold() != ".pdf"
                    or not path.is_file() or not core.patient_source_allowed("labs_docs", path)):
                return {}
            identity = (path, digest)
            if identity not in self.files:
                self.files[identity] = self._read(path, digest)
            text, primary = self.files[identity]
        except (OSError, RuntimeError, ValueError):
            return {}
        if not text or max(pages) > text.count("\f") + 1:
            return {}
        from . import lab_cells
        link = {"file": _rel(path, root) if root == self.root.resolve() else str(path), "pages": pages,
                "failure": lab_cells.refusal(text, key, pages[0])}
        if getattr(text, "problem", ""):
            return link
        if key in getattr(text, "conflicting_markers", ()):
            rows = getattr(text, "conflict_rows", {}).get(key, [])
            if (rows and len(pages) == 1 and all(r["draw_date"] == point["date"] and r["pages"] == pages
                                                and r["unit"] and r["unit"] == rows[0]["unit"]
                                                and r["material"] == rows[0]["material"]
                                                and r.get("assay") == rows[0].get("assay") for r in rows)):
                candidates = list(dict.fromkeys(r["result"] + " " + r["unit"] for r in rows))
                if len(candidates) > 1:
                    link["candidates"] = candidates
            return link
        stamp = point["date"]
        if (stamp, key) in primary:
            reading, section, matched = primary[stamp, key]
            if set(matched) != set(pages):
                return {**link, "failure": "pages"}
        else:
            if len(pages) != 1:
                return link
            position = (identity, pages[0])
            if position not in self.pages:
                self.pages[position] = _page_readings(text, path, self.markers, pages[0])
            reading, section = self.pages[position].get((stamp, key), ({}, None))
            if not reading:
                reading = lab_cells.legacy_cell(text, key, pages[0], stamp, record)
            if not reading:
                if link["failure"] in ("missing_unit", "contradictory_unit") and lab_cells.unscaled_witness(
                        text, key, pages[0], point):
                    link["unscaled_match"] = True
                return link
        from .lab_review import scale
        expected = reading.get("unit") or self.markers.get(key, {}).get("unit")
        observed = reading.get("source_record") or {}
        if reading.get("value") != point["value"] or reading.get("censored") != point.get("censored"):
            return {**link, "failure": "result"}
        if not _same_scale(self.markers.get(key, {}), scale(key, unit), scale(key, expected)):
            return {**link, "failure": "unit"}
        if ((record.get("assay") and record["assay"] not in (observed.get("assay"), observed.get("analyte")))
                or (key == "egfr_ckdepi" and point.get("method") and point["method"] != reading.get("method"))
                or (point.get("specimen") and reading.get("specimen")
                    and point["specimen"] != reading["specimen"])):
            return {**link, "failure": "method"}
        if observed.get("ordered_results"):
            # The first number is a transcription choice, not a resolved disagreement.
            choices = observed["ordered_results"]
            return {**link, "failure": "conflict", "ordered_results": choices,
                    "candidates": [r["result"] + " " + r["unit"] for r in choices]}
        del link["failure"]
        if len(pages) == 1 and key in ("psa_free", "tetanus_igg", "aldosterone"):
            context = lab_cells.source_context(text, pages[0], stamp, key, reading, primary)
            if "ratio_pct" in context:
                link["ratio_pct"] = context["ratio_pct"]
            elif not observed.get("reference"):
                observed = {**context, **observed}
        if (key in ("tetanus_igg", "diphtheriae_ab_iu_ml") and observed.get("reference") == "см. комментарий"
                and not any(reading.get(field) is not None for field in
                            ("ref_low", "ref_high", "reference_table", "reference_grade"))):
            from . import lab_comments
            extra = lab_comments.companion(key, stamp, text, reading, self._comment_files(root, stamp))
            reading = {**reading, **extra}
            for name in ("comment_sources", "possible_categories"):
                if name in extra:
                    link[name] = extra[name]
        return {**link, "value": reading["value"], "draw_date": stamp, "section": section or "",
                "printed_comment": observed.get("comment") or reading.get("printed_comment"),
                "legacy_scale": reading.get("legacy_scale"),
                "cells": observed, "reference_table": reading.get("reference_table"),
                "reference_kind": reading.get("reference_kind"),
                **{k: reading.get(k) for k in ("ref_low", "ref_high", "reference_withheld", "reference_grade", "method")},
                "form": _form_of(link["file"], text.lower())}


def reconcile(lab_dir: Optional[str] = None, ocr: bool = False) -> Dict[str, Any]:
    root = Path(lab_dir).expanduser() if lab_dir else _default_lab_dir()
    if root and not core.patient_source_allowed("labs_docs", root):
        return {"ok": False, "reason": "source_claimed_by_another_patient", "error": _t("store.source_patient_conflict")}
    if not root or not root.is_dir():
        # A folder that is visible but was not named is reported, not opened.
        # Naming it costs the reader one command and buys the guarantee that
        # nothing is read on a guess.
        hint = nearby_candidate()
        return {"ok": False,
                "error": _t("reconcile.no_folder",
                            path=root or _t("reconcile.autodetect_failed")),
                "candidate": str(hint) if hint else None,
                "candidate_hint": _t("reconcile.candidate_hint", path=hint) if hint else None}
    markers = core.lab_markers().get("markers", {})
    labs = core.labs().get("markers", {})
    # the profile index: marker -> [(date, value)]. The date is whatever the point
    # carries — a month from older imports, a day, or the draw with its clock time —
    # and a form's draw is matched to it by resolution, not by string. The index used
    # to be keyed by the stored date and looked up by MONTH, so once the loader began
    # storing the full stamp every point of every form read as «not in the profile».
    prof: Dict[str, List[Any]] = {}
    for k, m in labs.items():
        prof[k] = [(p["date"], p["value"]) for p in m.get("series", []) if "date" in p]

    files = sorted(root.rglob("*.pdf"))
    if core.managed_patient_sources() and any(not core.patient_source_allowed("labs_docs", f) for f in files if f.is_symlink()):
        return {"ok": False, "reason": "source_claimed_by_another_patient", "error": _t("store.source_patient_conflict")}
    unreadable: List[Dict[str, Any]] = []
    non_lab = 0
    unparsed_sections: List[Dict[str, Any]] = []
    missing: List[Dict[str, Any]] = []
    mismatch: List[Dict[str, Any]] = []
    alt_method: List[Dict[str, Any]] = []
    review_identity: List[Dict[str, Any]] = []
    covered = 0
    observation_covered = 0
    observation_coverage: Dict[str, Any] = {}
    coverage: Dict[str, Dict[str, Dict[str, str]]] = {}
    seen_markers: set = set()

    from .lab_completeness import Inventory, ranked_conflicts
    inventory = Inventory(files, markers)
    for f in files:
        try:
            inventory.source(f, ingest_labs._content_hash(f))
        except OSError:
            pass
        try:
            size = f.stat().st_size
        except Exception:
            size = 0
        text = ingest_labs._read_pdf(f)
        if text and inventory.inspect(f, text):
            continue
        if text is None:
            text = ""
        if len(text.strip()) < _MIN_TEXT:
            if ocr:
                text = _ocr(f) or text
            if len(text.strip()) < _MIN_TEXT:
                reason = _t("reconcile.no_text_layer" if size > 0 else "reconcile.empty_file")
                unreadable.append({"file": _rel(f, root), "reason": reason, "bytes": size})
                continue
        from .cgm_pdf import recognizes as _is_cgm_report
        if _is_cgm_report(text):
            inventory.secondary(f, "cgm_report")
            non_lab += 1
            continue
        non_lab_before = non_lab
        file_has_lab = False
        for document in ingest_labs.lab_documents(text):
            text = document["text"]
            if ingest_labs.derived_summary(text):
                inventory.secondary(f)
                non_lab += 1
                continue
            if document.get("problem"):
                inventory.section(f, document)
                unparsed_sections.append({"file": _rel(f, root), "reason": document["problem"],
                                          "section": document["section"],
                                          "detail": ingest_labs.section_problem(document)})
                continue
            if not (document.get("date_hint") or ingest_labs._DATE.search(text) or ingest_labs._DATE_FALLBACK.search(text)
                    or ingest_labs.english_date(text)[0]):
                inventory.section(f, document, reason="no_draw")
                non_lab += 1
                continue
            low = text.lower()
            # There used to be a rejection of a «genetic report» here by the words «полиморфизм /
            # nm_0 / генетическ» BEFORE parsing. It broke HYBRID forms: «Гормоны мочи» (estrogen
            # metabolites) print both a table of measurements and a section of COMT/CYP1B1
            # polymorphisms — the file was discarded whole, and its est_* points were invisible to
            # both reconciliations (in reconcile they fell neither into covered nor into missing;
            # in the provenance they hung as «manual»). The rejection is not needed: a purely
            # genetic report yields no marker at all and is cut off by the `not found` check below.
            conflicts: set[str] = set()
            units: list[str] = []
            date, found = ingest_labs.parse_report(text, markers, source=str(f), date_hint=document.get("date_hint"),
                                                    conflicts=conflicts, unit_issues=units)
            conflicts.update(getattr(text, "conflicting_markers", ()))
            observations = parse_observations(text)
            unknown = ingest_labs.unresolved_rows(text, observations)
            inventory.section(f, document, date, found, observations, unknown, conflicts, units)
            ym = _ym(date)
            if ym:
                saved = core.labs().get("observations", {})
                for record in observations:
                    key = record["key"]
                    candidates = [p for p in saved.get(key, {}).get("series", [])
                                  if same_draw(p.get("date"), date)]
                    row = {"marker": key, "date": ym, "draw_date": date, "value": record["result_text"],
                           "unit": record.get("unit"), "file": _rel(f, root), "kind": record["kind"]}
                    if not candidates:
                        missing.append(dict(row, reason=_t("reconcile.point_absent")))
                    elif not any(equivalent(record, point) for point in candidates):
                        mismatch.append(dict(row, pdf=record["result_text"],
                                             profile=candidates[0]["result_text"]))
                    else:
                        observation_covered += 1
                    seen_markers.add(key)
                    observation_coverage.setdefault(key, []).append(
                        {**record, "draw_date": date, "file": _rel(f, root)})
            if not ym or not (found or observations):
                non_lab += 1
                continue
            file_has_lab = True
            for key, v in found.items():
                seen_markers.add(key)
                val = v["value"]
                slot = coverage.setdefault(key, {}).setdefault(
                    ym, {"file": _rel(f, root), "draw_date": date, "value": val, "sources": []})
                # ALL sources for a (marker, month), not just the first: otherwise the reverse check
                # falsely complains about the second method of the same draw (LC-MS vs immunoassay).
                src = {"file": _rel(f, root), "draw_date": date, "value": val,
                       **({"censored": v["censored"]} if v.get("censored") else {}),
                       "form": _form_of(_rel(f, root), low),
                       **({"section": document["section"]} if document.get("section") else {})}
                if src not in slot["sources"]:
                    slot["sources"].append(src)
                same = [pv for pd, pv in prof.get(key, []) if same_draw(pd, date or ym)]
                close = [pv for pv in same if _close(val, pv)]
                if not same and v.get("source_record"):
                    from . import lab_changes
                    prior = lab_changes.review_identity(labs, key, date, lab_changes.reading(
                        v, v.get("unit") or markers[key].get("unit")), {**v, "source": {"path": str(f.resolve())}})
                    if prior:
                        review_identity.append({"marker": key, "prior": prior, "date": date, "file": _rel(f, root),
                            "reason": "review_identity", "detail": _t("ingest.review_identity", date=date,
                                marker=core.marker_name({"key": key}), prior=core.marker_name({"key": prior}))})
                        continue
                if key not in prof:
                    missing.append({"marker": key, "date": ym, "draw_date": date, "value": val,
                                    "unit": markers[key].get("unit"), "file": _rel(f, root),
                                    "reason": _t("reconcile.marker_absent")})
                elif not same:
                    missing.append({"marker": key, "date": ym, "draw_date": date, "value": val,
                                    "unit": markers[key].get("unit"), "file": _rel(f, root),
                                    "reason": _t("reconcile.point_absent")})
                elif not close:
                    # Not a divergence but the second method of the same draw: the marker has a
                    # preferred form declared (prefer_form, e.g. the LC-MS steroid profile), and
                    # the profile holds the value from exactly that one. Otherwise such pairs hang
                    # in «divergences» forever and screen off the real omissions.
                    pf = [x.lower() for x in core.marker_rules(markers[key], "prefer_form")]
                    if pf and not any(x in low for x in pf):
                        alt_method.append({"marker": key, "date": ym, "draw_date": date, "pdf": val,
                                           "profile": same[0], "file": _rel(f, root)})
                    else:
                        mismatch.append({"marker": key, "date": ym, "draw_date": date, "pdf": val,
                                         "profile": same[0], "file": _rel(f, root)})
                else:
                    covered += 1

        non_lab = non_lab_before + int(not file_has_lab)

    # The provenance goes to the PROFILE directory, which is where the profile
    # lives. It used to be written to `repo_dir()/profile` — a path built from
    # where the CODE is, so `SCHOLION_PROFILE_DIR` had no say over it. That is
    # why the test suite, whose whole isolation model is that variable, could not
    # protect against this file: the tests pointed the profile at a fixture and
    # the write went somewhere else entirely, into the source tree or into an
    # unpacked package. For an ordinary setup the two paths are the same folder,
    # so nothing moves; they differ exactly where it matters.
    from . import lab_review
    inventory_result = inventory.finish()
    checks = lab_review.index(CitedForms(str(root), markers), labs, ranked_conflicts(inventory_result))
    cov_path = core.profile_dir() / "labs_coverage.json"
    try:
        core.write_json(cov_path,
            {"_meta": {"generated_by": "scholion reconcile", "lab_dir": str(root),
                       "note": _t("reconcile.coverage_note")},
             "coverage": coverage, "observations": observation_coverage, "comparison_checks": checks}, indent=1)
        cov_written = str(cov_path)
    except Exception as e:
        cov_written = _t("reconcile.coverage_not_written", error=e)

    # make missing unique by (marker,date)
    seen = set(); miss_u = []
    for r in missing:
        k = (r["marker"], r.get("draw_date") or r["date"])
        if k in seen:
            continue
        seen.add(k); miss_u.append(r)
    miss_u.sort(key=lambda r: (r["marker"], r["date"]))
    mismatch.sort(key=lambda r: (r["marker"], r["date"]))
    alt_method.sort(key=lambda r: (r["marker"], r["date"]))

    return {"ok": True, "lab_dir": str(root),
            "completeness": inventory_result, "files_total": len(files), "files_non_lab": non_lab,
            "unreadable": unreadable, "unparsed_sections": unparsed_sections, "missing": miss_u, "mismatch": mismatch, "alt_method": alt_method,
            "review_identity": review_identity,
            "observation_covered": observation_covered, "covered_points": covered, "markers_seen": sorted(seen_markers),
            "coverage_path": cov_written, "disclaimer": core.labs().get("_meta", {}).get("note", "")[:0]}


# The first element is a catalogue key — the assay method, printed next to a value in the
# reverse check. The rest are the Russian substrings SEARCHED FOR in the form itself: input,
# not output, and therefore not translated.
_FORMS = (("form.lcms", ("жх-мс", "лх-мс", "(ответ мс)", "масс-спектром")),
          ("form.clia", ("ихла", "иммунохим", "иммунохемилюм")),
          ("form.elisa", ("иммунофермент",)),
          ("form.icpms", ("исп-мс",)),
          ("form.biochemistry", ("биохим", "клиническая химия")),
          ("form.cbc", ("общий анализ крови", "гематолог")),
          ("form.urine", ("моча", "мочи")))


def _form_of(rel: str, low: str) -> str:
    """The method/form of the source — so the reverse check tells a second method from an error."""
    hay = (rel + " " + low[:4000]).lower()
    for key, needles in _FORMS:
        if any(k in hay for k in needles):
            return _t(key)
    return "—"


def _rel(f: Path, root: Path) -> str:
    try:
        return str(f.relative_to(root))
    except Exception:
        return f.name


def _ocr(path: Path) -> Optional[str]:
    """OCR as a last resort (needs pdftoppm + tesseract with rus)."""
    import shutil, subprocess, tempfile, os
    if not (shutil.which("pdftoppm") and shutil.which("tesseract")):
        return None
    try:
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(["pdftoppm", "-r", "200", "-png", str(path), os.path.join(td, "p")],
                           timeout=120, capture_output=True)
            out = []
            for png in sorted(Path(td).glob("p*.png")):
                r = subprocess.run(["tesseract", str(png), "stdout", "-l", "rus"],
                                   timeout=120, capture_output=True, text=True)
                out.append(r.stdout)
            return "\n".join(out)
    except Exception:  # quiet: no OCR text keeps the form below the minimum: listed as unreadable (FAIL)
        return None


def selfcheck_summary(res: Dict[str, Any]) -> str:
    """A short self-check banner for the start of the application or a session.
    PASS/FAIL is tied to unreadable — it is unreadable forms that lose data silently.
    missing/mismatch are informational (a manual check), they do not turn the status red."""
    if not res.get("ok"):
        return _t("selfcheck.failed", error=res.get("error", ""))
    un = res.get("unreadable", [])
    miss = res.get("missing", [])
    mm = res.get("mismatch", [])
    lines = []
    unparsed = res.get("unparsed_sections", [])
    if un:
        lines.append(_t("selfcheck.unreadable", n=len(un)))
        for u in un[:12]:
            lines.append(f"   🔴 {u['file']} — {u['reason']}")
        lines.append(_t("selfcheck.unreadable_hint"))
    elif not unparsed and not res.get("completeness"):
        lines.append(_t("selfcheck.ok"))
    if unparsed:
        lines.append(_t("selfcheck.unparsed_sections", n=len(unparsed)))
        for section in unparsed[:12]:
            lines.append(f"   🔴 {section['file']} — {section.get('detail') or section['reason']}")
    if res.get("completeness"):
        from .lab_completeness import summary
        lines.append(summary(res))
    for review in res.get("review_identity", []):
        lines.append(review["detail"])
    lines.append(_t("selfcheck.counters", files=res.get("files_total"),
                    covered=res.get("covered_points"), missing=len(miss), mismatch=len(mm)))
    return "\n".join(lines)
