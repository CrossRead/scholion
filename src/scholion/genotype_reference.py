"""Sequence genotype examples, never a normal range or a personal reading."""
from __future__ import annotations

from itertools import combinations_with_replacement
import re

from . import core
from .i18n import lang, t


def _frame(build, ref, alternatives, *, source=None, checked=None, source_label, verification):
    alleles = [ref, *alternatives]
    if (not alternatives or any(not isinstance(a, str) or not re.fullmatch(r'[ACGT]+', a) for a in alleles)
            or len(set(alleles)) != len(alleles)):
        return None
    rows = []
    for left, right in combinations_with_replacement(alleles, 2):
        kind = ('reference_homozygous' if left == right == ref else
                'alternative_homozygous' if left == right else 'heterozygous')
        rows.append({'genotype': left + '/' + right, 'kind': kind,
                     'label': t('genotype_reference.' + kind)})
    return {'assembly': build, 'reference': ref, 'alternatives': alternatives,
            'rows': rows, 'source': source, 'checked_on': checked,
            'source_label': source_label, 'verification': verification}


def _guide(position, frames):
    out = {'scope': 'sequence_reference_not_personal_reading', 'rsid': position,
           'title': t('genotype_reference.title'), 'frames': frames,
           'notice': t('genotype_reference.notice'), 'ploidy_notice': t('genotype_reference.ploidy'),
           'study_examples': [], 'study_sources': []}
    if re.fullmatch(r'rs\d+', position):
        out['record_url'] = 'https://www.ncbi.nlm.nih.gov/snp/' + position
    return out


def finding(row: dict, assembly: str | None, catalogue: dict | None = None) -> dict:
    """Explain the recorded variant frame, with or without a curated SNP entry.

    The complete verified source record takes precedence over a split row.
    A saved finding can still describe its reference pair when the original
    personal call cannot be checked. Neither case supplies an effect estimate.
    """
    if assembly not in ('GRCh38', 'GRCh37'):
        return {}
    context = row.get('personal_context') or {}
    source_reading = context.get('source_reading') or {}
    if context.get('allele_display_status') != 'verified':
        source_reading = {}
    ref = source_reading.get('reference') or row.get('ref')
    alternatives = source_reading.get('alternatives') or str(row.get('alt') or '').split(',')
    catalogue = catalogue or {}
    for frame in catalogue.get('frames', []):
        if (assembly in frame['assembly'].split(' / ') and frame['reference'] == ref
                and set(alternatives) <= set(frame['alternatives'])):
            return catalogue
    rsid = str(row.get('rsid') or '')
    position = rsid if re.fullmatch(r'rs\d+', rsid) else f"{row.get('chrom')}:{row.get('pos')}"
    frame = _frame(assembly, ref, alternatives,
                   source_label=t('genotype_reference.vcf' if source_reading else 'genotype_reference.finding'),
                   verification=t('genotype_reference.position', position=f"{row.get('chrom')}:{row.get('pos')}"))
    if not frame:
        return {}
    return _guide(position, [frame])


def from_reading(rsid: str, reading: dict) -> dict:
    """Use an explicitly resolved genomic allele frame outside the catalogue."""
    if (reading.get('source') not in ('vcf', 'bam') or reading.get('confidence') not in ('called', 'confirmed_ref')
            or reading.get('conflict') or reading.get('reading_contract_invalid')):
        return {}
    identity = reading.get('variant_identity') or {}
    build = identity.get('assembly')
    if build not in ('GRCh38', 'GRCh37') or not identity.get('chrom') or not identity.get('pos'):
        return {}
    alternatives = identity.get('alternatives') or str(identity.get('alt') or '').split(',')
    if not isinstance(alternatives, list):
        return {}
    frame = _frame(build, identity.get('ref'), alternatives,
                   source_label=t('genotype_reference.resolved_position'),
                   verification=t('genotype_reference.position', position=f"{identity['chrom']}:{identity['pos']}"))
    position = rsid if re.fullmatch(r'rs\d+', rsid or '') else f"{identity['chrom']}:{identity['pos']}"
    return _guide(position, [frame]) if frame else {}


def attach_reading_reference(row: dict, reading: dict) -> None:
    reference = row.get('reference_context') or {}
    if not reference.get('genotype_reference') and not row.get('genotype_reference'):
        guide = from_reading(row.get('rsid') or '', reading)
        if guide:
            row['reference_context'] = {**reference, 'genotype_reference': guide}



def attach_mapped_longevity_readings(rows: list[dict]) -> None:
    """Recheck retained catalogue coordinates against the selected original VCF.

    Old longevity reports sometimes saved only rsID and letters. A retained
    position map is a locator, not a personal genotype or a source of allele
    orientation. Only the exact original record and matching saved call may
    restore the sequence reference. No lookup, BAM analysis or file write.
    """
    import gzip
    import json
    from pathlib import Path
    from . import genome
    from .finding_context import _finding_key, _source_calls
    from .variant_readings import literal_genotype, literal_vcf_alleles, same_genotype

    wanted = {r['rsid'] for r in rows if re.fullmatch(r'rs\d+', str(r.get('rsid') or ''))
              and isinstance(r.get('genotype'), str)
              and not (r.get('reference_context') or {}).get('genotype_reference')}
    if not wanted:
        return
    connected = genome.vcf_path()
    if connected is None or not genome._index_usable(str(connected)):
        return
    source = Path(connected)
    prepared, mapping = source.parent / 'longevity_sites.vcf.gz', source.parent / 'longevity_rsmap.json'
    if not all(p.is_file() and core.patient_source_allowed('genome', p) for p in (prepared, mapping)):
        return
    assembly = genome.assembly_of(str(source))
    if assembly not in ('GRCh38', 'GRCh37') or genome.assembly_of(str(prepared)) != assembly:
        return
    source_names, prepared_names = genome.samples_of(str(source)), genome.samples_of(str(prepared))
    source_column, column = genome.sample_index(str(source)), genome.sample_index(str(prepared))
    if source_column is None or column is None or source_names[source_column] != prepared_names[column]:
        return
    prepared_stamp = genome._vcf_stamp(str(prepared))
    def map_stamp():
        stat = mapping.stat()
        return stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns
    try:
        mapping_before = map_stamp()
        positions = json.loads(mapping.read_text(encoding='utf-8'))
        if not isinstance(positions, dict):
            return
        coordinates: dict[str, list[str]] = {}
        for coord, rsid in positions.items():
            if isinstance(rsid, str) and rsid in wanted:
                coordinates.setdefault(rsid, []).append(coord)
        candidates: dict[str, list] = {}
        with gzip.open(prepared, 'rt', encoding='utf-8') as stream:
            for line in stream:
                if line.startswith('#'):
                    continue
                f = line.rstrip('\n').split('\t')
                if len(f) <= 9 + column or f[6] not in ('PASS', '.'):
                    continue
                coord = f[0] + ':' + f[1]
                rsid = positions.get(coord)
                if not isinstance(rsid, str) or coordinates.get(rsid) != [coord]:
                    continue
                sample = dict(zip(f[8].split(':'), f[9 + column].split(':')))
                called = literal_vcf_alleles(f[3], f[4], sample.get('GT', ''))
                if not called or any(len(a) != 1 for a in called) or len(f[3]) != 1:
                    continue
                for alt in set(called) - {f[3]}:
                    candidates.setdefault(rsid, []).append({
                        'rsid': rsid, 'chrom': f[0], 'pos': f[1], 'ref': f[3], 'alt': alt,
                        'saved_call': literal_genotype(called)})
        if genome._vcf_stamp(str(prepared)) != prepared_stamp or map_stamp() != mapping_before:
            return
        selected = [c for group in candidates.values() for c in group]
        calls = _source_calls(selected, source)
    except (OSError, ValueError, KeyError, IndexError, TypeError, EOFError):
        return
    matched = {}
    for rsid, group in candidates.items():
        witnesses = [(c, calls.get(_finding_key(c), {})) for c in group]
        candidate, original = witnesses[0]
        # Several called ALTs may refer to the same multiallelic record.
        # Conflicting or missing source calls cannot be resolved by order.
        if all(other == original and c['saved_call'] == candidate['saved_call'] for c, other in witnesses):
            matched[rsid] = candidate, original
    for row in rows:
        candidate, call = matched.get(str(row.get('rsid') or ''), ({}, {}))
        original = call.get('source_reading') or {}
        display = literal_genotype(call.get('alleles'))
        if (call.get('status') != 'verified' or not original
                or not same_genotype(display, row.get('genotype'))
                or not same_genotype(display, candidate.get('saved_call'))):
            continue
        reference = row.get('reference_context') or {}
        if reference.get('genotype_reference'):
            continue
        guide = finding({**candidate, 'personal_context': {'allele_display_status': 'verified',
                         'source_reading': original}}, assembly)
        if guide:
            row['reference_context'] = {**reference, 'genotype_reference': guide}
            row.update(display_genotype=display, raw_genotype=call.get('raw_genotype'),
                       assembly=assembly, chrom=candidate['chrom'], pos=candidate['pos'],
                       depth=original.get('depth'), genotype_quality=original.get('genotype_quality'),
                       reading_source=t('genotype_reference.mapped_vcf'))
            guide['frames'][0]['source_label'] = t('genotype_reference.mapped_vcf')



def describe(rsid: str, gene: str = '') -> dict:
    """Use retained allele frames only; opening a card performs no lookup."""
    from .genome import _literal_snp_identity, locus_alleles, locus_position
    from .knowledge_provenance import record

    if not re.fullmatch(r'rs\d+', rsid):
        return {}
    book = core.loci()
    collection = 'loci' if rsid in (book.get('loci') or {}) else 'review_loci'
    locus = (book.get(collection) or {}).get(rsid) or {}
    if not locus:
        return {}
    identity = locus.get('allele_identity') or {}
    frames = []
    for build in ('GRCh38', 'GRCh37'):
        frame = _literal_snp_identity(locus, build)
        if frame:
            ref, alternatives = frame['reference'], frame['alternatives']
            source, checked = frame['source'], frame['checked_on']
        elif identity.get('scope') == 'literal_genotype_only':
            continue  # A damaged verified passport cannot fall back to legacy fields.
        else:
            mapping = (locus.get('assembly_alleles') or {}).get(build) or {}
            mapped = (mapping.get('source') and mapping.get('position') == locus_position(locus, build)
                      and {mapping.get('ref'), mapping.get('alt')} == {locus.get('ref'), locus.get('alt')})
            if not mapped and (build != 'GRCh38' or not locus.get('pos')):
                continue  # Legacy GRCh37 coordinates do not verify allele orientation.
            positioned = locus_alleles(locus, build)
            ref, alt = positioned.get('ref'), positioned.get('alt')
            alternatives = positioned.get('reading_alternatives') or ([alt] if alt else [])
            source = mapping['source'] if mapped else locus.get('coordinate_source')
            checked = mapping.get('checked_on') if mapped else None
        if (ref not in ('A', 'C', 'G', 'T') or not alternatives
                or any(a not in ('A', 'C', 'G', 'T') or a == ref for a in alternatives)
                or len(set(alternatives)) != len(alternatives)):
            continue  # Indels, repeats and diplotypes need their own allele model.
        sequence_frame = _frame(build, ref, alternatives, source=source, checked=checked,
                                source_label=t('genotype_reference.catalogue'),
                                verification=t('science.source_checked', date=checked) if checked
                                else t('genotype_reference.check_unknown'))
        if sequence_frame:
            frames.append(sequence_frame)
    if not frames:
        return {}
    if len(frames) == 2 and all(frames[0][key] == frames[1][key]
                                 for key in ('reference', 'alternatives', 'source', 'checked_on')):
        frames[0]['assembly'] = 'GRCh38 / GRCh37'
        frames = frames[:1]
    out = _guide(rsid, frames)
    out['knowledge'] = record('loci.json', collection, rsid)
    # Reuse authored comparisons only while their source witnesses still match.
    # These are conditional reference quotations, not findings for this person.
    spec = (core._read_knowledge('research_interpretations.json').get('variants') or {}).get(gene + '|' + rsid) or {}
    witnesses = spec.get('source_records') or []
    from .variant_annotations import needs_source_review
    if (spec.get('allele_frame') == 'forward_genomic' and spec.get('sources') and witnesses
            and not needs_source_review(gene, rsid)
            and all(record(w['file'], *w['selector']).get('record_digest') == w['digest'] for w in witnesses)):
        supported = {''.join(sorted(r['genotype'].replace('/', ''))) for r in frames[0]['rows']}
        out['study_examples'] = [{'genotype': gt, 'summary': core._localized(summary, lang())}
                                 for gt, summary in (spec.get('genotypes') or {}).items()
                                 if gt in supported]
        out['study_sources'] = list(spec['sources'])
        out['study_notice'] = t('genotype_reference.hypothetical')
        out['study_limitations'] = core._localized(spec.get('limitations'), lang())
        out['study_limitations_scope'] = spec.get('limitations_scope')
        out['study_level'] = spec.get('level')
        out['study_checked_on'] = spec.get('checked_on')
    return out


def lines(guide: dict) -> list[str]:
    """The same reference examples remain available in CLI and agent reports."""
    if not guide:
        return []
    out = [guide['title'] + ' · ' + guide['rsid']]
    for frame in guide['frames']:
        out.append(frame['assembly'] + ': ' + '; '.join(r['genotype'] + ' — ' + r['label'] for r in frame['rows']))
        out.extend([frame['source_label'], frame['verification']])
        if frame['source']:
            out.append(frame['source'])
    if guide.get('record_url'):
        out.append(t('genotype_reference.record') + ' · ' + guide['record_url'])
    if guide['study_examples']:
        out.append(guide['study_notice'] + ' · Scholion ' + str(guide['study_level'] or '—'))
        out.extend(row['genotype'] + ': ' + row['summary'] for row in guide['study_examples'])
        out.extend([guide['study_limitations'], *guide['study_sources']])
    return [line for line in out if line]
