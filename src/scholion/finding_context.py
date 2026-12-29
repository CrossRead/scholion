"""Reading and inheritance context, kept separate from variant classification.

This layer neither diagnoses a person nor reclassifies a variant. It describes
what a saved call can mean under a sourced inheritance model. It runs before
pagination: a second recorded allele must not disappear behind a display limit.
"""
from __future__ import annotations

from functools import lru_cache
import re
import subprocess
from typing import Any

from . import core
from .i18n import CATALOGUES, lang, t
from .variant_readings import display_literal, literal_genotype, literal_vcf_alleles


def _reading(row: dict[str, Any], source_call: dict[str, Any] | None = None) -> dict[str, Any]:
    raw = str(row.get('genotype') or '')
    original = source_call or {}
    source_status = original.get('status')
    if source_status == 'verified':
        raw = original['raw_genotype']
    # A saved split row alone cannot identify a second non-reference allele.
    # Prefer the full, sample-specific source array whenever it was verified.
    called = (original.get('alleles') if source_status == 'verified' else
              literal_vcf_alleles(row.get('ref'), row.get('alt'), raw)
              if source_status not in ('unresolved', 'conflicting') and ',' not in str(row.get('alt') or '') else None)
    display = {'display_genotype': literal_genotype(called),
               'personal_alleles': called or [], 'raw_genotype': raw,
               'allele_display_status': 'verified' if source_status == 'verified' and called else
               'recorded' if called else 'unresolved' if raw or row.get('zygosity') else 'not_read'}
    if source_status == 'verified' and original.get('source_reading'):
        display['source_reading'] = {**original['source_reading'], 'source_label': t('genotype_reference.vcf')}
    saved = {'het': ('heterozygous', 1), 'hom': ('homozygous', 2),
             'hemi': ('haploid', 1)}.get(str(row.get('zygosity') or '')) if not raw else None
    if saved and source_status != 'conflicting' and ',' not in str(row.get('alt') or ''):
        return {**display, 'genotype': '', 'zygosity': saved[0],
                'zygosity_label': t('finding.zygosity.' + saved[0]),
                'allele_identity_supported': True, 'alternative_copies': saved[1],
                'phased_call': False, 'reading_source': 'recorded_zygosity'}
    parts = re.split(r'[/|]', raw)
    valid = len(parts) in (1, 2) and all(p.isdigit() for p in parts)
    alleles = [int(p) for p in parts] if valid else []
    if not alleles:
        state = 'unknown'
    elif not any(alleles):
        state = 'reference'
    elif len(alleles) == 1:
        state = 'haploid'
    elif alleles[0] == alleles[1]:
        state = 'homozygous'
    else:
        state = 'heterozygous'
    # A split multiallelic row can retain its old GT indices. Without an allele
    # mapping, 0/2 cannot establish carriage of the ALT printed beside it.
    identified = bool(alleles and set(alleles) <= {0, 1}
                      and ',' not in str(row.get('alt') or ''))
    copies = sum(a == 1 for a in alleles) if identified else None
    if source_status == 'conflicting':
        identified, copies = False, None
    if source_status == 'verified':
        identified = bool(called)
        copies = called.count(str(row.get('alt') or '').upper()) if called else None
        # The saved row can represent a split ALT. Its measured copy count is
        # still required to agree with the exact original call.
        recorded = str(row.get('genotype') or '')
        recorded_indices = re.split(r'[/|]', recorded)
        expected = sum(part == '1' for part in recorded_indices) if (
            recorded and all(part in ('0', '1') for part in recorded_indices)) else {
            'het': 1, 'hom': 2, 'hemi': 1}.get(str(row.get('zygosity') or ''))
        if expected is not None and copies != expected:
            identified, copies = False, None
            display.update(display_genotype='', personal_alleles=[], allele_display_status='unresolved')
            display.pop('source_reading', None)
    return {**display, 'genotype': str(row.get('genotype') or ''), 'zygosity': state,
            'zygosity_label': t('finding.zygosity.' + state),
            'allele_identity_supported': identified,
            'alternative_copies': copies,
            'phased_call': '|' in raw}


def _source_calls(rows: list[dict[str, Any]], personal_vcf) -> dict[tuple, dict[str, Any]]:
    """Fetch the original calls once per exact profile, source and table loci."""
    from . import genome
    path = str(personal_vcf)
    column = genome.sample_index(path)
    stamp = genome._vcf_stamp(path)
    if column is None or stamp is None:
        return {}
    keys = tuple(dict.fromkeys(_finding_key(row) for row in rows))
    try:
        return _source_calls_indexed(path, column, stamp, keys, str(core.profile_dir()))
    except (OSError, ValueError):
        return {}


@lru_cache(maxsize=8)
def _source_calls_indexed(path, column, stamp, keys, profile):
    """Match the selected sample's exact REF/ALT record, never a split index."""
    from . import genome
    from .linear import Unreadable
    rows = [dict(zip(('chrom', 'pos', 'ref', 'alt'), key)) for key in keys]
    wanted = {}
    contigs = {chrom: genome.contig_name(path, chrom) for chrom in {row['chrom'] for row in rows}}
    for row in rows:
        try:
            pos = int(row.get('pos'))
        except (TypeError, ValueError):
            continue
        chrom = contigs.get(row['chrom'])
        if chrom and pos > 0:
            wanted[(chrom, pos)] = []
    if not wanted:
        return {}
    if genome._have_bcftools() and genome._index_usable(path) and genome.engine_pin() != 'linear':
        coordinates = list(wanted)
        for start in range(0, len(coordinates), 128):
            batch = coordinates[start:start + 128]
            regions = ','.join(f'{chrom}:{pos}-{pos}' for chrom, pos in batch)
            try:
                result = subprocess.run(['bcftools', 'view', '-H', '-r', regions, path],
                                        capture_output=True, text=True, timeout=60)
            except (OSError, subprocess.SubprocessError) as error:
                raise OSError('Unable to read original finding genotypes') from error
            if result.returncode:
                raise OSError('Unable to read original finding genotypes')
            for line in result.stdout.splitlines():
                fields = line.split('\t')
                if len(fields) > 9 + column and fields[1].isdigit():
                    key = (fields[0], int(fields[1]))
                    if key in wanted:
                        wanted[key].append(fields)
    else:
        for chrom, pos in wanted:
            try:
                wanted[(chrom, pos)] = genome._query_region(path, chrom, pos)
            except (Unreadable, OSError, ValueError) as error:
                raise OSError('Unable to read original finding genotypes') from error
    if genome._vcf_stamp(path) != stamp:
        raise OSError('The original VCF changed during reading')
    output = {}
    for row in rows:
        key = _finding_key(row)
        try:
            pos = int(row.get('pos'))
        except (TypeError, ValueError):
            continue
        chrom = contigs.get(row['chrom'])
        candidates = set()
        ref, alt = str(row.get('ref') or '').upper(), str(row.get('alt') or '').upper()
        for fields in wanted.get((chrom, pos), []):
            if (len(fields) <= 9 + column or fields[0] != chrom or fields[1] != str(pos)
                    or fields[3].upper() != ref or alt not in fields[4].upper().split(',')
                    or fields[6] not in ('PASS', '.')):
                continue
            sample = dict(zip(fields[8].split(':'), fields[9 + column].split(':')))
            if sample.get('FT', 'PASS') not in ('PASS', '.'):
                continue
            raw = sample.get('GT', '')
            alleles = literal_vcf_alleles(fields[3], fields[4], raw)
            if alleles:
                dp, gq = sample.get('DP', ''), sample.get('GQ', '')
                candidates.add((raw, tuple(alleles), tuple(fields[4].upper().split(',')),
                                int(dp) if dp.isdigit() else None, int(gq) if gq.isdigit() else None))
        if len(candidates) == 1:
            raw, alleles, alternatives, depth, quality = next(iter(candidates))
            if alt in alleles:
                output[key] = {'status': 'verified', 'raw_genotype': raw, 'alleles': list(alleles),
                               'source_reading': {'reference': ref, 'alternatives': list(alternatives),
                                                  'depth': depth, 'genotype_quality': quality}}
                continue
        output[key] = {'status': 'conflicting' if candidates else 'unresolved'}
    return output


def _finding_key(row):
    return tuple(str(row.get(field) or '') for field in ('chrom', 'pos', 'ref', 'alt'))


def display_call(row: dict[str, Any]) -> str:
    """Patient-facing genotype for all text and structured finding surfaces."""
    context = row.get('personal_context') or {}
    if 'display_genotype' in context:
        return display_literal(context['display_genotype']) or t('finding.alleles_unresolved')
    raw = str(row.get('genotype') or '')
    return literal_genotype(literal_vcf_alleles(row.get('ref'), row.get('alt'), raw)) or (
        display_literal(raw) if re.fullmatch(r'[ACGT]{1,2}|[ACGT]+[/|][ACGT]+', raw) else t('finding.alleles_unresolved'))


def _normal(value: Any) -> str:
    return re.sub(r'[^a-z0-9]+', ' ', str(value or '').lower()).strip()


def _reference() -> dict[str, list[dict[str, Any]]]:
    by_gene: dict[str, list[dict[str, Any]]] = {
        gene.upper(): entry.get('submissions') or [] for gene, entry in
        (core._read_knowledge('gencc_inheritance.json').get('genes') or {}).items()}
    for panel in (core._read_knowledge('gencc_gene_disease.json').get('systems') or {}).values():
        for gene, entry in (panel.get('genes') or {}).items():
            if gene.upper() not in by_gene:
                by_gene[gene.upper()] = entry.get('submissions') or []
    for gene, entry in (core._read_knowledge('gencc_panel_assertions.json').get('genes') or {}).items():
        if gene.upper() not in by_gene:
            by_gene[gene.upper()] = entry.get('submissions') or []
    return by_gene


def _inheritance(row: dict[str, Any], book: dict[str, list[dict[str, Any]]],
                 catalogue: dict[str, Any] | None) -> dict[str, Any]:
    genes = [g.strip().upper() for g in str(row.get('gene') or '').split('|') if g.strip()]
    if len(genes) != 1:
        return {'modes': [], 'scope': 'unknown', 'assertions': []}
    gene = genes[0]
    if catalogue is not None:
        entry = (catalogue.get('genes') or {}).get(gene) or {}
        meta = catalogue.get('_meta') or {}
        mode = entry.get('inheritance')
        if entry.get('conditions'):
            matched = [c for c in entry['conditions'] if c['omim'] == row.get('scope_condition')]
            mode = row.get('inheritance') if len(matched) and row.get('report_rule') in ('any', 'biallelic', 'xlinked_multiallele') else None
            assertions = [{'disease': c.get('phenotype'), 'mode': c['inheritance'],
                           'source': meta.get('source')} for c in matched]
            return {'modes': [mode] if mode else [], 'scope': 'secondary_findings_panel',
                    'snapshot': meta.get('version'), 'assertions': assertions,
                    'source': meta.get('source')}
        return {'modes': [mode] if mode else [], 'scope': 'acmg_panel',
                'snapshot': meta.get('version'),
                'assertions': [{'disease': entry.get('phenotype'), 'mode': mode,
                                'source': meta.get('published')}],
                'source': 'https://pubmed.ncbi.nlm.nih.gov/40568962/'}
    assertions = book.get(gene) or []
    names = {_normal(x) for x in str(row.get('clndn') or '').split('|')}
    matched = [a for a in assertions if _normal(a.get('disease')) in names]
    selected = matched or assertions
    supported = [a for a in selected if a.get('classification') in
                 ('Definitive', 'Strong', 'Moderate')]
    # An unsupported or contradictory assertion remains visible, but cannot
    # supply an inheritance model for a personal summary.
    modes = sorted({str(a.get('moi_code') or 'unknown') for a in selected
                    if not str(a.get('classification') or '').startswith(
                        ('Disputed', 'Refuted', 'No Known'))})
    return {'modes': modes if supported else [], 'scope': 'condition' if matched else 'gene_reference',
            'source': 'https://thegencc.org/',
            'snapshot': core._read_knowledge('gencc_inheritance.json').get('_meta', {}).get('snapshot'),
            'assertions': [{'disease': a.get('disease'), 'disease_id': a.get('disease_id'),
                            'mode': a.get('moi_code'), 'classification': a.get('classification'),
                            'source': a.get('public_report') or 'https://thegencc.org/',
                            'date': a.get('curated_on'),
                            'submission_ids': a.get('submission_ids')} for a in selected]}


def attach(rows: list[dict[str, Any]], catalogue: dict[str, Any] | None = None, *, personal_vcf=None) -> dict[str, int]:
    """Add per-row context in place; return full-list counts, never diagnoses."""
    book = _reference() if catalogue is None else {}
    source_calls = _source_calls(rows, personal_vcf) if personal_vcf else {}
    def reading_for(row):
        return _reading(row, source_calls.get(_finding_key(row), {'status': 'unresolved'} if personal_vcf else None))
    pathogenic: dict[str, set[tuple[str, ...]]] = {}
    for row in rows:
        sig = str(row.get('clnsig') or '').lower()
        if 'pathogenic' not in sig or 'conflict' in sig or row.get('reportable') == 'filtered':
            continue
        if row.get('filter') not in (None, '', '.', 'PASS'):
            continue
        reading = reading_for(row)
        if not reading['alternative_copies']:
            continue
        for gene in str(row.get('gene') or '').split('|'):
            identity = (str(row.get('chrom') or '').lower().removeprefix('chr'),
                        *(str(row.get(k) or '') for k in ('pos', 'ref', 'alt')))
            pathogenic.setdefault(gene.upper(), set()).add(identity)
    counts: dict[str, int] = {}
    for row in rows:
        reading = reading_for(row)
        inheritance = _inheritance(row, book, catalogue)
        modes = inheritance['modes']
        sig = str(row.get('clnsig') or '').lower()
        state = 'classification_only'
        if 'pathogenic' in sig and 'conflict' not in sig:
            state = 'inheritance_unknown'
            if not reading['allele_identity_supported'] or reading['zygosity'] == 'reference':
                state = 'reading_unresolved'
            elif row.get('reportable') == 'filtered' or row.get('filter') not in (None, '', '.', 'PASS'):
                state = 'reading_unresolved'
            elif len(modes) > 1:
                state = 'inheritance_mixed'
            elif modes == ['AR']:
                if reading['zygosity'] == 'heterozygous':
                    state = ('phase_unresolved' if len(pathogenic.get(str(row.get('gene') or '').upper(), set())) > 1
                             else 'carrier_context')
                elif reading['zygosity'] == 'homozygous':
                    state = 'recessive_review'
                else:
                    state = 'reading_unresolved'
            elif modes in (['AD'], ['SD']):
                state = 'dominant_review'
            elif modes and modes[0] in ('XL', 'XLR', 'XLD', 'X-linked', 'X-linked recessive', 'X-linked dominant'):
                state = 'x_linked_review'
            elif modes and modes != ['Unknown']:
                state = 'inheritance_review'
        if row.get('reportable') in ('needs_phase', 'needs_variant_class'):
            state = 'phase_unresolved' if row['reportable'] == 'needs_phase' else 'variant_class_review'
        from .variant_annotations import needs_source_review
        if any(needs_source_review(gene, str(row.get('rsid') or ''))
               for gene in str(row.get('gene') or '').split('|') if gene):
            state = 'reference_review'
        labels = []
        for mode in modes:
            key = 'finding.mode.' + mode if mode in ('AR', 'AD', 'SD', 'XL', 'XLR', 'XLD') else 'gencc.moi.' + mode
            labels.append(t(key) if key in CATALOGUES[lang()] else t('finding.mode.unknown'))
        modes_label = ', '.join(labels) or t('finding.mode.unknown')
        category = ('pathogenic' if 'pathogenic' in sig and 'conflict' not in sig
                    else str(row.get('tier') or 'uncertain'))
        if category not in ('pathogenic', 'drug', 'risk', 'protective', 'association', 'uncertain'):
            category = 'uncertain'
        row['display_genotype'] = reading['display_genotype']
        row['raw_genotype'] = reading['raw_genotype']
        row['personal_alleles'] = reading['personal_alleles']
        row['personal_context'] = {**reading, 'inheritance': inheritance,
            'inheritance_label': modes_label, 'status': state,
            'label': t('finding.status.' + state), 'summary': t('finding.meaning.' + state),
            'inclusion_reason': t('finding.reason.acmg' if catalogue is not None else
                                  'finding.reason.' + category),
            'scope_note': t('finding.scope.' + inheritance['scope']),
            'limitations': t('finding.limitations'), 'diagnosis_established': False}
        counts[state] = counts.get(state, 0) + 1
    return counts


def lines(row: dict[str, Any]) -> list[str]:
    """The same facts for text surfaces; the web uses these structured fields."""
    context = row.get('personal_context') or {}
    if not context:
        return []
    from .genotype_reference import lines as reference_lines
    guide = reference_lines(row.get('genotype_reference') or {}) if not row.get('gene_contexts') else []
    quality = context.get('source_reading') or {}
    reading = []
    if quality.get('depth') is not None:
        reading.append(t('web.gene_card.depth', value=quality['depth']))
    if quality.get('genotype_quality') is not None:
        reading.append(t('genotype_reference.quality', value=quality['genotype_quality']))
    if context['status'] == 'classification_only':
        return [str(context.get('inclusion_reason') or ''),
                t('finding.reading_only', genotype=display_call(row),
                  zygosity=context['zygosity_label']), *reading, *guide]
    return [str(context.get('inclusion_reason') or ''), str(context['label']),
            t('finding.reading_line', genotype=display_call(row),
              zygosity=context['zygosity_label'], inheritance=context['inheritance_label']),
            str(context['summary']), str(context['scope_note']),
            t('finding.source', source=context['inheritance'].get('source') or '—',
              version=context['inheritance'].get('snapshot') or '—'),
            str(context['limitations']), *reading, *guide]
