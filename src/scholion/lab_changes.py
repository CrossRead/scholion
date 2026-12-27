"""A private in-memory laboratory projection using the same store as live imports."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from collections import Counter
from typing import Any

from . import core


def compatible(marker: str, unit: str) -> bool:
    """Check dimensions without assuming a conversion between mass and amount."""
    if marker == "t3_rt3_index":
        return core.unit_identity(unit) in {"{index}", "U", "1"}
    if marker == "t3_reverse":
        return core.unit_identity(unit) in {
            "nmol/L", "pmol/L", "ng/dL", "ng/mL", "pg/mL", "ng/L", "ug/L", "pg/dL"}
    return True


# Previous keys are candidates for review only. They are never aliases.
_PREVIOUS = {"iron_serum_mass": "iron_blood", "magnesium_serum_mass": "magnesium_blood",
             "calcium_serum_mass": "calcium_blood", "zinc_serum_mass": "zinc",
             "vitamin_d3_25oh": "vitamin_d"}


def _origin(point):
    for field in ("ingest_method", "source", "source_record"):
        source = point.get(field)
        if isinstance(source, dict) and source.get("path"):
            return source["path"]
    return None


def review_identity(markers, marker, date, incoming, context):
    """Hold a possible duplicate without moving an existing series or its evidence."""
    previous = _PREVIOUS.get(marker)
    if not previous or not context.get("source_record"):
        return None
    if marker.endswith("_serum_mass") and context.get("specimen") != "serum":
        return None
    series = markers.get(previous) or {}
    path = _origin(context)
    for old in series.get("series", []):
        when = old.get("date")
        if not when or not (date.startswith(when) or when.startswith(date)):
            continue
        if marker.endswith("_serum_mass") and old.get("specimen") in ("whole_blood", "plasma"):
            continue
        origin = _origin(old)
        same_file = bool(path and origin and (path == origin or
                         Path(path).is_absolute() and Path(origin).is_absolute()
                         and Path(path).resolve() == Path(origin).resolve()))
        digest = context.get("_report_digest") or (context.get("source") or {}).get("sha256")
        if digest and digest == (old.get("source_record") or {}).get("source_sha256"):
            return previous
        same_form = bool(context.get("form_id") and context["form_id"] == old.get("form_id"))
        exact = (old.get("value") == incoming["value"] and old.get("censored") == incoming["censored"]
                 and core.unit_identity(series.get("unit") or "") == core.unit_identity(incoming["unit"] or ""))
        if same_form or same_file or (exact and not (path and origin)):
            return previous
    return None


def reading(point, unit):
    return {**{field: point.get(field) for field in ("value", "ref_low", "ref_high", "censored")},
            "unit": unit}


class ImportCounts:
    """Compare the first and last accepted state of each draw across all files."""

    def __init__(self):
        self.files: set[Path] = set()
        self.rows: dict[tuple, tuple] = {}

    def record(self, kind, key, previous, current):
        identity = kind, key, current["date"]
        if previous:
            prior = kind, key, previous["date"]
            if prior in self.rows:
                previous = self.rows.pop(prior)[0]
        self.rows[identity] = previous, current

    def summary(self):
        from .lab_observations import equivalent
        counts = {f"{kind}_{action}": 0 for kind in ("points", "observations")
                  for action in ("added", "updated", "unchanged")}
        counts["metadata_updated"] = 0
        for (kind, _, _), (old, new) in self.rows.items():
            state = "added" if old is None else "unchanged" if old == new else "updated"
            counts[f"{kind}_{state}"] += 1
            if (state == "updated" and old["date"] == new["date"] and
                    (reading(old, None) == reading(new, None) if kind == "points" else equivalent(old, new))):
                counts["metadata_updated"] += 1
        return counts


def preview_counts(counts):
    if not counts:
        return {}
    return {"import_counts": counts, "would_add": counts["points_added"],
            "would_update": counts["points_updated"], "would_observe": counts["observations_added"],
            "would_update_observations": counts["observations_updated"],
            "points_unchanged": counts["points_unchanged"], "observations_unchanged": counts["observations_unchanged"],
            "points_added": 0, "points_updated": 0, "observations_added": 0, "observations_updated": 0}


class Projection(dict):
    """Only import calls explicitly supplied this object can change the preview."""

    def __init__(self):
        from . import store
        path = store._path("labs.json")
        super().__init__(json.loads(path.read_bytes()) if path.exists() else {"markers": {}})
        self.changes: list[dict[str, Any]] = []

    def compare(self, marker, date, old, incoming, manual, enrich=False):
        before = reading(old, incoming["unit"]) if old else None
        state = ("new" if before is None else "same" if before == incoming else "changed" if enrich else
                 "manual" if manual else "changed")
        self.changes.append({"marker": marker, "date": date, "state": state,
                             "name": core.marker_name({"key": marker}),
                             "unit_label": core.unit_label(incoming["unit"] or ""),
                             "current": before, "incoming": incoming})

    def report(self):
        # Compare the final reading with the original profile. Retain every
        # intervening disagreement for inspection, including A -> B -> A.
        changes: list[dict[str, Any]] = []
        latest: dict[tuple[str, str], dict[str, Any]] = {}
        for item in self.changes:
            key = item["marker"], item["date"]
            previous = latest.get(key)
            if (previous is None or item["state"] == "manual" or previous["state"] == "manual"
                    or item["current"] != previous["incoming"]):
                latest[key] = dict(item)
                changes.append(latest[key])
                continue
            if previous["incoming"] != item["incoming"]:
                previous.setdefault("intermediate", []).append(previous["incoming"])
            previous["incoming"] = item["incoming"]
            original = previous["current"]
            previous["state"] = ("new" if original is None else
                                 "same" if original == item["incoming"] else "changed")
        return {"changes": changes,
                "change_counts": dict(Counter(item["state"] for item in changes))}


def fingerprint(folder: Path, files, force):
    """Bind the plan to the validated import root, inputs, profile and mode."""
    from . import store
    paths = [store._path("labs.json"), store._path("metrics.json"), core.ingest_manifest_path("labs")]
    witnesses = []
    if any(not path.resolve().is_relative_to(folder) for path in files):
        raise ValueError("Laboratory source no longer belongs to the selected folder")
    for path in [*paths, *files]:
        digest = hashlib.sha256()
        if path.exists():
            with path.open("rb") as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(block)
        witnesses.append((str(path.resolve()), digest.hexdigest() if path.exists() else "absent"))
    identity = [str(core.profile_dir().resolve()), str(folder), bool(force), witnesses]
    return hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
