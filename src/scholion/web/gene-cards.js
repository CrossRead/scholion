/* One presentation of an existing gene/variant result. No clinical inference. */
(function (root) {
  'use strict';
  const object = value => value && typeof value === 'object' && !Array.isArray(value) ? value : {};
  const text = value => typeof value === 'string' || typeof value === 'number' ? String(value) : '';
  const list = value => Array.isArray(value) ? value : [];
  const unique = values => [...new Set(values.filter(Boolean))];
  const canonical = value => Array.isArray(value) ? value.map(canonical)
    : value && typeof value === 'object' ? Object.fromEntries(Object.keys(value).sort().map(k => [k, canonical(value[k])])) : value;
  const normal = value => text(value).trim().replace(/\s+/g, ' ').toLowerCase();
  const numericCall = value => /^(?:[0-9]+|\.)(?:[/|](?:[0-9]+|\.))?$/.test(text(value));
  const literalCall = value => {
    const call = text(value);
    if (!call || numericCall(call)) return '';
    if (/^[ACGT][/|][ACGT]$/i.test(call)) return call.replace(/[/|]/g,'').toUpperCase();
    return /^[ACGT]{1,2}$/i.test(call) ? call.toUpperCase() : call;
  };
  const literalAlleles = value => list(value).length && list(value).every(allele=>/^[ACGT]+$/i.test(allele))
    ? list(value).map(allele=>allele.toUpperCase()).join(list(value).every(allele=>allele.length===1)?'':'/') : '';
  const findingCall = hit => {
    const context = object(hit.personal_context);
    return context.allele_display_status ? literalCall(context.display_genotype)
      : literalCall(context.display_genotype || hit.display_genotype || context.genotype || hit.genotype);
  };

  function cardCaveat(value, t) {
    const finding = t('finding.limitations');
    const specific = t('web.gene_card.finding_reading_limit');
    return text(value)
      .replace(finding, specific === 'web.gene_card.finding_reading_limit' ? '' : specific)
      .replace(t('interpretation.notice'), '')
      .replace(t('web.gene_card.literature_caution'), '')
      .replace(t('web.gene_card.diagnosis_caution'), '')
      .replace(t('web.gene_card.gout_caution'), '')
      .trim();
  }

  const geneName = row => text(row.gene || object(row.locus).gene || object(row.reference_context).canonical_symbol);
  function geneLink(gene, references, escape) {
    const plain = `<strong>${escape(gene)}</strong>`;
    const symbols = unique(references.map(r => text(r.canonical_symbol).trim().toUpperCase()));
    const symbol = symbols[0] || gene;
    if (symbols.length > 1 || references.some(r => r.gene_source_scope === 'genomic_annotation' || r.scope === 'catalogue_gene_set')
        || !/^[a-z0-9]+(?:-[a-z0-9]+)*$/i.test(symbol)) return plain;
    const sources = unique(references.map(r => text(r.gene_source).trim().replace(/\/$/, '')));
    const ncbi = sources.filter(source => /^https:\/\/www\.ncbi\.nlm\.nih\.gov\/gene\/[1-9]\d*$/.test(source));
    const hgnc = sources.filter(source => /^https:\/\/(?:www|hgnc)\.genenames\.org\/data\/gene-symbol-report\/#!\/hgnc_id\/HGNC:[1-9]\d*$/.test(source));
    const direct = ncbi.length > 1 || hgnc.length > 1 ? '' : ncbi[0] || hgnc[0];
    const url = direct || 'https://www.ncbi.nlm.nih.gov/gene/?term='
      + encodeURIComponent(symbol + '[PREF] AND 9606[taxid]');
    return `<a href="${escape(url)}" target="_blank" rel="noopener noreferrer">${escape(gene)}</a>`;
  }
  const geneFunction = row => {
    const reference = object(row.reference_context);
    return reference.function_status === 'not_curated' ? '' : text(reference.gene_role || reference.gene_function || row.function);
  };

  function readingObservations(rows) {
    return list(rows).flatMap(row => [{source:text(object(row.source).file || row.evidence_file),
      genotype:text(row.genotype), depth:object(row.quality).depth ?? row.depth, date:text(row.date),
      selected:object(row.source).record_digest},
      ...readingObservations(row.underlying_observations)]);
  }

  function groupAssertions(assertions) {
    const groups = new Map();
    for (const assertion of assertions) {
      // Only equivalent claims share a heading. Different sources, dates and IDs
      // remain witnesses; neither a majority nor a preferred inheritance is inferred.
      const key = JSON.stringify([assertion.gene_symbol || assertion.gene,
        assertion.disease_id || normal(assertion.disease || assertion.disease_label),
        assertion.moi_code || assertion.moi || normal(assertion.moi_label),
        assertion.classification || normal(assertion.classification_label)]);
      if (!groups.has(key)) groups.set(key, {claim:assertion, witnesses:[], seen:new Set()});
      const group = groups.get(key), identity = JSON.stringify(canonical(assertion));
      if (!group.seen.has(identity)) { group.seen.add(identity); group.witnesses.push(assertion); }
    }
    return [...groups.values()].map(({claim, witnesses}) => ({claim, witnesses}));
  }

  /**
   * Normalize the existing API shapes into the card's view model. This is the
   * only place that selects between reading/result/genotype representations.
   * Scientific conclusions, coverage and carriership remain supplied facts.
   * See docs/GENE-CARD.md for the input, model and extension contracts.
   */
  function project(input, options = {}) {
    const p = input || {}, context = object(p.personal_context), reference = object(p.reference_context);
    const sourceReading = context.allele_display_status === 'verified' ? object(context.source_reading) : {};
    const reading = Object.keys(object(p.reading)).length ? p.reading
      : Object.keys(object(p.result)).length ? p.result : object(p.genotype);
    const rawRecord = reading.reading_record ?? p.reading_record;
    const record = object(rawRecord);
    const resolved = record.schema === 1;
    const projection = reading.reading_record ? reading : p;
    const observation = record.selected_observation == null ? null
      : list(record.observations).find(row => row && object(row.source).record_digest === record.selected_observation);
    const invalidRecord = rawRecord != null && (!resolved || (record.selected_observation != null && !observation));
    const selected = observation ? {...observation, ...object(observation.quality),
      confidence:record.selected === 'recorded' ? 'reported' : observation.confidence,
      source:object(observation.source).file} : projection;
    const conflict = !!(reading.conflict || p.conflict || record.conflict);
    const projectionDisagrees = !!observation && [projection, p].some(value =>
      (typeof value.genotype === 'string' && value.genotype !== observation.genotype &&
       !(value.genotype === observation.raw_genotype && literalCall(value.display_genotype || context.display_genotype) === literalCall(observation.genotype)) &&
       (!literalCall(value.genotype) || literalCall(value.genotype) !== literalCall(observation.genotype)))
      || (value.depth != null && value.depth !== object(observation.quality).depth)
      || (value.read === false && !!observation.genotype));
    const readingBlocked = invalidRecord || projectionDisagrees;
    const interpretationBlocked = conflict || readingBlocked || reading.interpretation_applicable === false
      || p.interpretation_applicable === false || record.interpretation_applicable === false;
    const compound = !!(options.compound || p.epsilon || p.diplotype || p.rs429358 || p.rs7412);
    const identifier = /^(?:rs\.|\.|—)$/.test(text(p.rsid)) ? '' : text(p.rsid);
    const position = text(identifier || p.hgvs || (p.chrom && p.pos ? p.chrom + ':' + p.pos : ''));
    const isVariant = !!(position || Object.keys(context).length || compound);
    // System gene summaries carry their coverage and ClinVar state directly.
    // The disease-class screen supplies the same fields via its option.
    const screen = options.geneScreen || (p.unit === 'gene' && p.origin === 'base'
      ? {read:p.read_state === 'file_only' ? false : p.read, why:p.read_why,
        scanStatus:p.scan_status === 'ok' ? p.clinvar?.status : p.scan_status,
        findings:p.findings, coverage:p.coverage, hits:p.variant_records} : null);
    const confidence = resolved ? selected.confidence : reading.confidence || p.confidence;
    const identity = object(observation?.identity);
    const chrom = identity.chrom || p.chrom, pos = identity.pos ?? reading.read_pos ?? p.pos;
    const assembly = identity.assembly || reading.assembly || p.assembly;
    const unavailable = options.referenceOnly === true || invalidRecord || confidence === 'assumed_ref'
      || (observation ? !observation.genotype
        : p.status === 'no_genome' || p.read === false || reading.read === false || p.presumed === true);
    const suppliedGenotype = unavailable || !isVariant ? '' : resolved && !compound ? text(selected.genotype)
      : !compound && context.allele_display_status ? text(context.display_genotype)
      : text(context.display_genotype || p.display_genotype || reading.display_genotype || literalAlleles(p.personal_alleles || reading.personal_alleles) || p.epsilon || p.diplotype
        || (typeof p.genotype === 'string' ? p.genotype : '') || reading.genotype || context.genotype);
    const rawCall = unavailable || !isVariant ? '' : resolved && !compound ? text(selected.raw_genotype || (numericCall(selected.genotype) ? selected.genotype : ''))
      : text(reading.raw_genotype || context.raw_genotype || p.raw_genotype || (numericCall(p.genotype) ? p.genotype : '') || (numericCall(suppliedGenotype) ? suppliedGenotype : ''));
    let genotype = literalCall(suppliedGenotype);
    const allelesUnresolved = !unavailable && !genotype && (!!rawCall || context.allele_display_status === 'unresolved');
    const state = text(p.state || reading.state || p.zygosity);
    let zygosity = resolved ? '' : text(context.zygosity);
    if (!zygosity && !resolved) zygosity = ({het:'heterozygous',hom:'homozygous',hemi:'haploid',absent:'reference'})[state] || '';
    // Technical zygosity may be read from an explicit call, never from absence.
    if (!zygosity && (genotype || rawCall) && !compound) {
      const knownCall = genotype || rawCall;
      const parts = /[/|]/.test(knownCall) ? knownCall.split(/[/|]/) : /^[ACGT]{1,2}$/i.test(knownCall) ? knownCall.split('') : [];
      if (parts.length && parts.every(x => /^(?:\d+|[ACGT])$/i.test(x))) {
        zygosity = parts.length === 1 ? 'haploid' : parts.length === 2
          ? (parts[0] === parts[1] ? 'homozygous' : 'heterozygous') : '';
      }
    }
    if (unavailable || !isVariant) zygosity = '';
    if (compound) zygosity = '';
    let copies = context.allele_identity_supported === false ? null : context.alternative_copies;
    if (copies == null && context.allele_identity_supported !== false && p.read === true) {
      copies = ({het:1,hom:2,hemi:1,absent:0})[state];
    }
    if (p.copies != null && copies == null && context.allele_identity_supported !== false && !unavailable) copies = p.copies;
    if (unavailable || !isVariant || compound || interpretationBlocked) copies = null;
    const interpretation = object(p.interpretation);
    const research = object(p.personal_meaning);
    const researchUsable = research.scope === "research_context" || (!readingBlocked && !conflict && !unavailable
      && !!genotype && research.reading_binding?.status === "verified" && literalCall(research.reading_binding.genotype) === genotype);
    const researchSummary = researchUsable ? text(research.summary) : "";
    const science = list(reference.scientific_review).find(row => row.scope === 'variant' && row.status !== 'review_stale');
    const study = list(reference.scientific_review).find(row => row.scope === 'study_membership');
    const scientificSummary = text(science?.patient_summary || study?.patient_summary);
    const referenceSummary = !reference.variant_status || reference.variant_status === 'described' ? text(reference.variant_context) : '';
    const suppliedSummary = [interpretation.summary,p.summary,p.text,p.note,p.label,options.fallback].map(text).find(Boolean) || '';
    const summary = researchSummary || scientificSummary || (interpretationBlocked || unavailable ? referenceSummary : suppliedSummary || referenceSummary);
    const catalogueObservation = researchUsable && research.scope === 'catalogue_allele_observation'
      && research.clinical_eligibility_upgrade === false;
    if (catalogueObservation && research.ploidy === 1 && genotype) {
      genotype = genotype[0];
      zygosity = 'haploid';
    }
    const personalReading = !!genotype && !unavailable && (!interpretationBlocked || catalogueObservation);
    const personalSummary = personalReading && (researchSummary ? research.scope !== 'research_context'
      : !scientificSummary && summary !== referenceSummary && !!summary
        && (summary === text(interpretation.summary) || (p.read === true && summary === text(p.text))));
    const selectedInterpretation = !interpretationBlocked && !unavailable
      && summary && summary === text(interpretation.summary);
    const comparisons = [text((researchSummary && research.comparator)
      || (selectedInterpretation && interpretation.study_effect)), text(options.comparisonText),
      interpretationBlocked || unavailable ? '' : text(options.personalComparisonText)];
    const mechanism = text((researchSummary && research.mechanism)
      || (selectedInterpretation && interpretation.mechanism));
    const scientificLimit = science?.status === 'allele_identity_unresolved' && !scientificSummary
      ? text(science.limitations) : '';
    const hasVariantGrade = isVariant && reference.variant_status !== 'not_supplied';
    const level = hasVariantGrade ? text((researchSummary && research.level) || interpretation.level || p.level || reference.level) : '';
    const status = readingBlocked ? '' : text(context.status);
    // `carrier` on catalogue rows means a named allele, not clinical carriage.
    const statusLabel = status && status !== 'classification_only' ? text(context.label) : '';
    const assertions = list(reference.gencc_assertions).length ? reference.gencc_assertions
      : list(p.assertions).length ? p.assertions : list(p.gencc);
    const modes = unique([text(context.inheritance_label), ...(!Object.keys(context).length
      ? [text(p.inheritance), text(p.moi), ...list(p.moi_codes)] : [])]);
    const readingNote = reading.note || (resolved ? projection.note : '') || (reading.read === true && genotype ? '' : reading.message);
    const quality = unique([text(readingNote), text(p.depth_note), text(p.read_why_text),
      text(p.reading_note), text(p.allele_note), text(p.file_says_text), text(p.read_why_text ? '' : p.read_why), text(p.verdict_label)]);
    const qualityReading = resolved || !Object.keys(reading).length ? selected : reading;
    const flags = {...object(qualityReading.quality), ...qualityReading};
    const qualityKeys = unique(Object.entries({low_depth:'genlab.quality.low_depth',
      filtered:'genlab.quality.filtered', imputed:'genlab.quality.imputed',
      unverified_locus:'genlab.quality.locus', needs_confirmation:'genlab.quality.confirmation',
      strand_ambiguous:'genlab.quality.confirmation', depth_unverified:'genome.depth_unverified'})
      .filter(([key]) => (resolved || key === 'low_depth') && flags[key] === true).map(([,key]) => key));
    return {gene:geneName(p), membership:object(p.system_membership), position, compound, genotype, rawCall, allelesUnresolved, zygosity, copies,
      geneScreen:!isVariant && screen ? object(screen) : null,
      geneRegion:!isVariant && options.geneRegion ? object(options.geneRegion) : null,
      unavailable, isVariant, referenceOnly:options.referenceOnly === true,
      level, status, statusLabel, functionText:geneFunction(p),
      summary, personalSummary, personalReading, comparisons, mechanism, research:researchSummary ? research : {}, scientificLimit, interpretationSummary:text(interpretation.summary), physicalGene:text(science?.physical_gene),
      contextTexts:interpretationBlocked || unavailable ? [] : list(options.contextTexts).map(text),
      limitationTexts:list(options.limitationTexts).map(text),
      assessment:text(options.assessment), assessmentKind:text(options.assessmentKind),
      inclusionReason:text(context.inclusion_reason), personalMeaning:interpretationBlocked || unavailable ? '' : text(context.summary),
      clinvarPhenotype:object(p.clinvar_phenotype),
      classification:text(p.clnsig || p.classification || (typeof p.clinvar === 'string' ? p.clinvar : (object(p.clinvar).classification || object(p.clinvar).clinical_significance))),
      condition:text(p.disease || p.phenotype || p.clndn || reference.disease_context?.name),
      assertions, modes, quality, qualityKeys, depth:invalidRecord ? null : resolved ? selected.depth : Object.keys(sourceReading).length ? sourceReading.depth : reading.depth ?? p.depth,
      genotypeQuality:resolved ? selected.genotype_quality : Object.keys(sourceReading).length ? sourceReading.genotype_quality : reading.genotype_quality ?? p.genotype_quality,
      source:invalidRecord ? '' : resolved ? text(selected.from_profile || object(selected.source_identity).file || selected.source)
        : Object.keys(sourceReading).length ? text(sourceReading.source_label) : text(reading.source || p.reading_source),
      conflict, readingBlocked, interpretationBlocked, observations:readingObservations(resolved ? record.observations : []),
      otherObservations:!resolved && !unavailable ? list(reading.observations).map(row=>literalCall(row.genotype)).filter(Boolean) : [],
      selectedObservation:record.selected_observation,
      noEffectSource:isVariant && reference.variant_status === 'not_curated',
      readingFailure:!genotype ? text(reading.note || reading.message || p.message) : '',
      compoundReadings:compound?list(options.compoundReadings):[], compoundLabel:text(options.compoundLabel),
      referencePresumed:confidence === 'assumed_ref' && (reading.reference_presumed || p.presumed === true),
      fromBam:reading.source === 'bam' || p.source === 'bam',
      confidence, review:text(p.review_confidence || p.review), reviewCode:text(p.review),
      coordinate:chrom && pos ? [text(assembly), text(chrom) + ':' + text(pos)].filter(Boolean).join(' ') : '',
      protein:text(p.protein || p.star), readingMessage:text(p.reading_label),
      genotypeReference:isVariant && !compound && options.assessmentKind !== 'mitochondrial' ? object(list(reference.genotype_reference?.frames).length ? reference.genotype_reference : p.genotype_reference) : {},
      variantKnowledge:object(reference.variant_knowledge),
      inheritance:object(context.inheritance), context, reference, annotation:object(reference.catalogue_annotation),
      study:{allele:text(p.study_allele),match:text(p.study_match),level:text(p.study_level),sources:list(p.study_sources)},
      levelShort:p.level_short, stars:p.stars, snapshot:p.clinvar_version || p.snapshot,
      calledDiplotype:!!p.diplotype};
  }

  function readingLabel(row, t) {
    const model = project(row);
    return model.genotype || (model.allelesUnresolved ? t('finding.alleles_unresolved') : '');
  }

  function renderReviewNotes(notes, options) {
    const {escape:e, t} = options;
    const {measurements, measurement_sources:measurementSources, option, checked_on:checked} = object(notes);
    if (!measurements && !option) return '';
    const sources = urls => list(urls).filter(url => /^https:\/\/[^\s]+$/.test(url))
      .map(url => `<a class="cr-source" href="${e(url)}" target="_blank" rel="noopener noreferrer">${e(url)}</a>`).join(' · ');
    return `<div data-gene-review-notes>
      ${measurements ? `<b>${e(t('gene_review.measurement_context'))}</b><p>${e(measurements)}</p>${list(measurementSources).length ? `<p>${sources(measurementSources)}</p>` : ''}` : ''}
      ${option ? `<b>${e(t('gene_review.discuss_option'))}</b><p>${e(option.text)}</p><p class="cr-caption">${e(t('gene_review.option_evidence.'+option.evidence))}</p><p>${sources(option.sources)}</p>` : ''}
      ${checked ? `<p class="cr-caption">${e(t('gene_review.checked',{date:checked}))}</p>` : ''}
      </div>`;
  }

  function renderKnowledge(value, options) {
    const data=object(value), e=options.escape, t=options.t;
    if(!data.gene_id&&!list(data.models).length&&!list(data.records).length)return '';
    const p=(v,cls='')=>v?`<p${cls?` class="${cls}"`:''}>${e(v)}</p>`:'';
    const field=(key,v)=>v?`<p><b>${e(t('variant_knowledge.'+key))}:</b> ${e(v)}</p>`:'';
    const level=m=>Array.isArray(m.level)?m.level.join(' / '):text(m.level);
    const link=url=>/^https:\/\/[^\s]+$/.test(url||'')?`<a class="cr-source" href="${e(url)}" target="_blank" rel="noopener noreferrer">${e(url)}</a>`:'';
    const sourceLinks=sources=>list(sources).map(s=>{
      const label=typeof s==='string'?s:s.title||s.url||s.source||s.pmid||'';
      const url=typeof s==='string'?s:s.url||'';
      return p(label)+link(url);
    }).join('');
    const info=object(data.gene_information), identity=object(info.identity), observations=list(info.observations);
    const sourceObservation=f=>`<div data-gene-observation="${e(f.kind)}"><p lang="en">${e(f.text)}</p>${f.shared_protein?p(t('variant_knowledge.shared_protein'),'gene-knowledge-review'):''}${p([f.provider,f.record,f.release,f.compared_on].filter(Boolean).join(' · '),'cr-caption')}${f.freshness==='due'||f.freshness==='date_unknown'?p(t('variant_knowledge.refresh_'+f.freshness),'cr-caption'):''}${link(f.url)} ${list(f.publications).map(link).join(' · ')}</div>`;
    const firstFunction=observations.find(f=>f.kind==='FUNCTION');
    const geneInfo=info.gene_id?`<section class="gene-information" data-gene-information><h4>${e(t('gene_information.title'))}</h4>${p([identity.name,identity.locus_type,identity.location].filter(Boolean).join(' · '),'cr-caption')}${firstFunction?sourceObservation(firstFunction):p(t('gene_information.missing_function'),'gene-knowledge-review')}
      <details><summary>${e(t('gene_information.more'))}</summary>${p(t('gene_information.original'),'cr-caption')}${observations.filter(f=>f!==firstFunction).map(f=>`<h5>${e(t('gene_information.kind.'+f.kind))}</h5>${sourceObservation(f)}`).join('')}</details>
      <details><summary>${e(t('gene_information.clinical'))} · ${list(info.clinical_assertions).length}</summary>${p(t('gene_information.clinical_scope'),'cr-caption')}${list(info.clinical_assertions).length?`<div class="gene-knowledge-table" tabindex="0"><table class="cr-table cr-table--compact"><thead><tr><th>${e(t('gene_information.disease'))}</th><th>${e(t('gene_information.inheritance'))}</th><th>${e(t('gene_information.validity'))}</th></tr></thead><tbody>${info.clinical_assertions.map(r=>`<tr><td>${e(r.disease)}${p(r.disease_id,'cr-caption')}</td><td>${e(r.inheritance||'—')}</td><td>${e(r.validity||'—')}${p([r.submitter,r.submission,r.submitted_on].filter(Boolean).join(' · '),'cr-caption')}${r.pmids?p('PMID: '+r.pmids,'cr-caption'):''}${link(r.url)}</td></tr>`).join('')}</tbody></table></div>`:p(t('gene_information.no_clinical'))}${p([info.clinical_source?.provider,info.clinical_source?.compared_on].filter(Boolean).join(' · '),'cr-caption')}${link(info.clinical_source?.url)}</details></section>`:'';
    const functions=geneInfo||list(data.functions).map(f=>`<details><summary>${e(t('reference_updates.function'))} · ${e(f.provider)}</summary>${p(f.text)}${p(f.compared_on,'cr-caption')}${link(f.url)}</details>`).join('');
    const checks=list(data.source_checks).map(c=>`<p class="cr-caption">${e([c.provider,c.scope_label||c.scope,c.status_label||c.status,c.compared_on||'—'].join(' · '))} ${link(c.url)}${c.error?' · '+e(c.error):''}</p>`).join('');
    const models=list(data.models).map(m=>`<details class="gene-knowledge-model" data-knowledge-model="${e(m.id)}">
      <summary>${e(list(m.variant_ids).join(' · '))} · ${e(m.effect||t('variant_knowledge.recorded_context'))}</summary>
      ${m.gene_assignment_unresolved?p(t('variant_knowledge.unresolved_gene_assignment'),'gene-knowledge-review'):''}
      ${m.related_locus?p(t('variant_knowledge.related_locus',{gene:m.gene||'—',target:m.studied_target_gene||data.gene}),'cr-caption'):''}
      ${p(m.gene_mapping_note,'cr-caption')}${p(t('variant_knowledge.model_scope'),'cr-caption')}${field('effect',m.effect)}${field('direction',m.direction)}
      ${options.reviewNotesShown ? '' : renderReviewNotes(m.review_notes, options)}
      ${field('comparator',m.comparator)}${field('normality',t('variant_knowledge.normality.'+(m.normality_basis||'not_established')))}
      ${field('allele_frame',m.allele_frame_label||m.allele_frame)}${field('applicability',m.applicability)}${p(m.comparison_design)}
      ${list(m.knowledge_gaps).map(g=>p(g,'gene-knowledge-review')).join('')}
      ${m.review_required?p(t(m.review_reason==='source_missing'?'variant_knowledge.review_source_missing':'variant_knowledge.review_required'),'gene-knowledge-review'):''}
      ${list(m.genotypes).length?`<div class="gene-knowledge-table" tabindex="0"><table class="cr-table cr-table--compact"><thead><tr><th>${e(t('variant_knowledge.genotype'))}</th><th>${e(t('variant_knowledge.meaning'))}</th><th>${e(t('variant_knowledge.direction'))}</th></tr></thead><tbody>${m.genotypes.map(g=>`<tr><th scope="row">${e(g.genotype)}</th><td>${e(g.meaning)}${p(g.normality_note,'cr-caption')}</td><td>${e(g.direction)}</td></tr>`).join('')}</tbody></table></div>`:p(t('variant_knowledge.no_genotype_model'),'cr-caption')}
      ${p(m.limitations,'cr-caption')}${field('checked',m.checked_on)}${m.freshness==='due'||m.freshness==='date_unknown'?p(t('variant_knowledge.refresh_'+m.freshness),'cr-caption'):''}
      ${level(m)?p(t('variant_knowledge.level',{level:level(m)}),'cr-caption'):p(t('variant_knowledge.level_unassigned'),'cr-caption')}
      <details><summary>${e(t('variant_knowledge.sources'))}</summary>${sourceLinks(m.sources)}</details></details>`).join('');
    const records=list(data.records).map(r=>`<details class="gene-knowledge-source" data-source-feature="${e(r.id)}"><summary>${e(list(r.protein_changes).join(' / ')||r.feature_id||r.id)}${list(r.rsids).length?' · '+e(r.rsids.join(' / ')):''} · ${e(t('variant_knowledge.type.'+(r.type==='Mutagenesis'?'experimental':'natural')))}</summary>
      ${p(t('variant_knowledge.source_scope'),'cr-caption')}<p lang="en" data-source-description>${e(r.description||t('variant_knowledge.description_unavailable'))}</p>
      ${r.gene_mapping==='shared_protein'?p(t('variant_knowledge.shared_protein'),'gene-knowledge-review'):''}
      ${p(t('variant_knowledge.protein_not_genotype'),'cr-caption')}${field('normality',t('variant_knowledge.normality.not_established'))}
      ${field('reference',r.protein+' · '+(r.feature_id||r.id))}${field('version',t('variant_knowledge.version_value',{release:r.source_release||'—',entry:r.source?.entry_version||'—',sequence:r.source?.sequence_version||'—'}))}
      ${field('retrieved',r.source_compared_on)}${field('primary_checked',r.primary_study_checked_on||t('variant_knowledge.not_checked'))}
      ${r.freshness==='due'||r.freshness==='date_unknown'?p(t('variant_knowledge.refresh_'+r.freshness),'cr-caption'):''}
      <details><summary>${e(t('variant_knowledge.sources'))}</summary>${link(r.source?.url)} ${list(r.source?.publications).map(link).join(' · ')}</details></details>`).join('');
    return `<section class="gene-card-knowledge" data-gene-knowledge data-gene="${e(data.gene)}" data-variant="${e(data.variant||'')}" data-offset="${e(data.offset||0)}">
      ${functions}${models}
      ${p(t('variant_knowledge.page',{shown:list(data.records).length,total:data.total||0,offset:list(data.records).length?(data.offset||0)+1:0}),'cr-caption')}
      <div class="gene-knowledge-controls"><label><span class="cr-caption">${e(t('variant_knowledge.search'))}</span><input class="cr-input" type="search" data-knowledge-query value="${e(data.query||'')}"></label><select class="cr-input" data-knowledge-kind aria-label="${e(t('variant_knowledge.kind'))}">${['natural','experimental','all'].map(k=>`<option value="${k}"${data.kind===k?' selected':''}>${e(t('variant_knowledge.type.'+k))}</option>`).join('')}</select><button class="cr-btn cr-btn--ghost" type="button" data-knowledge-action="search">${e(t('variant_knowledge.find'))}</button>${data.variant?`<button class="cr-btn cr-btn--ghost" type="button" data-knowledge-action="gene">${e(t('variant_knowledge.whole_gene'))}</button>`:''}</div>
      ${records||(!models?p(t('variant_knowledge.no_matching_knowledge')):'')}${checks?`<details><summary>${e(t('variant_knowledge.checks'))}</summary>${checks}</details>`:''}
      <div class="gene-knowledge-controls">${data.offset?`<button class="cr-btn cr-btn--ghost" type="button" data-knowledge-action="previous" data-next="${Math.max(0,data.offset-data.limit)}">${e(t('variant_knowledge.previous'))}</button>`:''}${data.next_offset!=null?`<button class="cr-btn cr-btn--ghost" type="button" data-knowledge-action="next" data-next="${e(data.next_offset)}">${e(t('variant_knowledge.next'))}</button>`:''}</div><p class="cr-caption" data-knowledge-status role="status"></p></section>`;
  }

  function renderCard(input, options) {
    return renderModel(project(input, options), options);
  }

  function renderRegionDetails({regionDetails, t, escape: e}) {
    if (!regionDetails) return '';
    const {lazyGene, bodyHtml, actionsHtml, note} = regionDetails;
    const caption = note ? `<p class="cr-caption">${e(note)}</p>` : '';
    const readingLabel = e(t('web.gene_card.reading'));
    if (!lazyGene && !bodyHtml) return `<div class="gene-card-fold gene-card-region" data-gene-region-reading><div class="gene-card-label">${readingLabel}</div>${caption}${actionsHtml || ''}</div>`;
    return `<details class="gene-card-fold gene-card-region" data-gene-region-reading${lazyGene ? ` data-panel-region="${e(lazyGene)}"` : ''}><summary>${readingLabel} · ${e(t('thematic.region_details'))}</summary><div class="gene-card-fold-body">${caption}${lazyGene ? '<div data-panel-region-body></div>' : bodyHtml}${actionsHtml || ''}</div></details>`;
  }

  /** Render only the normalized model; never inspect an API payload here. */
  function renderModel(model, options) {
    const e = options.escape, t = options.t;
    const label = key => e(t('web.gene_card.' + key));
    const para = (value, cls = '') => value ? `<p${cls ? ` class="${cls}"` : ''}>${e(value)}</p>` : '';
    const link = value => /^https?:\/\/[^\s;]+$/i.test(value || '')
      ? `<a class="cr-source" href="${e(value)}" target="_blank" rel="noopener noreferrer">${e(value)}</a>` : e(value || '');
    const reviewNotes = renderReviewNotes(model.reference.review_notes, options);
    const knowledge = renderKnowledge(model.variantKnowledge, {...options, reviewNotesShown:!!reviewNotes});
    const guide = object(model.genotypeReference);
    const guideHtml = list(guide.frames).length ? `<div class="gene-card-genotypes" data-genotype-reference>
      <div class="gene-card-label">${e(guide.title)} · ${e(guide.rsid)}</div>
      ${list(guide.frames).map(frame=>`<div><b>${e(frame.assembly)}</b><dl>${list(frame.rows).map(row=>`<div><dt>${e(row.genotype)}</dt><dd>${e(row.label)}</dd></div>`).join('')}</dl>${para(frame.source_label,'cr-caption')}${para(frame.verification,'cr-caption')}${frame.source ? link(frame.source) : ''}</div>`).join('')}
      ${guide.record_url ? `<p>${e(t('genotype_reference.record'))} · ${link(guide.record_url)}</p>` : ''}
      ${model.zygosity==='haploid' ? para(guide.ploidy_notice,'cr-caption') : ''}
      ${list(guide.study_examples).length ? `<details><summary>${e(t('genotype_reference.studies'))}</summary>${para(guide.study_notice)}${para(guide.study_level ? 'Scholion '+guide.study_level : '')}${list(guide.study_examples).map(row=>`<div><b>${e(t('genotype_reference.scenario',{genotype:row.genotype}))}</b>${para(row.summary)}</div>`).join('')}${guide.study_limitations_scope === 'genome' ? '' : para(guide.study_limitations)}${list(guide.study_sources).map(link).join(' · ')}</details>` : ''}</div>` : model.isVariant && !model.compound && model.assessmentKind !== 'mitochondrial'
      ? `<div class="gene-card-genotypes" data-genotype-reference-unavailable><div class="gene-card-label">${e(t('genotype_reference.title'))}</div>${para(t('genotype_reference.unavailable'),'cr-caption')}</div>` : '';
    const region = model.geneRegion;
    const location = object(region?.location);
    const interval = location.chrom && location.start && location.end
      ? [location.assembly, `${location.chrom}:${location.start}–${location.end}`].filter(Boolean).join(' · ') : '';
    const screen = model.geneScreen;
    const identityLabel = region ? e(t('thematic.region_reading')) : screen ? e(t('web.gene_card.screen_gene')) : label('identity');
    const screenCoverage = object(screen?.coverage);
    const screenInterval = screenCoverage.chrom && Number.isInteger(screenCoverage.start) && Number.isInteger(screenCoverage.end)
      ? `${screenCoverage.chrom}:${screenCoverage.start}–${screenCoverage.end}` : '';
    const screenCoverageText = Number.isFinite(screenCoverage.pct_10x)
      ? t('web.gene_card.screen_coverage',{pct:screenCoverage.pct_10x})
      : Number.isFinite(screenCoverage.pct_20x) ? t('web.gene_card.screen_coverage_20',{pct:screenCoverage.pct_20x}) : '';
    const screenHits = screen?.scanStatus === 'ok' ? list(screen.hits) : [];
    const screenHitHtml = screenHits.map(hit=>{
      const context = object(hit.personal_context);
      const position = text(hit.rsid) || [hit.chrom,hit.pos].filter(Boolean).join(':');
      const locus = /^rs\d+$/.test(position) ? `<a href="#variant/${e(position)}" data-rs-open="${e(position)}">${e(position)}</a>` : e(position);
      const call=findingCall(hit);
      return `<p>${locus}${call ? ' · '+e(call) : context.allele_display_status === 'unresolved' ? ' · '+e(t('finding.alleles_unresolved')) : ''}</p>${para(context.summary)}`;
    }).join('');
    const screenState = screen ? screen.scanStatus !== 'ok' || screen.read == null ? 'unknown' : screen.read ? 'checked' : 'limited' : '';
    const screenReasonKeys = {coverage_low:'low',coverage_thin:'low',coverage_not_measured:'not_measured',coverage_gene_not_in_table:'not_in_table',coverage_unavailable:'unavailable'};
    const reasonKey = screen?.why ? screenReasonKeys[screen.why] ? 'web.gene_card.screen_reason.' + screenReasonKeys[screen.why] : 'screen.why.' + screen.why : '';
    const reasonText = reasonKey ? t(reasonKey) : '';
    const screenReason = reasonKey && (reasonText === reasonKey || reasonText.startsWith('⟦')) ? t('web.gene_card.screen_reason_code',{reason:screen?.why}) : reasonText;
    const status = model.statusLabel || (model.referenceOnly ? t('web.gene_card.reference_status') : model.unavailable && !screen ? t('web.gene_card.unread_status') : '');
    const regionSummary = object(region?.reading_summary);
    const genotype = region ? t(region.status === 'ok' ? 'thematic.region_checked' : 'thematic.region_unavailable') : screen ? t('web.gene_card.screen_state.' + screenState) : model.referencePresumed ? t('genome.reference_presumed') : model.genotype || (model.allelesUnresolved ? t('finding.alleles_unresolved') : '') || model.assessment || (model.isVariant && !model.referenceOnly ? t('web.gene_card.no_call') : '—');
    const zygosity = region ? region.status === 'ok' ? regionSummary.vcf_message || t('thematic.region_counts',{n:region.variants?.total??0,ref:region.variants?.reference_calls?.length??0}) : region.message || region.reason || region.status : screen ? t('web.gene_card.screen_scope') : model.zygosity ? t('finding.zygosity.' + model.zygosity)
      : model.compound && model.compoundLabel ? model.compoundLabel
      : model.compound && model.genotype ? t('web.gene_card.combination')
      : model.genotype ? t('finding.zygosity.unknown') : model.assessment ? '' : model.referenceOnly ? t('web.gene_card.reference_reading')
      : !model.isVariant ? t('web.gene_card.no_personal_reading') : t('web.gene_card.not_read');
    const compoundReadings = model.compoundReadings.map(({position,genotype})=>para(`${position}: ${literalCall(genotype) || (numericCall(genotype) ? t('finding.alleles_unresolved') : '—')}`,'cr-caption')).join('');
    const readingKind = region ? 'gene_region' : screen ? 'gene_screen' : model.assessmentKind === 'mitochondrial' ? 'mitochondrial' : model.genotype ? 'called' : model.allelesUnresolved ? 'alleles_unresolved' : !model.isVariant ? 'gene' : model.referenceOnly ? 'reference' : 'unread';
    const copies = model.copies != null ? t('web.gene_card.copies', {n:model.copies}) : '';
    const gene = model.gene ? geneLink(model.gene, options.geneReferences || [model.reference], e)
      : `<strong>${e((model.classification || model.assessmentKind === 'mitochondrial') ? t('web.gene_card.gene_unassigned') : '—')}</strong>`;
    const level = model.level ? options.grade(model.level, model.levelShort) : !model.isVariant ? e(t('science.gene_grade')) : '—';
    const inheritance = model.modes.length ? model.modes.join('; ')
      : model.isVariant ? t('web.gene_card.inheritance_unknown') : '';
    const compactKey = 'web.gene_card.meaning.' + model.status;
    const translatedMeaning = t(compactKey);
    const compactMeaning = model.personalMeaning && translatedMeaning !== compactKey && !translatedMeaning.startsWith('⟦')
      ? translatedMeaning : model.personalMeaning;
    const annotation = model.annotation;
    const shown = new Set([model.functionText]);
    const paragraphs = values => unique(values.map(value=>cardCaveat(value,t))).filter(value => {
      if (shown.has(value) || (value !== model.summary && model.summary.includes(value))) return false;
      shown.add(value);
      return true;
    }).map(value => para(value, 'gene-card-personal')).join('');
    const variantReview = !model.isVariant && model.reference.scientific_review?.find(r=>r.scope==='variant_catalogue_review');
    const reviewSummary = region && variantReview?.summary ? para(variantReview.summary,'gene-card-personal') : '';
    const visibleMeaning = model.personalReading ? paragraphs([
      model.personalSummary ? model.summary : '', compactMeaning]) : '';
    const study = model.study || {};
    const studyComparison = study.allele && study.match
      ? t('gene_review.system_comparison',{allele:study.allele,match:study.match}) : '';
    const referenceMeaning = paragraphs([model.personalSummary ? '' : model.summary, annotation.claim,
      model.clinvarPhenotype?.description]);
    const additionalMeaning = paragraphs([
      ...(model.personalSummary && model.personalReading || !model.personalSummary ? [...model.comparisons, model.mechanism] : []),
      ...(model.personalReading ? model.contextTexts : []),
      ...list(model.research?.context).map(c=>text(c.comparison)), studyComparison]);
    const researchLimit = model.research?.limitations_scope === 'genome' ? '' : model.research?.limitations;
    const limitations = paragraphs([researchLimit, model.scientificLimit, ...model.limitationTexts, model.readingFailure,
      model.noEffectSource && !model.summary && !compactMeaning ? t('web.gene_card.no_effect_source') : '']);
    const contextual = options.contextHtml ? `<section class="gene-card-context">${options.contextHtml}</section>` : '';
    const translated = (key, fallback) => {
      const value = t(key);
      return value === key || value.startsWith('⟦') ? fallback : value;
    };
    const classification = model.classification ? translated('clinvar.sig.' + normal(model.classification).replace(/[\s-]+/g,'_'), model.classification) : '';
    const condition = model.clinvarPhenotype?.phenotype || model.condition;
    const review = model.reviewCode ? translated('insight.database.' + model.reviewCode.replace(/,+/g,''), model.review) : model.review;
    const clinvarSummary = classification && (model.stars === 0 || !model.functionText || model.clinvarPhenotype?.phenotype)
      ? para([`ClinVar: ${classification}`,condition,model.stars!=null?t('web.gene_card.review_stars',{n:model.stars}):''].filter(Boolean).join(' · '), 'cr-caption') : '';
    const witnesses = list(model.inheritance.assertions).map(a => `<div data-inheritance-witness>${para(a.disease)}${para(a.mode)}${para(a.classification)}${link(a.source || '')}${para(a.date)}</div>`).join('');
    const baseAnnotations = (classification ? `<div class="gene-card-db" data-gene-db="ClinVar"><b>ClinVar</b><div>${para(classification)}${para(condition)}${para(review)}${model.stars!=null?para(t('web.gene_card.review_stars',{n:model.stars})):''}${para(model.snapshot)}${link(model.clinvarPhenotype?.source)}${link(model.clinvarPhenotype?.study)}</div></div>` : '')
      + groupAssertions(model.assertions).map(({claim:a,witnesses:rows}) => `<div class="gene-card-db" data-gene-db="GenCC"><b>GenCC</b><div>${para(a.disease_label || a.disease)}${para([a.classification_label || a.classification,a.moi_label || a.moi_code || a.moi].filter(Boolean).join(' · '))}<details data-gencc-submissions><summary>${e(t('web.gene_card.source_records',{n:rows.length}))}</summary>${rows.map(row=>`<div class="gene-card-witness" data-gencc-witness>${para(row.submitter)}${para(row.curated_on)}${unique([row.source,row.public_report]).filter(Boolean).map(value=>`<p>${link(value)}</p>`).join('')}${row.submission_ids?para(list(row.submission_ids).join(' · ') || text(row.submission_ids)):''}</div>`).join('')}</details></div></div>`).join('')
      + (model.reference.gencc_version ? para(model.reference.gencc_version) : '')
      + (model.reference.gencc_source ? link(model.reference.gencc_source) : '')
      + (/^rs\d+$/.test(model.position) ? `<div class="gene-card-db" data-gene-db="dbSNP"><b>dbSNP</b><div>${link('https://www.ncbi.nlm.nih.gov/snp/' + model.position)}</div></div>` : '');
    const sourceDetails = review => list(review.source_details).map(source => {
      const name = /^https:\/\/[^\s]+$/.test(source.url || '') ? `<a class="cr-source" href="${e(source.url)}" target="_blank" rel="noopener noreferrer">${e(source.name)}</a>` : e(source.name);
      const checked = source.checked_on ? para(t('science.source_checked',{date:source.checked_on}),'cr-caption') : '';
      const refresh = ['due','date_unknown'].includes(source.refresh_status)
        ? `<details data-source-refresh><summary>${e(t('science.source_' + source.refresh_status))}</summary>${para(t('science.source_refresh_steps'))}</details>` : '';
      return `<div data-gene-source>${name}${para(source.citation,'cr-caption')}${checked}${refresh}</div>`;
    }).join('');
    const researchSources = sourceDetails(model.research || {}) || list(model.research?.sources).map(source=>`<p>${link(source)}</p>`).join('');
    const studySources = list(study.sources).filter(source=>!list(model.research?.sources).includes(source));
    const studyReferences = studySources.length ? `<div class="gene-card-db" data-study-sources><b>${e(t('gene_review.study_sources'))}</b><div>${study.level?para(t('reference.level',{level:study.level}),'cr-caption'):''}${studySources.map(source=>`<p>${link(source)}</p>`).join('')}</div></div>` : '';
    const science = researchSources + list(model.reference.scientific_review).map(review=>`<div class="gene-card-db" data-scientific-scope="${e(review.scope)}" data-scientific-status="${e(review.status)}"><b>${e(review.label)}</b><div>${para(review.summary)}${para(review.curation_notice,'cr-caption')}${para(review.database_assertion?.description)}${para(cardCaveat(review.limitations,t))}${sourceDetails(review) || list(review.sources).filter(Boolean).map(source=>`<p>${link(source)}</p>`).join('')}${para(review.version)}</div></div>`).join('');
    const annotationSources = annotation.title ? `<div class="gene-card-db" data-catalogue-sources>
      <b>${e(annotation.title)}</b><div>${annotation.stars ? para(t('web.gene_card.review_stars',{n:annotation.stars})) : ''}
      ${para(t('science.source_checked',{date:annotation.checked_on}),'cr-caption')}
      ${list(annotation.sources).map(source=>`<div>${link(source)}</div>`).join('')}</div></div>` : '';
    const membershipSources = model.membership.reason ? `<div data-membership-sources><b>${e(t('system.membership.reason'))}</b>${list(model.membership.sources).map(url=>link(url)).join('')}${para(t('science.source_checked',{date:model.membership.checked_on}),'cr-caption')}</div>` : '';
    const annotations = membershipSources + baseAnnotations + annotationSources + science + studyReferences + (options.annotationHtml || '') + (options.detailHtml || '');
    const confidenceText=model.fromBam && model.genotype ? t('genome.bam_check.called')
      : model.confidence==='assumed_ref' ? t('web.genome.assumed_ref') : '';
    // Exact readings already have a genotype. Suppress boilerplate confirmation,
    // without losing the technical GT, source or a real quality qualification.
    const routineNotes=model.genotype&&!model.readingBlocked&&!model.conflict
      ? ['genome.confirmed_ref','genome.confirmed_ref_short','genome.called','gene_review.explicit_reference'].map(key=>t(key)).filter(Boolean) : [];
    const conciseNote=note=>routineNotes.reduce((value,phrase)=>{
      if(value===phrase)return '';
      if(value.startsWith(phrase)&&/^[\s.;,:—-]/.test(value.slice(phrase.length)))return value.slice(phrase.length).replace(/^[\s.;,:—-]+/,'').trim();
      return value;
    },text(note));
    const quality=unique([...model.quality,...model.qualityKeys.map(key=>t(key))].map(conciseNote));
    const lowDepth = model.qualityKeys.includes('genlab.quality.low_depth');
    const showDepth = model.depth != null && (!model.unavailable || model.confidence === 'no_call_in_vcf');
    const depthLine = showDepth ? t(lowDepth ? 'web.gene_card.low_depth' : 'web.gene_card.depth', {value:model.depth})
      : lowDepth ? t('genlab.quality.low_depth') : '';
    // Keep the original note in the disclosure. A VCF note can also include
    // independent information, so remove only its duplicate depth fragment.
    const visibleQuality = lowDepth ? unique(quality.map(note => {
      if (note === t('genlab.quality.low_depth')) return '';
      if (model.depth == null) return note;
      return note.replace(t('genome.low_depth_suffix', {depth:model.depth}), '')
        .replace(t('genome.low_depth', {depth:model.depth}), '').trim();
    })) : quality;
    const readingWarning = model.conflict ? t('genome.source_conflict')
      : model.readingBlocked ? t('web.gene_card.reading_not_verified') : '';
    const warning = readingWarning && !visibleQuality.some(q => q.includes(readingWarning))
      ? para(readingWarning, 'cr-caption') : '';
    const observations = model.observations.length ? `<details data-reading-observations><summary>${label('observations')}</summary>${model.observations.map(row =>
      `<div data-reading-observation>${para(row.source)}${para(row.genotype || t('web.gene_card.not_read'))}${row.depth != null && (!showDepth || row.selected !== model.selectedObservation) ? para(t('web.genome.coverage',{value:row.depth}),'cr-caption') : ''}${para(row.date,'cr-caption')}</div>`).join('')}</details>` : '';
    const readingNotes = para(model.source, 'cr-caption') + para(model.coordinate, 'cr-caption') + para(conciseNote(model.readingMessage), 'cr-caption')
      + (model.otherObservations.length ? para(t('genome.other_observation',{genotypes:model.otherObservations.join(', ')}),'cr-caption') : '');
    const rawReading = model.rawCall && model.rawCall !== model.genotype ? para(t('finding.raw_genotype',{value:model.rawCall}),'cr-caption') : '';
    const readingDetails = readingNotes || observations
      ? `<details class="gene-card-reading-details" data-reading-details><summary>${label('reading_details')}</summary>${readingNotes}${observations}</details>` : '';
    const repeat = options.showRepeat !== false && model.reference.separate_repeat ? para(t('web.gene_card.separate_repeat'), 'cr-caption') : '';
    const attribution = model.physicalGene && model.physicalGene !== model.gene
      ? para(t('web.gene_card.related_gene',{gene:model.physicalGene,related:model.gene}), 'cr-caption') : '';
    const role = model.functionText ? `<strong class="gene-card-function">${e(model.functionText)}</strong>` : para(t('science.function_missing_compact'), 'gene-card-function');
    const referenceInheritance=!Object.keys(model.context).length?model.assertions.filter(a=>a.moi_label||a.moi_code||a.moi).map(a=>para([a.disease_label||a.disease,a.moi_label||a.moi_code||a.moi,a.classification_label||a.classification].filter(Boolean).join(' · '))).join(''):'';
    const pvs = object(model.reference.pvs1);
    const pvsDetails = pvs.status ? `<section data-pvs1-status="${e(pvs.status)}"><b>${e(t("pvs1.title"))}</b>${para(pvs.message)}${para([pvs.condition,pvs.transcript,pvs.hgvs].filter(Boolean).join(" · "))}${para(pvs.explanation)}${para(pvs.rule_version,"cr-caption")}${[pvs.rule_source,pvs.evidence_source,pvs.identity_source].filter(Boolean).map(url=>`<p>${link(url)}</p>`).join("")}${para(pvs.checked_on,"cr-caption")}${["due","date_unknown"].includes(pvs.refresh_status)?para(t("science.source_"+pvs.refresh_status),"cr-caption")+para(t("science.source_refresh_steps"),"cr-caption"):""}</section>` : "";
    const details = `<div class="gene-card-inheritance">${list(annotation.details).map(value=>para(value)).join('')}${inheritance || referenceInheritance ? `<b>${label('inheritance')}</b>` : ''}${para(inheritance)}${para(model.reference.gene_role_detail || (model.reference.gene_role && model.reference.gene_function!==model.functionText ? model.reference.gene_function : ''))}${unique([model.inclusionReason,model.personalMeaning,model.interpretationBlocked ? '' : model.interpretationSummary,model.reference.variant_context]).filter(value=>value!==model.summary).map(value=>para(cardCaveat(value,t))).join('')}${para(model.context.scope_note)}${para(cardCaveat(model.context.limitations,t))}${link(model.inheritance.source || '')}${para(model.inheritance.snapshot)}${witnesses}${referenceInheritance?para(t('web.gene_card.gene_inheritance'))+referenceInheritance:''}</div>`
      + pvsDetails + reviewNotes + (options.extraHtml || '');
    return `<article class="gene-card" ${model.calledDiplotype?'data-called-diplotype ':''}data-gene-card data-gene="${e(model.gene)}" data-position="${e(model.position)}" data-reading-kind="${readingKind}" data-card-kind="${model.compound ? 'combination' : model.isVariant ? 'variant' : 'gene'}">`
      + `<div class="gene-card-name">${gene}</div>`
      + role
      + (model.membership.reason ? `<div class="gene-card-description" data-system-membership><div class="gene-card-label">${e(t('system.membership.reason'))}</div>${para(model.membership.reason)}</div>` : '')
      + (reviewSummary ? `<div class="gene-card-description" data-variant-review>${reviewSummary}</div>` : '')
      + (visibleMeaning ? `<div class="gene-card-description" data-gene-description><div class="gene-card-label">${e(t('meaning.personal'))}</div>${visibleMeaning}</div>` : '')
      + (referenceMeaning || clinvarSummary ? `<div class="gene-card-description" data-gene-reference${annotation.claim?' data-catalogue-annotation':''}><div class="gene-card-label">${e(t('meaning.reference'))}</div>${referenceMeaning}${clinvarSummary}</div>` : '')
      + (pvs.patient_summary ? `<div class="gene-card-description" data-pvs1-summary><div class="gene-card-label">${e(t("meaning.reference"))}</div>${para(pvs.patient_summary)}</div>` : "")
      + limitations
      + (status ? `<div class="gene-card-tags"><span class="cr-badge cr-badge--plain" data-personal-status="${e(model.status || 'unread')}">${e(status)}</span></div>` : '')
      + `<div class="gene-card-grid"><div class="gene-card-confidence"><div class="gene-card-label">${label('confidence')}</div>${level}${model.level ? `<div class="cr-caption">${label('variant_scope')}</div>` : ''}</div>`
      + `<div class="gene-card-identity"><div class="gene-card-label">${identityLabel}</div>${attribution}${screen ? para(model.gene, 'cr-caption')+para(screenInterval,'cr-caption') : ''}${para(interval, 'cr-caption')}${annotation.title ? para(`GRCh38 · ${annotation.chrom}:${annotation.pos} ${annotation.ref}>${annotation.alt}`,'cr-caption') : ''}${/^rs\d+$/.test(model.position) ? `<p class="cr-caption"><a href="#variant/${e(model.position)}" data-rs-open="${e(model.position)}">${e(model.position)}</a></p>` : para(model.position, 'cr-caption')}${para(model.protein, 'cr-caption')}</div>`
      + `<div class="gene-card-reading"><div class="gene-card-label">${label('reading')}</div><span class="${model.genotype && !screen ? 'gene-card-genotype' : 'gene-card-no-reading'}">${e(genotype)}</span>${zygosity ? `<div class="gene-card-zygosity">${e(zygosity)}</div>` : ''}${compoundReadings}${options.readingHtml || ''}${screen ? para(screenReason,'cr-caption') + para(screenCoverageText,'cr-caption') + (screen.scanStatus==='ok' && Number.isInteger(screen.findings) ? para(t('screen.gene_findings',{n:screen.findings}),'cr-caption') : '') + screenHitHtml : ''}${region?.status==='ok' ? para(regionSummary.coding_message,'cr-caption') : ''}${region?.status==='ok' ? `<p class="cr-caption" data-region-coverage>${e(regionSummary.coverage_message || t('thematic.region_scope'))}</p>` : ''}${para(copies, 'cr-caption')}${para(confidenceText, 'cr-caption')}${warning}${lowDepth?para(depthLine,'cr-caption'):''}</div>`
      + '</div>'
      + (region?.status==='ok' && !region.coverage?.source && options.regionDetails?.lazyGene ? `<div><button type="button" class="cr-btn cr-btn--ghost cr-btn--s" data-gene-region-check>${e(t('gene.reading.check_coverage'))}</button></div>` : '')
      + `<details class="gene-card-expansion" data-gene-expand><summary class="cr-btn cr-btn--ghost gene-card-expand-button"><span class="gene-expand-more">${e(t('web.gene_card.expand'))}</span><span class="gene-expand-less">${e(t('web.gene_card.collapse'))}</span></summary><div class="gene-card-expanded-body">`
      + (additionalMeaning ? `<section class="gene-card-description"><h4>${e(t(model.personalSummary&&model.personalReading?'meaning.personal':'meaning.reference'))}</h4>${additionalMeaning}</section>` : '')
      + contextual
      + `<section class="gene-card-technical"><h4>${e(t('web.gene_card.reading_technical'))}</h4>${!lowDepth?para(depthLine,'cr-caption'):''}${model.genotype && model.isVariant && !model.compound && model.assessmentKind !== 'mitochondrial' && model.depth == null ? para(t('genotype_reference.depth_unknown'),'cr-caption') : ''}${model.genotypeQuality != null && model.genotype ? para(t('genotype_reference.quality',{value:model.genotypeQuality}),'cr-caption') : ''}${visibleQuality.filter(q=>q!==model.readingFailure).map(q=>para(q,'cr-caption')).join('')}${rawReading}${repeat}${readingDetails}${guideHtml}</section>`
      + (knowledge ? `<details class="gene-card-fold" data-gene-knowledge-fold><summary>${e(t('variant_knowledge.title'))}</summary><div class="gene-card-fold-body">${knowledge}</div></details>` : '')
      + (annotations ? `<details class="gene-card-fold" data-gene-annotations><summary>${label('annotations')}</summary><div class="gene-card-fold-body">${annotations}</div></details>` : '')
      + `<details class="gene-card-fold" data-gene-inheritance><summary>${label('details')}</summary><div class="gene-card-fold-body">${details}</div></details>`
      + renderRegionDetails(options) + '</div></details></article>';
  }

  /**
   * Bind application presentation services once. Callbacks stay live when the
   * language or register changes. The component performs no IO and owns no
   * profile state; callers supply already-guarded results on every render.
   *
   * Slots (annotationHtml, detailHtml, extraHtml, contextHtml, readingHtml, regionDetails) accept
   * trusted, escaped application markup only. They never alter the base model.
   */
  function cautionMechanismInCard(row) {
    return Boolean(row.origin === 'genotype' && row.gene && !row.interpretation_withheld
      && row.conclusion_basis?.status === 'complete' && row.mechanism && row.source);
  }

  function create({t, escape:esc, grade:levelChip, formatDate:fmtDate,
    register:getRegister, passport:passportHtml, authorNote:authorNoteHtml,
    clinicalBasis:clinicalBasisHTML}) {
function referenceContextHtml(p,cardDetails=false){
  const c=p.reference_context;
  if(!c) return '';
  const caveat=value=>cardDetails?ScholionGeneCards.cardCaveat(value,t):value;
  return `<div class="why" data-reference-context>${cardDetails||c.function_status==='not_curated'?'':`<div><strong>${esc(c.gene_function)}</strong></div>`}`
    +`${c.curation_coverage?`<p class="cr-caption" data-curation-coverage>${esc(c.curation_coverage.summary)}<br>${esc(c.curation_coverage.notice)}</p>`:''}`
    +`${cardDetails?'':`<div>${esc(t('reference.variant',{text:c.variant_context}))}</div>`}`
    +`${c.canonical_symbol&&p.gene&&c.canonical_symbol.toUpperCase()!==p.gene.toUpperCase()?`<p class="cr-caption">${esc(t('reference.resolved_gene',{gene:c.canonical_symbol}))}</p>`:''}`
    +`${c.gene_source&&!(cardDetails&&c.scientific_review?.length)?`<div class="why muted">${esc(t(c.gene_source_scope==='genomic_annotation'?'reference.region_source':'reference.gene_source',{source:c.gene_source}))}</div>`:''}`
    +`${(c.gene_additional_sources||[]).filter(u=>/^https:\/\//.test(u)).map(u=>`<div class="why muted"><a href="${esc(u)}" target="_blank" rel="noopener">${esc(t('genlab.source'))}</a></div>`).join('')}`
    +`${c.reference_identity?`<details class="fold"><summary>${esc(c.reference_identity.rsid)} · ${esc(c.reference_identity.variant_class)}</summary><p>${esc(c.reading_limit)}</p>${Object.entries(c.reference_identity.builds).map(([build,v])=>`<p class="cr-caption">${esc(t('reference.spdi',{build,accession:v.accession,start:v.position_zero_based,ref:v.reference,alt:v.alternatives.join('/')}))}</p>`).join('')}<a class="cr-source" href="${esc(c.reference_identity.source)}" target="_blank" rel="noopener">${esc(t('genlab.source'))}</a></details>`:''}`
    +`${c.variant_source&&!(cardDetails&&c.scientific_review?.some(row=>['variant','literature_direction','study_membership'].includes(row.scope)&&row.sources?.length))?`<div class="why muted">${esc(t('reference.variant_source',{source:c.variant_source}))}</div>`:''}`
    +`${(c.mechanistic_hypotheses||[]).length?`<details class="fold" data-mechanistic-hypotheses><summary>${esc(t('genlab.reference_patterns'))}</summary>${c.mechanistic_hypotheses.map(h=>`<p>${levelChip(h.association_level)} ${h.level_scope==='mechanism_reference_not_personal_variant'?esc(t('genlab.mechanism_level')):''}</p><p>${esc(h.summary)}</p><p class="meta">${esc(caveat(h.limitations))}</p><p>${(h.source_links||[]).filter(u=>/^https:\/\//.test(u)).map((u,i)=>`<a href="${esc(u)}" target="_blank" rel="noopener">${esc(t('genlab.source'))} ${i+1}</a>`).join(' · ')}</p>`).join('')}</details>`:''}`
    +`${c.disease_context?`<p><strong>${esc(c.disease_context.label)}</strong>: ${esc(c.disease_context.name)}</p><p class="cr-caption">${esc(caveat(c.disease_context.limitations))}</p><p><a class="cr-source" href="${esc(c.disease_context.source)}" target="_blank" rel="noopener">${esc(t('genlab.source'))}</a></p>`:''}`
    +`${c.limitations?`<div class="why muted">${esc(caveat(c.limitations))}</div>`:''}`
    +`${c.clinical_review?`<p class="cr-caption">${esc(caveat(c.clinical_review.limitations))}</p>`:''}`
    +`${(cardDetails?[]:c.gencc_assertions||[]).map(a=>`<div class="why" data-gencc-assertion>${esc(t('gencc.assertion',{disease:a.disease_label,classification:a.classification_label,moi:a.moi_label,submitter:a.submitter||'—',date:a.curated_on||'—'}))}</div>`).join('')}`
    +`${c.gencc_status==='no_assertions_in_snapshot'?`<div class="why muted">${esc(t('reference.gencc_not_in_snapshot',{version:c.gencc_version||'—'}))}</div>`:''}`
    +`${!cardDetails&&c.gencc_assertions?.length?`<div class="why muted">${esc(t('gencc.source',{version:c.gencc_version||'—',source:c.gencc_source}))}</div>`:''}`
    +`${c.function_status==='not_curated'?`<p class="cr-caption">${esc(c.gene_function)}</p>`:''}`
    +`<p class="cr-caption">${esc(c.variant_status==='not_supplied'?t('reference.gene_level'):t('reference.level',{level:c.level||'—'}))}</p></div>`;
}
function mechanismHtml(p,cardDetails=false){
  const assertion=p.interpretation?.database_assertion;
  const identity=(assertion?.description?`<p class="cr-caption">${esc(assertion.description)}</p>`:'')+(p.transcript?`<p class="cr-caption">${esc(p.transcript)} · ${esc(p.hgvs||'')}</p>`:'');
  const reference=identity+referenceContextHtml(p,cardDetails);
  const r=p.decision_route,workflow=r?`<div class="why muted" data-decision-route="${esc(r.kind)}">${esc(t('genome.route.line',{label:r.label,reason:r.reason}))}<div>${esc(r.notice)}</div></div>`:'';
  const fields=b=>b.missing?.length?t('web.gene_card.support_missing_fields',{missing:b.missing.map(k=>t('conclusion.missing.'+k)).join(', ')}):b.reason||'';
  const main=p.conclusion_basis?.status==='incomplete'?`<div data-conclusion-withheld><dt>${esc(t('web.gene_card.personal_conclusion'))}</dt><dd>${esc(fields(p.conclusion_basis))}</dd></div>`:'';
  const sub=Object.entries(p.subclaim_basis||{}).map(([name,b])=>`<div data-subclaim-basis><dt>${esc(t('conclusion.subclaim.'+name))}</dt><dd>${esc(b.status==='incomplete'?fields(b):b.mechanism+' — '+b.source)}</dd></div>`).join('');
  let clinical=(main||sub?`<div class="gene-support"><p>${esc(t('web.gene_card.support_scope'))}</p><dl class="gene-support-fields">${main}${sub}</dl>${main?`<p>${esc(t('web.gene_card.reference_separate'))}</p>`:''}</div>`:'')+workflow;
  if(!main&&p.mechanism&&p.source&&(!reference||cautionMechanismInCard(p))) clinical=`<div class="why" data-mechanism>${esc(t('system.row.mechanism',{text:p.mechanism}))}</div>`
    +`<div class="why muted">${esc(t('decision.source',{source:p.source}))}</div>`+clinical;
  return reference+(reference&&clinical?`<details data-clinical-checks><summary>${esc(t('reference.analytics'))}</summary>${clinical}</details>`:clinical);
}

function geneticPreviewHtml(p,fallback=''){
  const c=p.reference_context, i=p.interpretation;
  const sentence=p.personal_meaning ? ScholionGeneCards.project(p,{fallback}).summary
    : (typeof i?.summary==='string'&&i.summary?i.summary:(p.text||p.passport?.reported||c?.variant_context||fallback||''));
  const parts=[...new Set([c?.function_status==='not_curated'?null:c?.gene_function,sentence].filter(Boolean))];
  return `<span class="gen-context-preview">${parts.map((x,j)=>j===0&&(c?.function_status!=='not_curated'||i?.summary||p.text)?`<strong>${esc(x)}</strong>`:`<span>${esc(x)}</span>`).join(' ')}</span>`;
}
function geneticBriefHtml(p,register='patient',fallback='',detailOnly=false,readingHtml='',cardDetails=false){
  const i=p.interpretation;
  const model=ScholionGeneCards.project(p,{fallback}),research=model.research;
  const notice=cardDetails?ScholionGeneCards.cardCaveat(i?.notice,t):i?.notice||t('interpretation.notice');
  const catalogueGaps=(i?.missing||[]).filter(k=>!(p.conclusion_basis?.status==='incomplete'&&p.conclusion_basis.missing?.includes(k)));
  const interpretation=typeof i?.summary==='string'&&i.summary?`<div data-catalogue-interpretation>${cardDetails?'':esc(i.summary)}${i.mechanism&&(!cardDetails||(!model.interpretationBlocked&&model.mechanism!==i.mechanism))&&!i.summary.includes(i.mechanism)&&!p.reference_context?.variant_context?.includes(i.mechanism)?`<div class="why">${esc(t('system.row.mechanism',{text:i.mechanism}))}</div>`:''}${notice?`<div class="why muted">${esc(notice)}</div>`: ''}${['evidence_reason','population','study_effect','reading_note'].map(k=>i[k]&&!(cardDetails&&k==='study_effect'&&(model.interpretationBlocked||model.comparisons.includes(i[k])))?`<p class="cr-caption">${esc(i[k])}</p>`:'').join('')}${i.source?`<div class="why muted">${esc(t('decision.source',{source:i.source}))}</div>`:''}${catalogueGaps.length?`<div class="why muted" data-catalogue-support>${esc(t('web.gene_card.catalogue_gaps',{missing:catalogueGaps.map(k=>t('conclusion.missing.'+k)).join(', ')}))}</div>`:''}</div>`:'';
  const text=!p.reference_context&&!interpretation&&(p.text||fallback)?`<div>${esc(p.text||fallback)}</div>`:'';
  const researchDetails=research?.summary?`<div data-research-meaning>${[...(cardDetails?[]:[research.summary,research.comparator,research.mechanism,...(research.context||[]).map(c=>c.comparison),research.limitations]),research.study_scope].filter(Boolean).map(value=>`<p>${esc(value)}</p>`).join('')}</div>`:'';
  const body=`<div class="gen-context-body">${researchDetails||interpretation}${text}${mechanismHtml(p,cardDetails)}${p.passport?passportHtml(p,register,!!i?.summary):''}${authorNoteHtml(p,register)}${clinicalBasisHTML(p,true)}</div>`;
  const c=p.reference_context, level=research?.level||i?.level||(c?.variant_status==='not_supplied'?null:(p.level||c?.level));
  return detailOnly?body:`<div class="gen-description" data-gene-description>${geneticPreviewHtml(p,fallback)}${readingHtml}
    ${level?`<div class="gen-evidence">${esc(t('web.gen.evidence_link'))} ${levelChip(level)}</div>`:''}
    <details class="gen-context" data-genetic-context><summary>${esc(t('web.gen.context_details'))}</summary>${body}</details></div>`;
}
function geneDisplayCard(p,options={}){
  const register=options.register||getRegister();
  return renderCard(p,{t,escape:esc,grade:levelChip,
    detailHtml:geneticBriefHtml(p,register,options.fallback||'',true,'',true),...options});
}
function genePositionCards(rows,options={}){
  const distinct=[...new Map(rows.map(row=>[JSON.stringify(canonical(row)),row])).values()];
  const card=(row,regionDetails,showRepeat,geneReferences)=>geneDisplayCard(row,{...options,
    ...options.rowOptions?.(row),regionDetails,showRepeat,geneReferences,
    ...(options.includeReferenceExtras?{extraHtml:geneReferenceExtras(row)}:{})});
  const groups=new Map();
  distinct.forEach((row,index)=>{
    const gene=geneName(row);
    const key=gene||index;
    if(!groups.has(key))groups.set(key,[]);
    groups.get(key).push(row);
  });
  return [...groups].map(([gene,positions])=>{
    if(positions.length===1)return card(positions[0],options.regionDetails);
    const references=positions.map(row=>object(row.reference_context));
    return `<div class="gene-position-list" data-gene-positions="${esc(gene)}">${positions.map((row,index)=>card(row,index===positions.length-1?options.regionDetails:null,index===0,references)).join('')}</div>`;
  }).join('');
}
function geneRegionRows(rows,positions=[],assembly){
  const chrom=value=>text(value).replace(/^chr/i,'').toUpperCase();
  const key=(c,pos,ref,gt,depth,alleles)=>JSON.stringify([chrom(c),pos,ref,gt,depth??null,alleles]);
  const selected=new Set(positions.flatMap(row=>{
    const r=row.reading||row.result||{}, at=r.variant_identity;
    const alleles=text(r.genotype).replace(/[/|]/g,'');
    return r.source==='vcf'&&!r.conflict&&r.raw_genotype&&at?.chrom&&at.pos!=null
      &&assembly&&at.assembly===assembly&&/^[ACGT]{1,2}$/.test(alleles)
      ? [key(at.chrom,at.pos,at.ref,r.raw_genotype,r.depth,alleles)] : [];
  }));
  const records=new Map();
  for(const row of rows){
    const alleles=list(row.personal_alleles);
    if(alleles.every(base=>/^[ACGT]$/.test(base))
      &&selected.has(key(row.chrom,row.pos,row.ref,row.genotype,row.depth,alleles.join(''))))continue;
    const position=row.chrom&&row.pos!=null?`${row.chrom}:${row.pos}`:'—';
    const rsid=text(row.rsid), call=alleles.join(row.genotype?.includes('|')?'|':'/')||text(row.genotype);
    const protein=text(row.protein?.hgvs_p||row.protein?.kind);
    const id=JSON.stringify([position,rsid,call,row.depth,row.genotype_quality,protein]);
    records.set(id,{position,rsid,call,depth:row.depth,quality:row.genotype_quality,protein});
  }
  if(!records.size)return `<p>${esc(t('web.gene_card.region_no_calls'))}</p>`;
  const showProtein=[...records.values()].some(row=>row.protein);
  const columns=['position','region_genotype','region_depth','region_gq'].map(key=>t('web.gene_card.'+key));
  if(showProtein)columns.push(t('gene.protein_annotation'));
  return `<div class="gene-region-table"${records.size>8?` tabindex="0" role="region" aria-label="${esc(t('web.gene_card.reading'))}"`:""}><table class="cr-table cr-table--compact" data-gene-region-records><thead><tr>${columns.map(label=>`<th scope="col">${esc(label)}</th>`).join('')}</tr></thead><tbody>${[...records.values()].map(row=>
    `<tr><th scope="row">${esc(row.position)}${row.rsid?`<br>${esc(row.rsid)}`:''}</th><td>${esc(row.call||'—')}</td><td>${row.depth==null?'—':esc(row.depth)+'×'}</td><td>${esc(row.quality??'—')}</td>${showProtein?`<td>${esc(row.protein||'—')}</td>`:''}</tr>`).join('')}</tbody></table></div>`;
}
function geneFindingCards(hit,options={}){
  const rows=hit.gene_contexts?.length?hit.gene_contexts:[{gene:hit.gene||'',reference_context:hit.reference_context}];
  return rows.map(row=>geneDisplayCard({...hit,...row,genotype:hit.genotype,personal_context:hit.personal_context,
    clnsig:hit.clnsig,disease:hit.disease||hit.clndn,review:hit.review,review_confidence:hit.review_confidence},options)).join('');
}
function geneReferenceExtras(p){
  const summaries=typeof p.interpretation?.summary==='object'?p.interpretation.summary:typeof p.text==='object'?p.text:{};
  return ['het','hom','hemi'].filter(key=>summaries[key]).map(key=>`<p><b>${esc(t('panel.state.'+key))}</b>: ${esc(summaries[key])}</p>`).join('')
    +(p.expect?`<p>${esc(t('panel.expect',{marker:p.expect.marker||'—',direction:t('system.panel.dir.'+(p.expect.direction||'lower')),note:p.expect.note||'—'}))}</p>`:'')
    +(p.effect_size?`<p>${esc(t('panel.effect',{effect:p.effect_size}))}</p>`:'')
    +(p.source?`<p class="cr-caption">${esc(t('panel.source_row',{source:p.source,study:p.study||'—'}))}</p>`:'')
    +(p.disposition?`<p>${esc(t('panel.intake.'+p.disposition))}${p.reason?' — '+esc(p.reason):''}</p>`:'')
    +(p.signature?`<p class="cr-caption">${esc(t('panel.signed.'+p.signature,{on:fmtDate(p.signed_on)||'—',curated:fmtDate(p.curated_on)||'—'}))}</p>`:'');
}
function mitochondrialCard(variant, options={}){
  const c=object(variant.clinvar), ref=object(options.referenceContext || variant.reference_context);
  const gene=options.gene||c.gene||'';
  const position='m.'+text(variant.position)+text(variant.ref)+'>'+text(variant.alt);
  const fraction=Number.isFinite(variant.fraction)
    ? new Intl.NumberFormat(options.language||'en',{style:'percent',maximumFractionDigits:2}).format(variant.fraction) : '—';
  const strands=[variant.forward_alt,variant.reverse_alt,variant.depth].every(Number.isFinite)
    ? t('mt.strand_reads',{alt:variant.forward_alt+variant.reverse_alt,depth:variant.depth,forward:variant.forward_alt,reverse:variant.reverse_alt}) : '';
  const sources=unique([...(list(options.sources)),...list(variant.evidence?.curated_sources).flatMap(row=>list(row.sources)),
    /^\d+$/.test(text(c.id))?'https://www.ncbi.nlm.nih.gov/clinvar/variation/'+c.id+'/':'']);
  return geneDisplayCard({gene,hgvs:position,reference_context:options.summary?{...ref,variant_context:options.summary,variant_status:"described"}:ref,
    classification:c.label||c.classification,review:c.review_label,stars:c.stars,level:options.level,
    reading_note:[variant.label,strands].filter(Boolean).join(' · ')},
    {assessment:t('mt.overview.read_fraction',{fraction}),assessmentKind:'mitochondrial',
      contextHtml:options.contextHtml||'',
      annotationHtml:sources.filter(url=>/^https:\/\//.test(url)).map(url=>'<p><a class="cr-source" href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">'+esc(url)+'</a></p>').join(''),
      limitationTexts:[variant.discuss?t('mt.review_candidate'):'',options.statusText,!c.label&&!c.classification?options.classificationNote:'']});
}
    return Object.freeze({reading:row=>readingLabel(row,t),render:geneDisplayCard, mitochondrial:mitochondrialCard, positions:genePositionCards, regionRows:geneRegionRows, findings:geneFindingCards,
      referenceExtras:geneReferenceExtras, reference:referenceContextHtml,
      mechanism:mechanismHtml, preview:geneticPreviewHtml, brief:geneticBriefHtml,
      knowledge:value=>renderKnowledge(value,{t,escape:esc,register:getRegister()})});
  }

  const api = {project, readingLabel, render:renderCard, renderModel, renderKnowledge, groupAssertions, cardCaveat, cautionMechanismInCard, create};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.ScholionGeneCards = api;
}(typeof globalThis !== 'undefined' ? globalThis : this));
