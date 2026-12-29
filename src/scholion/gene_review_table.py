"""A source-scoped review list over the shared genotype and laboratory readers."""
from __future__ import annotations

from datetime import date
import re

from . import container, core, genome
from .i18n import CATALOGUES, lang, t
from .scientific_review import source_refresh_status
from .variant_readings import permits_interpretation, same_genotype

TITLE = 'REVIEW'
CATALOGUE = 'gene_review_table.json'


def reference_rows() -> list[dict]:
    return core._read_knowledge(CATALOGUE).get('rows', [])


def reference_row(gene: str, rsid: str) -> dict | None:
    if not rsid:
        return None
    return next((row for row in reference_rows() if row['gene'] == gene.upper()
                 and rsid.lower() in (row['rsid'], *row.get('aliases', []))), None)


def review_notes(row: dict) -> dict:
    """Source-scoped context for an exact position, independent of any personal call."""
    measurements = row.get('measurement_context')
    option = row.get('discussion_option')
    if not (measurements or option):
        return {}
    checked_on = row['notes_checked_on']
    if option and (source_refresh_status(checked_on, date.today()) != 'current' or _review_status(row)[1]):
        option = None
    if not (measurements or option):
        return {}
    return {
        **({'measurements': core._localized(measurements, lang()),
            'measurement_sources': row.get('measurement_sources', [])} if measurements else {}),
        **({'option': {**option, 'text': core._localized(option['text'], lang())}}
           if option else {}),
        'checked_on': checked_on,
    }


def review_note_lines(notes: dict) -> list[str]:
    lines = []
    if notes.get('measurements'):
        lines += [t('gene_review.measurement_context'), notes['measurements'], *notes.get('measurement_sources', [])]
    option = notes.get('option')
    if option:
        lines += [t('gene_review.discuss_option'), option['text'],
                  t('gene_review.option_evidence.' + option['evidence']), *option['sources']]
    if lines:
        lines.append(t('gene_review.checked', date=notes['checked_on']))
    return lines


def _reading(rsid: str) -> dict:
    result = genome.lookup(rsid=rsid, allow_network=False)
    reading = result.get('result') or {}
    confidence = reading.get('confidence') or result.get('reason') or result.get('status')
    assumed = confidence in ('assumed_ref', 'assumed_ref_tabular')
    genotype = reading.get('genotype') if not assumed else None
    confirmed = bool(genotype and confidence in ('called', 'confirmed_ref')
                     and reading.get('assembly') in ('GRCh38', 'GRCh37')
                     and reading.get('depth') is not None
                     and not any(reading.get(flag) for flag in (
                         'conflict', 'imputed', 'low_depth', 'filtered', 'depth_unverified',
                         'strand_ambiguous', 'alleles_unverified', 'unverified_locus',
                         'needs_confirmation')))
    alleles = reading.get('alleles') or (list(genotype)
              if genotype and re.fullmatch(r'[ACGT]{2}', genotype) else [])
    literal = reading.get('interpretation_restriction') == 'literal_catalogue_only'
    comparable = confirmed and (permits_interpretation(reading) or literal)
    return {'genotype': genotype, 'alleles': alleles, 'comparable': comparable,
            'confidence': confidence, 'source': reading.get('source'), 'assembly': reading.get('assembly'),
            'depth': reading.get('depth'), 'gq': reading.get('genotype_quality'),
            'genotype_quality': reading.get('genotype_quality'), 'confirmed': confirmed,
            'detail': reading.get('note') or result.get('message'),
            **({'reading_record': reading['reading_record']}
               if confirmed and reading.get('reading_record') else {})}


def _review_status(spec: dict) -> tuple[str, bool]:
    from .variant_annotations import needs_source_review

    freshness = source_refresh_status(spec['checked_on'], date.today())
    return freshness, freshness != 'current' or needs_source_review(spec['gene'], spec['rsid'])


def _copies(spec: dict, reading: dict, review_required: bool) -> int | None:
    allele = spec.get('forward_allele')
    alleles = reading['alleles']
    if allele and reading['comparable'] and len(alleles) == 2 and not review_required:
        return alleles.count(allele)
    return None


def _study_allele(row: dict) -> str:
    return (core._localized(row['study_allele'], lang())
            .replace('in study notation', t('gene_review.study_frame'))
            .replace('transcript', t('gene_review.transcript')))


def _match(row: dict, reading: dict, copies: int | None, review_required: bool) -> str:
    if review_required:
        return t('gene_review.review')
    if not reading['confirmed']:
        return t('gene_review.unconfirmed')
    if row.get('study_genotypes') and reading['comparable'] and len(reading['alleles']) == 2:
        genotype = '/'.join(sorted(reading['alleles']))
        if genotype in row['study_genotypes']:
            return t('gene_review.study_group', genotype=genotype)
        return t('gene_review.outside_study_groups')
    if not row.get('forward_allele'):
        return t('gene_review.no_frame')
    if copies is None:
        return t('gene_review.unconfirmed')
    key = ('allele_absent', 'allele_one', 'allele_two')[copies]
    return t('gene_review.' + key, allele=row['forward_allele'])


def _study_fields(spec: dict, reading: dict) -> dict:
    _, review_required = _review_status(spec)
    return {'study_allele': _study_allele(spec),
            'study_match': _match(spec, reading, _copies(spec, reading, review_required), review_required),
            'study_level': spec['level'], 'study_sources': list(spec['sources']),
            'review_required': review_required}


def attach_system_positions(system: str, genetics: dict) -> None:
    """Add the study to matching panel cards and create cards for new positions."""
    positions = genetics.get('positions') or []
    existing = {(row['gene'], row['rsid']): row for row in positions}
    studies = {}
    for spec in reference_rows():
        identity = (spec['gene'], spec['rsid'])
        panel = existing.get(identity)
        if system not in spec['systems'] or panel is None:
            continue
        reading = _reading(spec['rsid'])
        displayed = (panel.get('genotype') or {}).get('genotype')
        if panel.get('read') is not True or not same_genotype(displayed, reading['genotype']):
            reading = {**reading, 'confirmed': False}
        studies[identity] = _study_fields(spec, reading)
    for row in [*positions, *(genetics.get('rows') or [])]:
        study = studies.get((row.get('gene'), row.get('rsid')))
        if study:
            row.update(study)
    genetics['reference_positions'] = system_positions(system, set(existing))


def system_positions(system: str, existing: set[tuple[str, str]]) -> list[dict]:
    """Source-scoped cards alongside the system's existing clinical panel."""
    from .panel_reference import genome_context
    from .genotype_reference import attach_reading_reference
    from .personal_meaning import reading_of

    rows = []
    for spec in reference_rows():
        gene, rsid = spec['gene'], spec['rsid']
        if system not in spec['systems'] or (gene, rsid) in existing:
            continue
        row = genome_context(gene, rsid)
        reading = _reading(rsid)
        summary = core._localized(spec['summary'], lang())
        context = {**row['reference_context'], 'variant_context': summary,
                   'variant_status': 'described', 'level': spec['level']}
        card = {**row, 'gene': gene, 'rsid': rsid, 'level': spec['level'], 'reference_context': context,
                     'unit': 'position', 'reading': {**reading, 'read': reading['confirmed'],
                         'note': reading['detail'] or (None if reading['confirmed'] else t('gene_review.no_reading'))},
                     'personal_meaning': {'scope': 'research_context', 'status': 'reference_only',
                         'level': spec['level'], 'summary': summary, 'sources': list(spec['sources'])},
                     **_study_fields(spec, reading), 'clinical_eligibility_upgrade': False}
        attach_reading_reference(card, reading_of(card))
        rows.append(card)
    return rows


def _selected(query: str) -> tuple[list[dict], list[str]]:
    normalized = re.sub(r'\bSOD\s+([123])\b', r'SOD\1', query.upper())
    keys = list(dict.fromkeys(re.findall(r'[A-Z0-9]+', normalized)))[:100]
    if query.strip() and not keys:
        return [], ['—']
    synonyms = {'BCMO1': 'BCO1'}
    keys = [synonyms.get(key, key) for key in keys]
    found: set[str] = set()
    selected = []
    for row in reference_rows():
        names = {row['gene'], row['rsid'].upper(), *(x.upper() for x in row.get('aliases', []))}
        match = names.intersection(keys)
        found.update(match)
        if not keys or match:
            selected.append(row)
    return selected, [key for key in keys if key not in found]


@core.memo_in_reading
def report(query: str = '') -> dict:
    from .engine.labs import analyze_labs
    from .panel_reference import gene_function_entry

    specs, unknown = _selected(query)
    keys = sorted({key for row in specs for key in row.get('markers', [])})
    personal = analyze_labs(keys).get('markers', []) if keys else []
    labs = {row['key']: {field: row.get(field) for field in
                        ('name', 'value', 'unit_display', 'date', 'censored', 'display_recency')}
            for row in personal}
    domains = {d['key']: t('radar.domain.' + d['key'])
               for d in core._read_knowledge('radar_domains.json').get('domains', [])}
    inheritance = core._read_knowledge('gencc_inheritance.json')
    rows = []
    for spec in specs:
        rsid, gene = spec['rsid'], spec['gene']
        function = gene_function_entry(gene)
        reading = _reading(rsid)
        freshness, review_required = _review_status(spec)
        copies = _copies(spec, reading, review_required)
        context = spec.get('clinical_context') or {}
        gene_disease = [entry for entry in (inheritance.get('genes', {}).get(gene) or {}).get('submissions', [])
                        if entry.get('disease_id') == context.get('gencc_disease_id')]
        public_spec = {key: value for key, value in spec.items() if key != 'discussion_option'}
        rows.append({**public_spec, 'summary': core._localized(spec['summary'], lang()),
                     'review_notes': review_notes(spec),
                     'system_labels': [domains.get(key, key) for key in spec['systems']],
                     'function': core._localized(function.get('description'), lang()),
                     'function_source': function.get('source'),
                     'reading': reading, 'copies': copies,
                     'labs': [labs[key] for key in spec.get('markers', []) if key in labs],
                     'gencc': gene_disease,
                     'gencc_snapshot': inheritance.get('_meta', {}).get('snapshot') if gene_disease else None,
                     'source_refresh': freshness, 'review_required': review_required,
                     'clinical_eligibility_upgrade': False})
    return {'kind': 'gene_review_table', 'schema': 1, 'container': container.named(),
            'rows': rows, 'unknown': unknown}


COLUMNS = ('systems', 'gene', 'variant', 'studied', 'reading', 'quality',
           'match', 'meaning', 'labs', 'evidence', 'sources', 'clinvar', 'gencc')


def grid(data: dict) -> dict:
    rows = []
    for row in data['rows']:
        rd = row['reading']
        status = rd['confidence'] or 'unknown'
        key = 'genome.' + status
        label = t(key) if key in CATALOGUES[lang()] else t('gene_review.unconfirmed')
        if status in ('assumed_ref', 'assumed_ref_tabular'):
            label = t('gene_review.missing_row')
        elif rd['source'] == 'bam' and rd['confirmed']:
            label = t('genome.bam_check.called')
        elif status == 'confirmed_ref':
            label = t('gene_review.explicit_reference')
        elif status == 'called':
            label = t('gene_review.vcf_call')
        read_quality = ' · '.join(str(item) for item in (
            label, rd['assembly'], (str(rd['depth']) + '×') if rd['depth'] is not None else None,
            ('GQ ' + str(rd['gq'])) if rd['gq'] is not None else None) if item)
        if not rd['confirmed'] and rd.get('genotype') and rd.get('detail'):
            read_quality += '\n' + rd['detail']
        match = _match(row, rd, row['copies'], row['review_required'])
        genotype = rd['genotype']
        if genotype and re.fullmatch(r'[ACGT]{2}', genotype):
            genotype = '/'.join(genotype)
        rsid = row['rsid']
        if row.get('aliases'):
            rsid += ' (' + ', '.join(row['aliases']) + ')'
        clinical = row.get('clinical_context') or {}
        condition = core._localized(clinical.get('condition_label'), lang())
        clinvar = ' · '.join([t('clinvar.sig.pathogenic'), condition, clinical['accession']]) if clinical else ''
        gencc = '\n'.join([condition, ' · '.join(
            t('gencc.class.' + entry['classification']) + ' (' + ', '.join(entry['submission_ids']) + ')'
            for entry in row['gencc']), t('gene_review.snapshot', date=row['gencc_snapshot'])]) if row['gencc'] else ''
        rows.append([
            ' · '.join(row['system_labels']), row['gene'], rsid,
            _study_allele(row),
            genotype or t('gene_review.no_reading'), read_quality,
            match, row['summary'],
            '\n'.join(f"{lab['name']}: {lab.get('censored') or ''}{lab['value']} "
                      f"{lab['unit_display'] or ''} · {lab['date']}" for lab in row['labs']),
            row['level'] + ' · ' + t('gene_review.' + row['kind']),
            '\n'.join([*row['sources'], t('gene_review.checked', date=row['checked_on'])]),
            clinvar, gencc,
        ])
    return {'headers': [t('gene_review.' + name) for name in COLUMNS], 'rows': rows,
            'selection': t('gene_review.selection'),
            'notice': t('gene_review.notice'), 'unknown': data['unknown']}


def render(data: dict) -> str:
    table = grid(data)
    lines = [table['selection'], table['notice']]
    for row, source_row in zip(table['rows'], data['rows']):
        lines += ['', ' · '.join(row[:3]), *(
            f"{table['headers'][i]}: {value}" for i, value in enumerate(row[3:], 3) if value)]
        lines += review_note_lines(source_row.get('review_notes') or {})
    if table['unknown']:
        lines += ['', t('gene_review.unknown') + ' ' + ', '.join(table['unknown'])]
    return '\n'.join(lines)
