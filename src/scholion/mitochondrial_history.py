"""Sample passports, versioned observations and scoped mitochondrial evidence."""
from __future__ import annotations

from calendar import monthrange
from datetime import date
import hashlib
import json
import re
from typing import Any

from .scientific_review import source_refresh_status
from .i18n import t

MATERIALS = ('unknown', 'blood', 'saliva', 'buccal', 'muscle', 'urine', 'other')


def fingerprint(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False).encode('utf-8')).hexdigest()


def _interval(value: str | None) -> tuple[date, date] | None:
    if not value:
        return None
    if re.fullmatch(r'\d{4}-\d{2}', value):
        year, month = map(int, value.split('-'))
        return date(year, month, 1), date(year, month, monthrange(year, month)[1])
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        raise ValueError('sample_date')
    day = date.fromisoformat(value)
    return day, day


def sample_key(source: Any) -> str | None:
    # The alignment itself identifies the recording; rebuilding its index does
    # not create a new specimen. The opaque witness never reveals its location.
    if isinstance(source, list) and source and isinstance(source[0], str):
        return fingerprint(['alignment', source[0]])
    return None


def sample(source: Any, previous: dict, material: str | None = None,
           collected: str | None = None) -> dict:
    key = sample_key(source)
    saved = previous.get('sample') or {} if sample_key(previous.get('source')) == key and key else {}
    if material is not None and material not in MATERIALS:
        raise ValueError('sample_material')
    if collected is not None and not isinstance(collected, str):
        raise ValueError('sample_date')
    collection = (collected or None) if collected is not None else saved.get('collection_date')
    interval = _interval(collection)
    if interval and interval[0] > date.today():
        raise ValueError('sample_date')
    tissue = material if material is not None else saved.get('material', 'unknown')
    return {'id': key, 'material': tissue, 'collection_date': collection,
            'date_precision': 'unknown' if collection is None else 'month' if len(collection) == 7 else 'day',
            'material_source': 'user_reported' if tissue != 'unknown' else 'unknown',
            'date_source': 'user_reported' if collection else 'unknown',
            'identity_scope': 'alignment_witness' if key else 'unknown'}


def _sample(saved: dict) -> dict:
    return saved.get('sample') or sample(saved.get('source'), {})


def passport(saved: dict) -> dict:
    method = saved.get('method') or {}
    ann = saved.get('clinvar') or {}
    observed = _sample(saved)
    checked = (saved.get('annotated_at') or '')[:10] or None
    return {**observed, 'processed_at': saved.get('created_at'),
            'alignment_assembly': saved.get('alignment_assembly'),
            'reference': saved.get('reference'),
            'reference_verification': saved.get('reference_verification'),
            'method_revision': method.get('revision'),
            'method_digest': fingerprint(method) if method else None,
            'annotation_version': ann.get('date'), 'annotation_checked_on': checked,
            'annotation_review': source_refresh_status(checked, date.today())}


def _snapshot(saved: dict) -> dict:
    return {key: value for key, value in saved.items() if key != 'history'}


def _revision(saved: dict) -> str:
    payload = _snapshot(saved)
    # The timestamps record when the observation was made and last annotated.
    # They alone do not make a different scientific observation.
    return fingerprint({k: v for k, v in payload.items() if k not in ('created_at', 'annotated_at')})


def transition(previous: dict, result: dict) -> dict:
    """Preserve full previous observations inside the atomic profile record."""
    if not previous or 'variants' not in previous:
        return {**_snapshot(result), 'history': []}
    history = list(previous.get('history') or [])
    prior_revision = _revision(previous)
    if prior_revision != _revision(result) and all(_revision(old) != prior_revision for old in history):
        history.append(_snapshot(previous))
    return {**_snapshot(result), 'history': history}


def _alleles(row: dict) -> dict:
    return {(v['position'], v['ref'], v['alt']): v for v in row.get('variants') or []
            if v['status'] == 'supported'}


def comparison(previous: dict, current: dict) -> dict:
    a, b = passport(previous), passport(current)
    reasons = []
    if not a['id'] or not b['id']:
        reasons.append('sample_unknown')
    elif a['id'] == b['id']:
        reasons.append('same_sample')
    if a['material'] == 'unknown' or b['material'] == 'unknown':
        reasons.append('material_unknown')
    elif a['material'] != b['material']:
        reasons.append('material_differs')
    try:
        first, second = _interval(a['collection_date']), _interval(b['collection_date'])
    except ValueError:
        first, second = None, None
    if not first or not second:
        reasons.append('date_unknown')
    elif first[1] >= second[0]:
        reasons.append('date_order_unestablished')
    if (not a['reference'] or a['reference'] != b['reference'] or
            a['reference_verification'] != 'md5' or b['reference_verification'] != 'md5'):
        reasons.append('reference_unverified')
    if (not a['alignment_assembly'] or a['alignment_assembly'] != b['alignment_assembly']):
        reasons.append('assembly_unverified')
    if not a['method_digest'] or a['method_digest'] != b['method_digest']:
        reasons.append('method_differs')
    # A missing row in a variant-only result is never an observed reference.
    # Compare only two exact supported alleles with usable depths, and explicitly
    # describe the difference as read fractions, not a change in disease risk.
    common = []
    if not reasons:
        before, after = _alleles(previous), _alleles(current)
        for key in sorted(before.keys() & after.keys()):
            old, new = before[key], after[key]
            low = max((previous.get('quality') or {}).get('minimum_usable_depth', 100),
                      (current.get('quality') or {}).get('minimum_usable_depth', 100))
            if min(old['depth'], new['depth']) >= low and min(old['forward_alt'], old['reverse_alt'],
                                                             new['forward_alt'], new['reverse_alt']) >= 3:
                common.append({'position': key[0], 'ref': key[1], 'alt': key[2],
                               'previous_fraction': old['fraction'], 'current_fraction': new['fraction'],
                               'previous_depth': old['depth'], 'current_depth': new['depth']})
        if not common:
            reasons.append('no_comparable_alleles')
    return {'previous_sample': a['id'], 'previous_date': a['collection_date'],
            'status': 'comparable' if not reasons else 'withheld', 'reasons': reasons,
            'read_fractions': common}


def history(saved: dict) -> list[dict]:
    """Expose compact sample groups with revisions and recorded comparison limits."""
    groups: dict[str, dict] = {}
    for row in [*(saved.get('history') or []), _snapshot(saved)]:
        info = passport(row)
        key = info['id'] or _revision(row)
        group = groups.setdefault(key, {'sample': info, 'revisions': []})
        revision = {'id': _revision(row), 'passport': info, 'quality': row.get('quality'),
                    'variant_count': len(row.get('variants') or [])}
        if revision['id'] not in {item['id'] for item in group['revisions']}:
            group['revisions'].append(revision)
        group['sample'] = info
    return list(groups.values())


def comparisons(saved: dict) -> list[dict]:
    # Use the last processing revision for each previous specimen only.
    prior = {}
    for row in saved.get('history') or []:
        key = _sample(row)['id'] or _revision(row)
        prior[key] = row
    return [comparison(row, saved) for row in prior.values()]


def biological_origin() -> dict:
    return {'status': 'unverified', 'limitations': ['numt_not_excluded', 'contamination_not_assessed',
              'no_independent_specimen_confirmation']}


def research_status() -> dict:
    return {'status': 'not_calculated', 'reasons': ['numt_not_excluded', 'contamination_not_assessed',
              'nuclear_depth_not_measured', 'no_validated_calibration']}


def evidence(row: dict, saved: dict) -> dict:
    from . import core
    book = core._read_knowledge('mitochondrial_context.json')
    exact = (row['position'], row['ref'], row['alt'])
    curated = []
    checked = (book.get('_meta') or {}).get('reviewed')
    for pathway in book.get('pathways', []):
        if exact in {(v['position'], v['ref'], v['alt']) for v in pathway['alleles']}:
            curated.append({'scope': 'exact_allele_association', 'gene': pathway['gene'],
                            'description': t('mt.system.meaning.' + pathway['key']), 'level': pathway['level'],
                            'sources': pathway['sources'], 'checked_on': checked,
                            'review_status': source_refresh_status(checked, date.today())})
    annotation = row.get('clinvar') or {}
    match = row.get('clinvar_state') or ('matched' if annotation else
              'not_recorded' if (saved.get('clinvar') or {}).get('status') == 'matched_locally' else 'unavailable')
    return {'reading': {'status': row['status'], 'depth': row['depth'],
                         'alternate_reads': row['forward_alt'] + row['reverse_alt'],
                         'forward': row['forward_alt'], 'reverse': row['reverse_alt'],
                         'fraction': row['fraction'], 'independent_lab_confirmation': False},
            'biological_origin': biological_origin(),
            'clinical': {'status': 'review_only' if annotation else 'not_established',
                         'classification_source': 'ClinVar' if annotation else None, 'match_status': match,
                         'classification_url': f"https://www.ncbi.nlm.nih.gov/clinvar/variation/{annotation['id']}/"
                         if str(annotation.get('id') or '').isdigit() else None,
                         'annotation_version': passport(saved)['annotation_version']},
            'curated_sources': curated}
