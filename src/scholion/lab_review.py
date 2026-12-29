"""Read-only comparison gates. A file witness alone cannot validate a measurement."""
from __future__ import annotations

import hashlib
import json
import re

from . import core, lab_cells
from .i18n import t

_RENAL = {"CKD-EPI cr": "creatinine", "CKD-EPI cys": "cystatin", "CKD-EPI cr-cys": "combined"}


def token(key, unit, point, *, profile=None):
    """Tie an audit to this exact reading, including its link, sign and printed limits."""
    if profile is None:
        profile = core.metrics_json().get("profile") or {}
    fields = ["cells-v3", key, unit, profile.get("smoking") if key == "cea" else None,
               core.profile_sex_of(profile.get("sex")), profile.get("birth_year"),
              profile.get("birth_date"), core.age_from(profile, on=point.get("date") or ""),
              *(point.get(f) for f in ("date", "value", "censored", "method", "specimen", "ref_low", "ref_high",
                                       "reference_withheld", "reference_kind", "reference_grade", "reference_table",
                                       "source_record"))]
    if key in ("tetanus_igg", "diphtheriae_ab_iu_ml"):
        from . import lab_comments
        fields.append(lab_comments.sources(point.get("date")))
    return hashlib.sha256(json.dumps(fields, sort_keys=True).encode()).hexdigest()


def index(citations, labs, disputes=None):
    results = {}
    for key, marker in labs.items():
        unit = marker.get("unit")
        for point in marker.get("series", []):
            if not point.get("date") or not isinstance(point.get("value"), (float, int)):
                continue
            checked = citations.check(key, point, unit)
            if checked is None:
                continue
            result = lab_cells.review(key, point, checked)
            options = (disputes or {}).get((key, point["date"]), ())
            digest = (point.get("source_record") or {}).get("source_sha256")
            if (result["verification"]["measurement"] and
                    any(r["source_sha256"] == digest for r in options)):
                # A verified transcription can still disagree with another issued report.
                result["reason"] = "conflict"
                result["verification"].update(assessment=False, reason="competing_reports", reports=options)
            results[token(key, unit, point)] = result
    return results


def scale(key, unit):
    """Match printed spellings only for the assays that explicitly use them."""
    alias = {
        "homa_ir": {"ед": "U"},
        "aptt": {"сек.": "s"},
        "ag_ratio": {"отн.ед.": "U", "ед": "U"},
        "t3_rt3_index": {"индексзначения": "{index}"},
        "thyroid_iti": {"индексзначения": "{index}"},
        "thyroid_ippk": {"индексзначения": "{index}"},
    }.get(key, {})
    return alias.get("".join((unit or "").lower().split()), core.unit_identity(lab_cells.spelling(key, unit or "")))


def _gate(key, marker, point, result=None, *, batch=None):
    record = point.get("source_record") or {}
    unit = marker.get("unit")
    result = {} if result is None else result
    if isinstance(record, dict) and record.get("source_sha256"):
        # A projection reads one snapshot. Keep the token specific to the
        # individual draw, including age at collection and the printed limits.
        if batch is None:
            batch = {}
        if "checks" not in batch:
            path = core.profile_dir() / "labs_coverage.json"
            batch["checks"] = core._read_json(path).get("comparison_checks", {})
            batch["profile"] = core.metrics_json().get("profile") or {}
        digest = token(key, unit, point, profile=batch["profile"])
        result.update(batch["checks"].get(digest, {}))
        # An earlier review could have refused to open an archived citation
        # solely because the import folder changed. Recheck that exact stored
        # document in the patient's declared raw slot, without reimporting the
        # history or trusting a different report. Share the PDF within a read.
        proof = result.get("verification") or {}
        if result.get("reason") == "unverified" and proof.get("file") is False and not proof.get("reports"):
            from .reconcile import CitedForms
            if "archived_citations" not in batch:
                batch["archived_citations"] = CitedForms(None, core.lab_markers()["markers"])
            checker = batch["archived_citations"]
            try:
                if checker.archived_root(record.get("path")):
                    checked = checker.check(key, point, unit)
                    if checked:
                        reviewed = lab_cells.review(key, point, checked)
                        if reviewed.get("verification", {}).get("measurement"):
                            result.clear()
                            result.update(reviewed)
            except (OSError, RuntimeError, ValueError):
                pass
    if isinstance(record, dict) and (record.get("ordered_results") or record.get("competing_reports")):
        return "conflict", None
    if key == "pdw" and unit and core.unit_identity(unit) != "fL":
        return "unit", None
    if isinstance(record, dict) and record.get("unit") and unit:
        printed = record["unit"]
        saved = scale(key, unit)
        source = scale(key, printed)
        if source != saved:
            spec = core.lab_markers()["markers"].get(key, {})
            # A printed alias can belong to the assay dictionary even when
            # its generic unit identity is not an accepted spelling there.
            def resolve(raw, identity):
                direct = core.resolve_unit(spec, raw)
                return direct if direct.get("ok") else core.resolve_unit(spec, identity)
            left, right = resolve(printed, source), resolve(unit, saved)
            if (not left.get("ok") or not right.get("ok") or left.get("canonical") != right.get("canonical")
                    or ((left.get("factor"), left.get("offset")) != (right.get("factor"), right.get("offset"))
                        and not (result and not result.get("reason") and saved == spec.get("unit")))):
                return "unit", None
    if isinstance(record, dict) and record.get("source_sha256") and not result:
        return "refresh", None
    if result.get("reason"):
        return result["reason"], None
    if key == "aldosterone" and isinstance(record, dict):
        if (re.search(r"реб[её]н|новорожд|ходьб|поко[йея]", str(record.get("reference", "")), re.I)
                or (not result and (record or point.get("ingest_method") or point.get("date_source") == "form")
                    and not record.get("reference"))):
            return "reference", None
    if point.get("reference_withheld") and "bounds" not in result and not (point.get("reference_grade") or result.get("grade")):
        return "reference", None
    return None, result.get("method")


class _Projected(dict):
    """Only in-memory projections may carry a successful review through a second view."""


def reason(key, marker, point):
    if point.get("comparison_issue") or isinstance(point, _Projected):
        return point["comparison_issue"]
    return _gate(key, marker, point)[0]


def project(key, marker, *, batch=None):
    """Keep the saved values inspectable. Do not write annotations into cached profile data."""
    points, notes = [], []
    methods = set()
    for original in marker["series"]:
        result: dict = {}
        issue, observed_method = _gate(key, marker, original, result, batch=batch)
        point = original
        if result:
            proof = dict(result["verification"])
            if issue == "unit":
                proof.update(assessment=False, reason="unit")
            # The checked token belongs to the saved point. Rehashing an
            # enriched projection would reject its newly restored bounds.
            point = {**original, "verification": proof, "comparison_issue": issue}
            if not issue and result.get("grade"):
                point.update(reference_grade=result["grade"], reference_table=result.get("table"),
                             reference_withheld=True, ref_low=None, ref_high=None)
            if not issue and "bounds" in result:
                point["reference_withheld"] = False
                point.update(zip(("ref_low", "ref_high"), result["bounds"]))
            if proof.get("reason"):
                notes.append(f'{original.get("date", "")} · ' + lab_cells.explain(proof))
        record = original.get("source_record")
        choices = record.get("ordered_results") if isinstance(record, dict) else None
        versions = record.get("competing_reports") if isinstance(record, dict) else None
        if versions and not result.get("verification", {}).get("reports"):
            notice = lab_cells.explain({"reason": "competing_reports", "reports": versions})
            notes.append(f'{original.get("date", "")} · ' + notice)
        if choices and not result.get("verification", {}).get("ordered_results"):
            notes.append(f'{original.get("date", "")} · ' + lab_cells.selection_notice(choices))
        if key == "egfr_ckdepi":
            method = observed_method or original.get("method")
            method = method if method in _RENAL else "CKD-EPI"
            methods.add(method)
            point = {**point, "method": method, "comparison_issue": issue}
            notes.append(f'{point.get("date", "")} · ' + t("labs.renal_" + _RENAL.get(method, "unspecified")))
        if issue:
            point = {**point, "comparison_issue": issue, "reference_withheld": True,
                     "ref_low": None, "ref_high": None, "reference_grade": None}
            if not result and not ((choices or versions) and issue == "conflict"):
                notes.append(f'{point.get("date", "")} · ' + t("labs.review_" + issue))
        points.append(_Projected(point) if result or key == "egfr_ckdepi" else point)
    if len(methods) > 1 or ("CKD-EPI" in methods and len(points) > 1):
        notes.append(t("labs.review_methods"))
        points = [{**p, "trend_withheld": True} for p in points]
    if any(p.get("comparison_issue") for p in points):
        marker = {**marker, "ref_low": None, "ref_high": None}
    return {**marker, "series": points, "review_notes": notes}
