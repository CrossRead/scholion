"""Condition-bound PVS1 evidence, independent of ClinVar classification.

The evaluator consumes versioned expert evidence. A predicted consequence alone
cannot establish LoF as a disease mechanism or the relevance of a transcript.
The initial registry is deliberately bounded to reviewed allele-condition pairs.
"""
from __future__ import annotations

from typing import Any
from . import core
from .i18n import t

BOOK = 'pvs1_evidence.json'
GRADES = {'very_strong': 'PVS1', 'strong': 'PVS1_Strong',
          'moderate': 'PVS1_Moderate', 'supporting': 'PVS1_Supporting'}


def _refusal(reason: str, **details: Any) -> dict[str, Any]:
    return {'status': 'not_applied', 'reason': reason, 'message': t('pvs1.' + reason),
            'scope': 'variant_condition_reference', **details}


def evidence_strength(facts: dict[str, Any]) -> tuple[str | None, str]:
    """Map reviewed molecular findings to a grade or an explicit refusal.

    The expert's versioned decision must corroborate the independently encoded
    branch. An unsupported branch is intentionally not extrapolated to new alleles.
    """
    if facts.get('gene_disease_validity') not in {'strong', 'definitive'}:
        return None, 'gene_disease_unconfirmed'
    if facts.get('disease_mechanism') != 'loss_of_function':
        return None, 'lof_unconfirmed'
    if facts.get('transcript_relevant') is not True or not facts.get('transcript'):
        return None, 'transcript_unconfirmed'
    if not facts.get('rule_source') or not facts.get('rule_version') or not facts.get('evidence_source'):
        return None, 'evidence_missing'
    if facts.get('exon_relevant') is not True:
        return None, 'exon_unconfirmed'
    consequence = facts.get('consequence')
    rescue = facts.get('rescue')
    if rescue == 'complete':
        return None, 'compensated'
    if rescue == 'unknown':
        return None, 'rescue_unresolved'
    if consequence == 'premature_stop' and facts.get('nmd') == 'predicted' and rescue == 'none':
        strength = 'very_strong'
    elif consequence == 'in_frame_exon_loss' and facts.get('critical_region') is True and rescue == 'none':
        strength = 'strong'
    elif consequence == 'rna_frameshift' and rescue == 'partial':
        strength = 'moderate'
    elif consequence in {'rna_frameshift', 'rna_in_frame'} and rescue == 'allele_fraction_unknown':
        strength = 'supporting'
    else:
        return None, 'molecular_effect_unresolved'
    if facts.get('expert_code') != GRADES[strength]:
        return None, 'expert_rule_conflict'
    return strength, 'reviewed'


def _allele(row: dict[str, Any], assembly: str | None) -> tuple | None:
    assembly = assembly or row.get('assembly')
    chrom = str(row.get('chrom') or '').removeprefix('chr').upper()
    ref, alt = str(row.get('ref') or '').upper(), str(row.get('alt') or '').upper()
    try:
        pos = int(row.get('pos') or 0)
    except (ValueError, TypeError):
        return None
    if assembly not in {'GRCh37', 'GRCh38'} or not chrom or pos < 1 or not ref or not alt or ref == alt:
        return None
    return assembly, chrom, pos, ref, alt


def evaluate(gene: str, row: dict[str, Any], assembly: str | None = None) -> dict[str, Any]:
    """Evaluate an exact REF/ALT and provide the expert's condition as scope.

    Never infer PVS1 from the fact that a variant is classified pathogenic, from
    a single rsID, or from a gene-level assertion for another condition.
    """
    key = _allele(row, assembly)
    if key is None:
        return _refusal('identity_unconfirmed')
    book = core._read_knowledge(BOOK)
    records = book.get('genes', {}).get(gene.upper(), [])
    if not records:
        return _refusal('gene_disease_unreviewed')
    matches = [entry for entry in records if any(
        tuple(allele) == key for allele in entry.get('alleles', []))]
    if not matches:
        return _refusal('allele_unreviewed')
    if len(matches) != 1:
        return _refusal('condition_unresolved')
    facts = matches[0]
    if row.get('transcript') and row['transcript'] != facts.get('transcript'):
        return _refusal('transcript_conflict')
    if row.get('condition_id') and row['condition_id'] != facts.get('condition_id'):
        return _refusal('condition_unresolved')
    # The report may contain aggregate ClinVar condition names. The scope is
    # the explicitly reviewed condition below; it never reclassifies that row.
    metadata = {key: facts.get(key) for key in ('condition_id', 'transcript', 'hgvs',
        'consequence', 'nmd', 'exon_relevant', 'critical_region', 'rescue', 'gene_disease_validity',
        'disease_mechanism', 'rule_source', 'rule_version', 'evidence_source', 'evidence_version',
        'identity_source', 'checked_on', 'patient_summary')}
    metadata.update(condition=facts.get('condition_label'), explanation=facts.get('description'))
    from datetime import date
    from .scientific_review import source_refresh_status
    metadata["refresh_status"] = source_refresh_status(facts.get("checked_on"), date.today())
    from .knowledge_provenance import record
    metadata['knowledge'] = record(BOOK, 'genes', gene.upper())
    strength, reason = evidence_strength(facts)
    if strength is None:
        return _refusal(reason, **metadata)
    return {'status': 'applied', 'criterion': GRADES[strength], 'strength': strength,
            'reason': reason, 'message': t('pvs1.applied', criterion=GRADES[strength]),
            'scope': 'variant_condition_reference', **metadata}


def catalogue_reference(gene: str, rsid: str) -> dict[str, Any]:
    """Resolve a catalogue position to the same exact allele boundary as findings.

    Only supported genes need a coordinate lookup. An rsID is never a sufficient
    identity: the resolved assembly, position, REF and ALT must match the registry.
    """
    if not rsid:
        return _refusal('identity_unconfirmed')
    if gene.upper() not in core._read_knowledge(BOOK).get('genes', {}):
        return _refusal('gene_disease_unreviewed')
    from . import genome
    locus = genome.locus(rsid) or genome.resolve_rsid(rsid, allow_network=False) or {}
    if str(locus.get('gene') or '').upper() != gene.upper():
        return _refusal('identity_unconfirmed')
    for assembly in ('GRCh38', 'GRCh37'):
        position = genome.locus_position(locus, assembly)
        if position is not None:
            alleles = genome.locus_alleles(locus, assembly)
            evidence = evaluate(gene, {'chrom': locus.get('chrom'), 'pos': position,
                                       'ref': alleles.get('ref'), 'alt': alleles.get('alt')}, assembly)
            if evidence.get('condition_id'):
                return evidence
    return _refusal('allele_unreviewed')


def lines(value: dict[str, Any]) -> list[str]:
    if not value:
        return []
    result = [str(value['message'])]
    if value.get('condition'):
        result.append(' · '.join(str(value.get(key) or '—') for key in ('condition', 'condition_id', 'transcript', 'hgvs')))
    if value.get("refresh_status") in ("due", "date_unknown"):
        result.append(t("science.source_" + value["refresh_status"]))
        result.append(t("science.source_refresh_steps"))
    for key in ('patient_summary', 'explanation', 'rule_source', 'evidence_source', 'identity_source'):
        if value.get(key):
            result.append(str(value[key]))
    return result
