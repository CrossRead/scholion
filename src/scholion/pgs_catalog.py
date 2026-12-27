"""Public PGS discovery and read-only review of a replacement catalogue."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from collections import Counter
from datetime import date
from functools import lru_cache
from pathlib import Path

from . import core, prs
from .i18n import t

INDEX = Path(__file__).with_name("knowledge") / "pgs_index.json"
_FIELDS = ("label", "mapped", "trait_id", "variants", "training", "evaluation",
           "terms", "supported", "reference", "source_hash", "reference_hash")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def snapshot(scores, references, released):
    """Build fingerprints from public metadata, never scoring files."""
    date.fromisoformat(released)
    def read(raw, delim):
        return csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter=delim)
    refs = {}
    for ref in read(references, "\t"):
        pid = ref["pgs_id"]
        if not re.fullmatch(r"[a-f0-9]{64}", ref["distribution_sha256"]):
            raise ValueError("Missing scale fingerprint")
        if pid in refs or not re.fullmatch(r"PGS[0-9]{6}", pid):
            raise ValueError("Invalid reference ID")
        refs[pid] = ref
    models = {}
    for r in read(scores, ","):
        pid = r["Polygenic Score (PGS) ID"]
        if pid in models or pid not in refs or date.fromisoformat(r["Release Date"]) > date.fromisoformat(released):
            raise ValueError("Inconsistent catalogue")
        def fingerprint(record):
            return digest(json.dumps(record, sort_keys=True).encode())
        ref = refs[pid]
        terms = r["License/Terms of Use"]
        if terms.startswith("PGS obtained from the Catalog"):
            terms = "PGS Catalog / EBI + author terms"
        supported = (r["Number of Interaction Terms"] == "0" and
                     r["Type of Variant Weight"] in ("beta", "log(OR)", "ln(OR)", "log(HR)") and
                     bool(re.fullmatch(r"[A-Za-z]+_[0-9]+", r["Mapped Trait(s) (EFO ID)"])))
        models[pid] = [r["Reported Trait"], r["Mapped Trait(s) (EFO label)"],
                       r["Mapped Trait(s) (EFO ID)"], int(r["Number of Variants"]),
                       r["Ancestry Distribution (%) - Score Development/Training"],
                       r["Ancestry Distribution (%) - PGS Evaluation"], terms, supported,
                       ref["reference_state"], fingerprint(r), fingerprint(ref)]
    if not models or models.keys() != refs.keys():
        raise ValueError("Incomplete catalogue")
    return {"_meta": {"source_tier": "curated_reference", "source": "https://www.pgscatalog.org/downloads/",
                      "released": released, "catalog_updated": released,
                      "scores_sha256": digest(scores),
                      "references_sha256": digest(references)}, "models": models}


@lru_cache(maxsize=1)
def index():
    return json.loads(INDEX.read_text(encoding="utf-8"))


_AUDIT_STATES = {"complete_sum", "partial_sum", "model_header_differs_from_declared",
                 "requires_specialized_genotyping", "unsupported_interactions",
                 "model_rows_differ_from_declared", "no_usable_calls"}


def _historical_states():
    """Only serve a dated technical audit belonging to the currently attached genome."""
    from . import genome
    from .prs_recompute import _stamp
    path = core.profile_dir() / "pgs_catalog_audit.json"
    if not path.is_file() or path.is_symlink():
        return {}, None
    try:
        if path.stat().st_size > 4_000_000:
            return {}, None
        data = json.loads(path.read_text(encoding="utf-8"))
        vcf = genome.vcf_path()
        if not vcf or not vcf.is_file() or data["connected_genome"] != {"path": str(vcf.resolve()), "stat": _stamp(vcf)}:
            return {}, None
        when = date.fromisoformat(data["checked_on"]).isoformat()
        states = data["states"]
        if not isinstance(states, dict) or not all(re.fullmatch(r"PGS[0-9]{6}", k) and v in _AUDIT_STATES
                                                  for k, v in states.items()):
            return {}, None
        return states, when
    except (OSError, KeyError, TypeError, ValueError):
        return {}, None


def overview():
    states, when = _historical_states()
    counts = Counter(states.values())
    return {"total": len(index()["models"]), "released": index()["_meta"]["released"],
            "audit": {"on": when, "total": len(states), "complete": counts["complete_sum"],
                      "partial": counts["partial_sum"], "unscored": len(states)-counts["complete_sum"]-counts["partial_sum"]}
            if when else None}


def record(pid):
    fields = index()["models"].get(pid) if isinstance(pid, str) else None
    if not fields:
        return None
    row = dict(zip(_FIELDS, fields))
    from .pgs_validation import source_conflict
    reason = source_conflict({"pgs_id": pid})
    independent = [ref for ref in core._read_knowledge("prs_references.json").get("references", ())
                   if ref.get("pgs_id") == pid and ref.get("catalogue_source_sha256") == row["source_hash"]
                   and not ref.get("review_required")]
    if reason:
        row.update(supported=False, paused_reason=t("prs.validation." + reason))
    elif independent:
        # A reviewed composite may have an unspecified weight type in the
        # public index. Accept only the exact independently reproduced entry.
        row.update(supported=True, reference="project_reviewed_exact_files")
    from .pgs_reference_revision import model as reference_model, release as reference_release
    current_reference = reference_release()
    reviewed = reference_model(pid)
    if reviewed:
        status, matched, total = reviewed.get("quality", (None, None, None))
        populations = sorted(reviewed.get("ordinary", {}))
        from .pgs_manifest import descriptor
        manifest = descriptor(pid, "GRCh38")
        formula_review = reviewed.get("formula_review") or {}
        formula_conflict = formula_review.get("reference_compatible") is False
        ready = bool(not formula_conflict and manifest and status == "ok" and total and matched is not None
                     and .9 <= matched / total <= 1 and populations and not reviewed.get("audit_error_codes"))
        if row["reference"] != "project_reviewed_exact_files":
            row["reference"] = "cached_distribution_needs_provenance" if ready else "cached_quarantine"
        row["reference_review"] = {
            "revision": current_reference["_meta"]["reference_revision"],
            "matched": matched, "total": total, "ordinary_available": ready,
            "populations": populations if ready else [],
            "sex_reference_review_required": bool(reviewed.get("sex_reference_review_required")),
            "sex_specific": bool(reviewed.get("sex_specific")),
            "audit_error_codes": reviewed.get("audit_error_codes", []),
            "formula_review": formula_review,
            "source_coordinate_review": reviewed.get("source_coordinate_review"),
            "matched_rows": {k: manifest[k] for k in ("sha256", "scoring_source_sha256", "scores_version", "matched_rows_version", "variants_strand_flipped")} if manifest else None,
            "artifacts": current_reference["artifacts"],
        }
        key = ("prs.catalog.reference_excluded" if reviewed.get("audit_error_codes") else
               "prs.catalog.reference_current" if ready else "prs.catalog.reference_hold")
        row["reference_note"] = t(key,
                                  matched=matched if matched is not None else "—", total=total or "—")
        if formula_conflict:
            row["reference_note"] += " " + t("prs.validation.reference_manifest_formula_mismatch")
        if reviewed.get("sex_reference_review_required"):
            row["reference_note"] += " " + t("prs.catalog.sex_reference_review")
    elif row["reference"] != "project_reviewed_exact_files":
        row["reference"] = "cached_quarantine"
        row["reference_note"] = t("prs.catalog.reference_absent")
    if independent and not reason:
        populations = sorted({ref["population"] for ref in independent})
        builds = sorted({build for ref in independent for build in ref.get("model_sha256_by_build", {})})
        row["independent_reference"] = {"populations": populations, "builds": builds}
        row["reference_note"] = t("prs.catalog.reference_independent", populations=", ".join(populations),
                                  builds=", ".join(builds))
    row.update(pgs_id=pid, source="https://www.pgscatalog.org/score/" + pid + "/")
    return row


def response(status, **extra):
    return dict(mode="catalog", status=status, ok=status in ("results", "changes", "history", "running", "stopped"),
                message=t("prs.catalog." + status), disclaimer=t("prs.compare.limit"), saved=False, **extra)


def search(query, offset=0):
    if not isinstance(query, str) or type(offset) is not int or offset < 0:
        return response("invalid")
    q = " ".join(query.casefold().replace(":", "_").split())
    if not q or len(q) > 160:
        return response("invalid")
    pins = prs._pinned_models()
    names = {p["pgs_id"]: p["label"] for p in pins.values()}
    names.update({pins[r["term"]]["pgs_id"]: r["model_evidence"][pins[r["term"]]["pgs_id"]]["label"]
                  for r in prs._load_traits() if r.get("term") in pins and
                  (r.get("model_evidence") or {}).get(pins[r["term"]]["pgs_id"], {}).get("label")})
    aliases = index().get("synonyms", {})
    words = [] if q == "*" else aliases.get(q, q).split()
    historical, when = _historical_states()
    ids = []
    for pid, row in index()["models"].items():
        text = " ".join([pid, *row[:3], names.get(pid, "")]).casefold()
        if all(w in text for w in words):
            ids.append(pid)
    ids.sort(key=lambda i: (i not in names, i))
    items = []
    for pid in ids[offset:offset+25]:
        item = record(pid)
        item["panel"] = pid in names
        item["panel_label"] = names.get(pid)
        if pid in historical:
            item["audit"] = {"on": when, "state": historical[pid],
                             "label": t("prs.audit." + historical[pid])}
        item["readiness"] = t("prs.catalog.select" if item["supported"] else "prs.catalog.unsupported")
        items.append(item)
    from .pgs_reference_revision import release as reference_release
    snapshot_info = dict(index()["_meta"])
    snapshot_info["reference_revision"] = reference_release().get("_meta", {}).get("reference_revision")
    return response("results", items=items, total=len(ids), offset=offset, snapshot=snapshot_info)


def changes():
    """Only inspect the two designated files with a separately prepared manifest."""
    root = core.work_dir() / "pgs-review"
    try:
        if root.is_symlink():
            return response("invalid")
        def load(name, limit):
            path = root / name
            if path.is_symlink() or not path.is_file() or path.stat().st_size > limit:
                raise ValueError("Missing or oversized snapshot")
            return path.read_bytes()
        manifest = json.loads(load("manifest.json", 4096))
        before = index()
        old = before["_meta"]
        if date.fromisoformat(manifest["released"]) < date.fromisoformat(old["released"]):
            return response("rollback")
        scores = load("scores.csv", 64_000_000)
        refs = load("reference-screen.tsv", 12_000_000)
        if digest(scores) != manifest["scores_sha256"] or digest(refs) != manifest["references_sha256"]:
            return response("invalid")
        after = snapshot(scores, refs, manifest["released"])
        a, b = before["models"], after["models"]
        if len(b) != manifest["count"]:
            return response("invalid")
        return response("changes", before=old, after=after["_meta"], added=sorted(b.keys()-a.keys()),
                        removed=sorted(a.keys()-b.keys()),
                        changed=sorted(i for i in a.keys() & b.keys() if a[i][-2] != b[i][-2]),
                        scales=sorted(i for i in a.keys() & b.keys() if a[i][-1] != b[i][-1]))
    except (OSError, KeyError, TypeError, ValueError, csv.Error):
        return response("invalid")


def eligible(entry):
    """Apply organ-specific restrictions to catalogue-only outcomes too."""
    text = (entry["label"] + " " + entry["mapped"]).casefold()
    if re.search(r"\b(prostate|testicular|male|men|sperm)\b", text):
        return core.profile_sex() == "male"
    if re.search(r"\b(female|women|breast|ovarian|menopause|menarche|uterine|pregnancy|endometrial)\b", text):
        return core.profile_sex() == "female"
    return True
