"""Read-only comparison gates. A file witness alone cannot validate a measurement."""
from __future__ import annotations

import hashlib
import json
import re

from . import core, lab_cells
from .i18n import t

_RENAL = {"CKD-EPI cr": "creatinine", "CKD-EPI cys": "cystatin", "CKD-EPI cr-cys": "combined"}


def token(key, unit, point):
    """Tie an audit to this exact reading, including its link, sign and printed limits."""
    profile = core.metrics_json().get("profile") or {}
    fields = ["cells-v2", key, unit, core.profile_sex_of(profile.get("sex")), profile.get("birth_year"),
              profile.get("birth_date"), core.age_from(profile, on=point.get("date") or ""),
              *(point.get(f) for f in ("date", "value", "censored", "method", "specimen", "ref_low", "ref_high",
                                       "reference_withheld", "reference_kind", "reference_grade", "reference_table",
                                       "source_record"))]
    return hashlib.sha256(json.dumps(fields, sort_keys=True).encode()).hexdigest()


def index(citations, labs):
    results = {}
    for key, marker in labs.items():
        unit = marker.get("unit")
        for point in marker.get("series", []):
            if not point.get("date") or not isinstance(point.get("value"), (float, int)):
                continue
            checked = citations.check(key, point, unit)
            if checked is None:
                continue
            results[token(key, unit, point)] = lab_cells.review(key, point, checked)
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


def _gate(key, marker, point, result=None):
    record = point.get("source_record") or {}
    unit = marker.get("unit")
    result = {} if result is None else result
    if isinstance(record, dict) and record.get("source_sha256"):
        path = core.profile_dir() / "labs_coverage.json"
        result.update(core._read_json(path).get("comparison_checks", {}).get(token(key, unit, point), {}))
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
    if point.get("reference_withheld") and not (point.get("reference_grade") or result.get("grade")):
        return "reference", None
    return None, result.get("method")


class _Projected(dict):
    """Only in-memory projections may carry a successful review through a second view."""


def reason(key, marker, point):
    if point.get("comparison_issue") or isinstance(point, _Projected):
        return point["comparison_issue"]
    return _gate(key, marker, point)[0]


def project(key, marker):
    """Keep the saved values inspectable. Do not write annotations into cached profile data."""
    points, notes = [], []
    methods = set()
    for original in marker["series"]:
        result: dict = {}
        issue, observed_method = _gate(key, marker, original, result)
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
                point.update(zip(("ref_low", "ref_high"), result["bounds"]))
            if proof.get("reason"):
                notes.append(f'{original.get("date", "")} · ' + lab_cells.explain(proof))
        if key == "egfr_ckdepi":
            method = observed_method or original.get("method")
            method = method if method in _RENAL else "CKD-EPI"
            methods.add(method)
            point = {**point, "method": method, "comparison_issue": issue}
            notes.append(f'{point.get("date", "")} · ' + t("labs.renal_" + _RENAL.get(method, "unspecified")))
        if issue:
            point = {**point, "comparison_issue": issue, "reference_withheld": True,
                     "ref_low": None, "ref_high": None, "reference_grade": None}
            if not result:
                notes.append(f'{point.get("date", "")} · ' + t("labs.review_" + issue))
        points.append(_Projected(point) if result or key == "egfr_ckdepi" else point)
    if len(methods) > 1 or ("CKD-EPI" in methods and len(points) > 1):
        notes.append(t("labs.review_methods"))
        points = [{**p, "trend_withheld": True} for p in points]
    if any(p.get("comparison_issue") for p in points):
        marker = {**marker, "ref_low": None, "ref_high": None}
    return {**marker, "series": points, "review_notes": notes}
