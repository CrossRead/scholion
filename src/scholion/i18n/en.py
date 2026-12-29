"""English messages — the reference catalogue.

This file is the source of truth for *which keys exist*. Every other catalogue is
checked against it: a key here and missing there is a defect, and a key there
that is absent here is dead weight left over from a rename.

Conventions, so that the file stays readable at a thousand entries:

  * keys read `screen.fragment` — `overview.title`, `genome.connected`;
  * plural forms end in `.one` / `.few` / `.many` and always take `{n}`;
  * placeholders are named, never positional: `{value}` survives a sentence
    being reordered by a translator, `{0}` does not;
  * no key holds a whole paragraph glued from fragments. A sentence that has to
    be assembled in code cannot be reordered for another language, and word
    order is the first thing that changes between English and Russian.

Three namespaces share the file, and the prefix says who prints the phrase:

  * no prefix — the reports: the CLI, the skill and the Ouroboros plugin print
    them through `format.py`;
  * `web.…` — the labels of the local web page. It fetches the whole catalogue
    from `GET /api/i18n` and looks keys up with a `t()` of its own, so a phrase
    cannot exist in a tab and be missing from a report;
  * `server.…` — what the local server answers a request with, plus the lines it
    prints into the console it was started from.

A handful of `web.…` values are not text at all but MATCH lists — the labels as
they arrive from the profile, which the page groups rows by. They are marked
where they stand and read identically in every language on purpose: translating
them would break the grouping rather than the wording.
"""
from __future__ import annotations

MESSAGES = {
    "prs.matched.refresh": "PGS000319 can be checked using the rows already scored. The first calculation downloads a public reference dataset (about 290 MB).",
    "prs.matched.result.one": "about P{rank} across {rows} scored row",
    "prs.matched.result.few": "about P{rank} across {rows} scored rows",
    "prs.matched.result.many": "about P{rank} across {rows} scored rows",
    "prs.matched.reference": "The same rows were scored in men of European ancestry. Reference group size: {n}. The percentile describes rank within this group. It does not estimate an individual probability of death or lifespan.",
    "prs.matched.unstable": "The rank varies too much on the available rows to report a percentile.",
    "prs.matched.reference_unavailable": "The verified reference group is unavailable. Retry the calculation when its data are accessible.",
    "system.membership.reason": "Why this gene is in this system",
    'gene_review.title': "Gene review table",
    'gene_review.sheet': "Gene review",
    'gene_review.systems': "Systems",
    'gene_review.gene': "Gene",
    'gene_review.variant': "Variant",
    'gene_review.studied': "Studied allele or comparison",
    'gene_review.reading': "Your genotype",
    'gene_review.quality': "Reading quality",
    'gene_review.match': "Your result for the studied variant",
    'gene_review.meaning': "What is known about the studied variant",
    'gene_review.labs': "Related measurements",
    'gene_review.evidence': "Scholion · evidence type",
    'gene_review.sources': "Sources and review date",
    'gene_review.clinvar': "ClinVar · variant classification",
    'gene_review.gencc': "GenCC · gene–disease validity",
    'gene_review.snapshot': "GenCC snapshot {date}",
    'gene_review.clinical': "Clinical classification",
    'gene_review.association': "Research association",
    'gene_review.molecular': "Molecular study",
    'gene_review.confirmed': "Confirmed reading",
    'gene_review.unconfirmed': "Comparison unavailable",
    'gene_review.no_frame': "Study allele frame not verified",
    'gene_review.review': "Source review required",
    'gene_review.no_reading': "No confirmed genotype",
    'gene_review.missing_row': "No explicit genotype at this position",
    'gene_review.explicit_reference': "Reference confirmed by a call",
    'gene_review.vcf_call': "Called from VCF",
    'gene_review.study_frame': "in study notation",
    'gene_review.transcript': "transcript",
    'gene_review.allele_absent': "Allele {allele} was not detected",
    'gene_review.allele_one': "1 copy of allele {allele} detected",
    'gene_review.allele_two': "2 copies of allele {allele} detected",
    'gene_review.checked': "Reviewed {date}",
    'gene_review.selection': "Variants from a clinician's review list. The first column shows the related Scholion systems and can be used to filter the Excel table.",
    'gene_review.system_comparison': "Source comparison — {allele}. {match}.",
    'gene_review.study_sources': "Sources for this comparison",
    'gene_review.measurement_context': "Measurements for context",
    'gene_review.discuss_option': "Possible option to discuss with your clinician",
    'gene_review.option_evidence.guideline': "Clinical guidance under the stated conditions",
    'gene_review.option_evidence.research': "Research evidence for discussion",
    'gene_review.study_group': "Your genotype matches the {genotype} study group",
    'gene_review.outside_study_groups': "Your genotype was outside the groups compared",
    'gene_review.notice': "Study comparisons describe their original populations or models. Measurements are shown alongside for discussion. Allele copies do not determine the size of a personal effect.",
    'gene_review.unknown': "No reviewed rows for",
    'gene_review.filter': "Genes or rsIDs, separated by commas",
    'gene_review.show': "Show table",
    'gene_review.download': "Download Excel",
    'gene_review.failed': "Could not load the gene review table",
    'genotype_reference.vcf': 'Alleles from the verified original VCF record',
    'genotype_reference.finding': 'Alleles recorded in the saved finding',
    'genotype_reference.position': 'Genomic position: {position}',
    'genotype_reference.record': 'Variant record (dbSNP)',
    'genotype_reference.unavailable': 'A verified reference allele set is unavailable for this position.',
    'genotype_reference.depth_unknown': 'Read depth is not recorded.',
    'genotype_reference.quality': 'Genotype quality (GQ): {value}',
    'genotype_reference.resolved_position': 'Alleles of the verified genomic position',
    'genotype_reference.mapped_vcf': 'Original VCF record at a position from the retained variant map',
    'genotype_reference.title': 'Genotype reference',
    'genotype_reference.reference_homozygous': 'reference homozygote',
    'genotype_reference.alternative_homozygous': 'alternative homozygote',
    'genotype_reference.heterozygous': 'heterozygote',
    'genotype_reference.notice': 'Sequence reference, not a normal range. Alternative copies do not establish the direction or maximum size of an effect.',
    'genotype_reference.ploidy': 'Examples show two gene copies. A one-copy reading is hemizygous or haploid; it is not a diploid homozygote.',
    'genotype_reference.catalogue': 'Alleles from the retained public position catalogue',
    'genotype_reference.check_unknown': 'The exact record verification date is not recorded; source review is due.',
    'genotype_reference.hypothetical': 'Conditional study descriptions for the genotypes below; these are not additional readings of this person.',
    'genotype_reference.studies': 'What the studied genotypes mean',
    'genotype_reference.scenario': 'If the genotype is {genotype}',
    'meaning.association': 'Your {genotype} reading contains the studied allele {allele}. A possible tendency to consider: {summary}',
    'meaning.absent': 'Your {genotype} reading does not contain allele {allele}. The study describes: {summary} This particular allele-associated tendency is not indicated; its absence does not establish the opposite effect.',
    'finding.alleles_unresolved': 'Exact alleles could not be established',
    'finding.raw_genotype': 'VCF genotype: {value}',
    'web.clinvar.loaded_count': 'Showing {shown} of {total} findings.',
    'web.clinvar.show_all': 'Show remaining findings',
    "web.gene_card.no_call": "No reading",
    "store.source_patient_conflict": "This source belongs to another patient profile. Choose the file or folder for the current patient.",
    "meaning.personal": 'What this may mean for you',
    "meaning.study": 'What the study found',
    "meaning.reference": 'About this variant',
    'prs.applicability.no_evaluation': 'The reviewed catalogue has no evaluation record for this model.',
    'prs.applicability.evaluation_ancestry_unknown': 'Evaluation records exist, but their population ancestry is not sufficiently specified.',
    'prs.applicability.eval.overlap': 'Evaluation in {groups}; overlap with model development may inflate performance.',
    'prs.applicability.eval.ancestry_incomplete': 'Evaluation with incomplete ancestry information: {groups}.',
    'prs.applicability.group.ASN': 'Asian ancestry, not further specified',
    'prs.applicability.group.NR': 'Not reported',
    'prs.applicability.group.OTH': 'Other ancestry',
    'tool.sch_mitochondria.param.cancel': 'Request cancellation of the running analysis; retain any saved result.',
    'mt.annotation_stale': 'The local ClinVar snapshot changed. Update the annotations using the saved variants.',
    'mt.annotation_refresh': 'Update ClinVar annotations',
    'mt.annotation_confirm': 'Update annotations from the local ClinVar snapshot using the saved variants?',
    'mt.status.annotation_failed': 'The local ClinVar snapshot could not be verified. The previous report was retained.',
    'mt.status.annotations_updated': 'The ClinVar annotations were updated from the saved variants.',
    'prs.applicability.independence.reported_independent': 'Independent sample reported by the source',
    'prs.applicability.independence.heldout': 'Internal validation using held-out samples',
    'prs.applicability.independence.overlap_possible': 'Possible overlap with development samples',
    'prs.applicability.independence.not_established': 'Independence from development samples is unconfirmed',
    'mt.stage.saving': 'Verifying inputs and saving',
    'mt.stage.annotation': 'Matching local ClinVar annotations',
    'mt.stage.lineage': 'Comparing maternal lineages',
    'mt.stage.reads': 'Checking read fractions and coverage',
    'mt.stage.variants': 'Calling mitochondrial variants',
    'mt.stage.extract': 'Reading mitochondrial alignment',
    'mt.stage.reference': 'Checking reference and input',
    'mt.cancelling': 'Stopping the analysis…',
    'mt.cancel': 'Stop analysis',
    'mt.status.cancelled': 'Analysis stopped. The previously saved result was retained.',
    'mt.status.busy': 'An analysis is already running for this profile.',
    'mt.status.running': 'The mitochondrial analysis is running.',
    'radar.domain.mitochondria': 'Mitochondria',
    'system.context_score': 'Available observations are shown separately; they do not form a validated mitochondrial health or age score.',
    'system.labs.context': 'Available measurements: {measured}. These are clinical context, not a required testing panel.',
    'system.dynamics.context': 'Annual changes are shown with each available measurement.',
    'system.level.context': 'Clinical context',
    'web.status.context': 'Clinical context',
    'mt.system.title': 'Mitochondria and your recorded health context',
    'mt.system.saved': 'The saved mitochondrial analysis is available. Its variants are considered alongside existing observations.',
    'mt.system.not_analyzed': 'A mitochondrial BAM analysis is not recorded. Existing laboratory and lifestyle observations remain available.',
    'mt.system.open': 'Open mtDNA readings and quality',
    'mt.system.open_system': 'Open the Mitochondria System',
    'mt.system.limit': 'A read fraction belongs to the sampled DNA, not the whole body. A matching laboratory result does not establish a mitochondrial cause; a normal result remains normal.',
    'mt.system.anamnesis': 'Recorded responses and reviewed notes are retained as testimony. An unrecorded symptom or family history is not a negative finding.',
    'mt.system.context': 'Recorded lifestyle and responses',
    'mt.system.readings': 'Saved variants: {n}; maternal lineage: {group}.',
    'mt.system.match.unconfirmed': 'The reading or its current source is not confirmed. This reference context does not establish a personal finding.',
    'mt.system.match.observations': 'The available measurements are shown below. Symptoms, treatment timing and alternative causes remain part of the clinical assessment.',
    'mt.system.match.reference': 'The variant has reference context. The recorded data shown here do not establish the associated condition.',
    'mt.system.path.mtrnr1': 'MT-RNR1 and aminoglycoside hearing risk',
    'mt.system.meaning.mtrnr1': 'This exact allele has aminoglycoside ototoxicity guidance. A confirmed finding should be discussed when selecting an aminoglycoside, taking route and exposure into account. No safe heteroplasmy threshold is established. This is not an instruction to stop treatment.',
    'mt.system.path.mttl1': 'MT-TL1, glucose regulation and hearing',
    'mt.system.meaning.mttl1': 'm.3243A>G can affect mitochondrial translation and occurs in a spectrum including diabetes and hearing loss. Glycaemic history and beta-cell context help frame the question; treatment, body composition and common metabolic causes also matter. The allele alone does not identify a syndrome.',
    'mt.system.path.lhon': 'Respiratory-chain variants and optic nerve function',
    'mt.system.meaning.lhon': 'This is a recognised LHON-associated allele. Visual history and ophthalmic findings matter; smoking exposure is relevant when recorded. Penetrance is incomplete, including in homoplasmy. Routine normal blood tests do not exclude optic nerve disease.',
    'mt.system.path.mttk': 'MT-TK and neuromuscular context',
    'mt.system.meaning.mttk': 'm.8344A>G affects mitochondrial transfer RNA and is associated with the MERRF spectrum. Neurological findings and muscle symptoms are more informative than nonspecific fatigue. CK/LDH are context only; normal CK does not exclude mitochondrial myopathy.',
    'mt.system.path.mtatp6': 'MT-ATP6 and neurological function',
    'mt.system.meaning.mtatp6': 'This allele affects ATP synthase and is associated with the NARP/Leigh spectrum. Recorded neuropathy, ataxia and retinal findings are relevant. Variant fraction alone does not establish a diagnosis or quantify energy production.',

    "mt.bam_path": "Path to the local BAM file",
    "mt.attach_bam": "Connect BAM",
    "mt.review_candidate": "Discuss with a clinician",
    "tool.sch_mitochondria.title": "Mitochondrial DNA analysis",
    "mt.clinvar.stars": "ClinVar review {stars}★",
    'mt.title': 'Mitochondria',
    'mt.intro': 'Maternal lineage, mitochondrial DNA variants and the quality of the reads supporting them.',
    'mt.status.ready': 'The indexed alignment and local analysis tools are available.',
    'mt.status.analyzed': 'The mitochondrial analysis is saved.',
    'mt.status.needs_bam': 'Connect a local BAM or CRAM alignment to run this analysis. A variant-only VCF cannot establish read fractions or coverage.',
    "mt.status.needs_index": "The alignment needs a current BAI, CSI or CRAI index.",
    "mt.status.needs_reference": "CRAM requires the indexed reference FASTA used to encode it.",
    'mt.status.needs_tools': 'Local tools are required for this analysis.',
    'mt.status.reference_mismatch': 'The alignment and mitochondrial reference could not be matched to rCRS (NC_012920.1).',
    'mt.status.multiple_samples': 'This alignment names more than one sample. Supply an alignment for one sample.',
    'mt.status.no_reads': 'The alignment has no usable mitochondrial reads at the configured quality thresholds.',
    'mt.status.tool_failed': 'A local analysis tool failed or exceeded its time limit. Any earlier result was retained.',
    'mt.status.unreadable': 'The BAM, its index or the analysis data could not be read.',
    'mt.status.source_changed': 'The alignment, analysis method or annotation source changed. Review the available action and confirm it again.',
    'mt.missing': 'Required locally: {items}',
    'mt.stale': 'The saved result predates a change to the alignment, analysis method or annotations. Its recorded values are retained.',
    'mt.lineage': 'Maternal lineage',
    'mt.lineage_value': 'Estimated haplogroup: {group}',
    'mt.lineage_unresolved': 'undetermined',
    'mt.haplogroup.classified': 'The tree was matched using well-read positions and their predominant alleles.',
    'mt.haplogroup.ambiguous': 'More than one lineage matched equally well.',
    'mt.haplogroup.insufficient_coverage': 'Too few positions had adequate depth and a clear predominant allele for classification.',
    'mt.quality': 'Reading quality',
    'mt.quality_value': '{covered} of {total} positions at ≥{minimum}×. Median depth {median}×.',
    'mt.quality_detail': 'Longest interval below the depth threshold: {gap} bases. Base quality ≥{baseq}, mapping quality ≥{mapq}.',
    'mt.reference.md5': 'The BAM header checksum matches the mitochondrial reference.',
    'mt.reference.length_and_assembly': 'The mitochondrial contig length matches and the nuclear header is consistent with GRCh37 or GRCh38. The BAM has no mitochondrial checksum.',
    'mt.variants': 'Observed variants',
    'mt.variant_column': 'Variant',
    'mt.fraction_column': 'Allele fraction',
    'mt.support_column': 'Supporting reads',
    'mt.annotation_column': 'Assessment and ClinVar',
    'mt.strand_reads': '{alt} / {depth} · forward {forward}, reverse {reverse}',
    'mt.variant.supported': 'Supported by both strands and the variant caller',
    'mt.variant.uncertain': 'Uncertain reading',
    'mt.variant.technical_indel': 'Insertion or deletion candidate from read alignment',
    'mt.variant_none': 'No variants met the reporting criteria in usable positions.',
    'mt.variant_threshold': 'Reporting starts at {fraction}% with depth ≥{depth}×. Some calls below that fraction are shown as uncertain when detected by the caller.',
    'mt.clinvar.matched_locally': 'ClinVar annotations use the exact allele from the local snapshot.',
    'mt.clinvar.unavailable': 'No local ClinVar snapshot is connected.',
    'mt.clinvar.unverified': 'The local ClinVar snapshot could not be verified for allele matching.',
    'mt.clinvar.date': 'ClinVar snapshot: {date}',
    'mt.run': 'Analyze BAM',
    'mt.running': 'Analyzing mitochondrial reads. This can take a few minutes.',
    'mt.confirm': 'Analyze the selected BAM locally and save the mitochondrial report in this profile?',
    'mt.setup': 'Local tool setup',
    'mt.setup_hint': 'Install Java, samtools and the Scholion genome extra. On Windows, run the analysis in a Linux environment with these tools. In the data directory create mtDNA-tools with mutserve.jar, haplogrep3.jar and the unpacked rCRS tree in tree/. You can specify another directory with SCHOLION_MTDNA_TOOLS.',
    'mt.meaning': 'How to use this result',
    'mt.limit.lineage': 'The haplogroup describes maternal ancestry. It does not estimate health or disease risk.',
    'mt.limit.fraction': 'The fraction describes reads from this sample. The proportion of mitochondrial DNA carrying a variant can differ between tissues and over time.',
    'mt.limit.clinical': 'For a possible health finding, use the exact allele, the quality and fraction of its reads, the sampled tissue and clinical context together. An annotation alone cannot establish a diagnosis.',
    'mt.limit.scope': 'This screen covers short sequence changes in usable reads. It cannot rule out variants below its thresholds, distinguish all nuclear copies of mitochondrial sequence, or assess large deletions or mitochondrial DNA copy number.',
    'tool.sch_mitochondria.description': 'Read the saved local mitochondrial analysis or preview BAM prerequisites. Start and save only with confirm=true after the person explicitly agrees. The report separates maternal lineage, variant read fractions, reading quality and ClinVar annotation.',
    'tool.sch_mitochondria.param.confirm': 'true only after the person explicitly agreed to run and save the mitochondrial BAM analysis',

    'web.visit.drug': 'Medicine or supplement',
    'web.visit.dose': 'Recorded dose',
    'web.visit.since': 'Since',

    'web.phenotype.period_scope': 'Period for the table below',
    'web.phenotype.period_help': 'Switches the observation window in the phenotype table. System insights retain their year, quarter and month comparisons.',
    'web.period.365': 'Year',
    'web.period.90': 'Quarter',
    'web.period.30': 'Month',
    'web.goal.charts_open': 'Explore detailed charts',
    'web.insight.loading': 'Comparing measurements, treatment and genetic context…',
    'web.visit.conclusion': 'Finding',
    'web.visit.support': 'Supporting observations',
    'web.visit.agenda': 'Discussion by system',
    'web.visit.rx_section': 'Current treatment',
    'web.visit.questions_section': 'Questions to decide together',
    'web.body.systems_h': 'Body systems',

    'insight.context.system_match': '{system}: genetics and laboratory findings',
    'insight.context.note': 'Profile note reviewed on {date}: {text}',
    'insight.context.coincides': 'During the laboratory observation period, {name} also changed: {before} → {after} {unit} ({start}–{end}). This temporal overlap does not establish the cause of either change.',
    'insight.kind.genetic_phenotype': '{name}: genetic association and laboratory finding',
    'insight.context.concordant': '{gene} {rsid} (Scholion {level}): {marker} is {value} {unit} ({date}), outside its reference range in the direction associated with this variant. This is consistent with the predisposition, but does not establish the cause.',
    'insight.context.within': '{gene} {rsid} (Scholion {level}): {marker} is {value} {unit} ({date}), within its recorded range. The predisposition does not mean that an abnormality must be present.',
    'insight.context.different_direction': '{gene} {rsid} (Scholion {level}): {marker} is {value} {unit} ({date}); the abnormality is in a different direction from this association. This variant does not explain that result.',
    'insight.context.question': 'For {system}, does the combination of the measured abnormality, genetic association, current treatment and recorded lifestyle affect the existing support plan?',
    'insight.context.notice': 'Genetics describes a background predisposition. Treatment timing and lifestyle observations are considered alongside it; they do not by themselves establish what caused a change or justify additional testing.',
    'insight.context.title': 'Genetics and lifestyle',
    'insight.context.lifestyle': 'Recorded lifestyle context',
    'insight.context.lifestyle_value': '{name}: {value} {unit} · {date} · {source}',
    'insight.window.365': 'Year · long term',
    'insight.window.90': 'Quarter · forming',
    'insight.window.30': 'Month · forming',
    'insight.window_direction': '{window}: {direction}',
    'insight.arrow.up': 'rising',
    'insight.arrow.down': 'falling',
    'insight.forming_short': 'A recent direction is forming.',
    'insight.chart.range': 'Recorded bounds',
    'insight.chart.readings': 'Readings: {n} · {unit}',
    'insight.latest_within': 'Latest measurement within the recorded range.',
    'insight.one_reading': 'One recorded measurement',
    'insight.no_readings': '—',

    'insight.long_direction.up': 'an upward direction over the year',
    'insight.long_direction.down': 'a downward direction over the year',
    'insight.latest_outside': 'The latest value remains outside the recorded bounds.',

    'visit.full_print': 'Print all supporting details',
    'insight.forming': 'A long-term direction is forming.',
    'insight.system.reported': 'reported changes',
    'insight.kind.reported_response': 'Reported changes: {name}',
    'response.title': 'Record a change in how you feel',
    'response.help': 'Record what changed in symptoms, everyday function or tolerability, in your own words. Measurements are not required.',
    'response.invalid': 'Provide a past or current date, a system, an aspect, a direction and your own description.',
    'response.system': 'Body system',
    'response.medication': 'Treatment, if related (name as recorded)',
    'response.aspect': 'What changed',
    'response.change': 'Your observation',
    'response.note': 'Describe what you noticed',
    'response.aspect.symptom': 'symptoms',
    'response.aspect.function': 'everyday function',
    'response.aspect.tolerability': 'tolerability',
    'response.change.better': 'better',
    'response.change.worse': 'worse',
    'response.change.unchanged': 'no change noticed',
    'response.change.mixed': 'mixed changes',
    'response.report': 'Patient report, {date}: {aspect} — {change}. “{note}”',
    'response.during': 'Recorded during {drug}. This does not establish a treatment effect.',
    'response.linked': 'The person linked this observation to {drug}; the timing of use is not confirmed.',
    'response.divergent': 'Reported changes and measured direction differ; review them together.',
    'response.question': 'How do the reported changes in {system} relate to measurements and treatment tolerability?',
    'tool.sch_focus_log.param.response_system': 'The body-system key explicitly selected by the person; only record their testimony, never infer response.',
    'tool.sch_focus_log.param.response_medication': 'Optional recorded medication name explicitly linked by the person.',
    'tool.sch_focus_log.param.response_aspect': 'symptom, function or tolerability, as stated by the person.',
    'tool.sch_focus_log.param.response_change': 'better, worse, unchanged or mixed, as stated by the person. Keep their exact words in note.',

    'insight.change_neutral': '{name}: {direction}. Period medians: {before} → {after} {unit}.',
    'insight.rx.system_temporal_only': '{drug}: observations in the same system changed after the recorded start. A treatment effect is not established.',
    'insight.rx.no_marker': '{drug}: no monitored marker is recorded for this course; treatment response has not been assessed.',
    'insight.basis.category': 'Desirable range stated by the laboratory',
    'insight.basis.consensus': 'Agreement across all recorded ranges ({basis})',
    'insight.direction.reason.measurement_unverified': 'A measurement has not been verified against its laboratory report or cannot be compared.',
    'insight.direction.reason.no_target': 'No documented target or comparable reference range covers all measurements.',
    'insight.direction.reason.reference_changed': 'The recorded reference ranges give different directions of change.',
    'insight.direction.reason.category_unsupported': 'The laboratory categories do not establish one comparable desirable range.',
    'insight.direction.reason.unit_conflict': 'The recorded goal and measurement have different units.',
    'insight.direction.reason.invalid_bounds': 'The recorded bounds are incomplete or inconsistent.',
    'insight.direction.reason.overlapping_ranges': 'Measurements before and after the course overlap; a distinct change is not established.',
    'insight.latest_above': 'The latest measurement remains above the recorded range.',
    'insight.latest_below': 'The latest measurement remains below the recorded range.',
    'insight.basis.target': 'recorded target',
    'insight.basis.reference': 'laboratory range',
    'insight.basis.unknown': 'no directional criterion recorded',
    'insight.direction.toward.reference': 'Moving closer to the laboratory reference range',
    'insight.direction.away.reference': 'Moving farther from the laboratory reference range',
    'insight.direction.toward.category': 'Moving closer to the desirable range on the laboratory report',
    'insight.direction.away.category': 'Moving farther from the desirable range on the laboratory report',
    'insight.direction.toward.target': 'Moving closer to the recorded clinician target',
    'insight.direction.away.target': 'Moving farther from the recorded clinician target',
    'insight.direction.toward': 'closer to the {basis}',
    'insight.direction.away': 'farther from the {basis}',
    'insight.direction.within': 'both period medians within the {basis}',
    'insight.direction.unchanged': 'distance from the {basis} unchanged',
    'insight.direction.unclassified': 'a change is observed; benefit or harm is not established',
    'insight.change_line': '{name}: {direction}. Period medians: {before} → {after} {unit}; {meaning}.',
    'insight.latest_reversal': 'The latest reading moves back away from the target/range.',
    'insight.system.mixed': 'changes in different directions',
    'insight.system.toward': 'moving toward targets or ranges',
    'insight.system.away': 'moving away from targets or ranges',
    'insight.system.observed': 'changes over time',
    'insight.rx.no_start': '{drug}: the start of actual use is not dated; treatment response cannot be compared.',
    'insight.rx.no_baseline': '{drug}: there are not enough comparable measurements of the monitored markers before and during use to assess response.',
    'insight.rx.temporal_only': '{drug}: measurements before and during use can be compared. Other causes of change remain possible.',
    'insight.rx_pair': '{name}, before → during treatment: {before} → {after} {unit}; {meaning}.',
    'insight.question.mixed': '{system}: which changes matter for the treatment goal, and which need checking?',
    'insight.question.toward': '{system}: does the movement toward the recorded target/range match the intended treatment response?',
    'insight.question.away': '{system}: what could explain movement away from the recorded target/range, and how should it be checked?',
    'insight.question.observed': '{system}: do these changes matter for the current treatment goal?',
    'insight.question.treatment': 'Which marker, target and follow-up date should be used to assess the current treatment?',
    'visit.questions': 'Questions for this visit',
    'visit.year': 'System review · last 12 months',
    'visit.rx_history': 'Completed or paused courses',
    'visit.summary_heading': 'Visit brief',
    'visit.summary_counts': 'System topics: {systems}. Current prescriptions: {medications}. Recorded overdue checks: {controls}.',
    'insight.annual_scope': 'Year: long-term direction. Quarter and month: emerging changes where comparable measurements are available.',
    'insight.more_evidence': 'All findings and evidence',

    'insight.latest_observation': 'Last value in this series: {value} {unit} ({date}).',
    'insight.treatment_context_ended': 'Completed course in this period: {name}, {start} — {end}.',
    'insight.period_dates': 'Early observations: {a}; later observations: {b}.',
    'insight.treatment_context': "Recorded treatment in this period: {name}, {start} — {end}.",
    'insight.ongoing': "current",
    'insight.repeated_fold': "Repeated deviations ({n})",
    'insight.period_shift_summary_means': "{name}: early → later median of monthly means: {before} → {after} {unit}; months: {n}, {start} — {end}.",

    'insight.panel_changes': "Changes over time · {name}",
    'insight.panel_repeated': "Repeated findings · {name}",
    'insight.kind.period_shift': "{name}: later readings differ from earlier readings",
    'insight.period_shift_summary': "{name}: early → later median: {before} → {after} {unit}; readings: {n}, {start} — {end}.",
    'insight.repeated_summary': "{name}: outside the interval on {start} and {end}.",
    'insight.limit.descriptive_periods': "A descriptive comparison of recorded observations over the stated window; no clinical significance or treatment effect is inferred.",
    'insight.observations': "All individual observations ({n})",
    'insight.highlights_empty': "No supported longitudinal or combined finding is available yet. Individual results remain below and in Labs.",
    'insight.panel_open': "Compare the panel history",
    'insight.period_ranges': "Early range {a} ({na} readings); late range {b} ({nb} readings).",
    'treatment.history_controls': "Monitoring for completed prescriptions",

    "tool.sch_insight_snapshot.title": 'Review history',
    'insight.coverage': '{date}: {n}/{days} days · SD {sd}',
    'insight.mdd': 'Estimated detectable difference: {value}',
    'insight.reading_unverified': 'Saved genotype; the reading has not been confirmed by the available source.',
    'insight.method_unknown': 'The measurement method is not recorded; comparability cannot be fully checked.',
    'insight.period_observations': 'Recorded observations',
    'insight.no_change_estimate': 'The available observations do not establish a distinguishable change.',

    'insight.kind.pgs_phenotype': '{name}: the measured result and its polygenic score agree in direction',
    'insight.delta': 'Observed change',
    'insight.pgs': '{model}: P{value} within {population}',
    "tool.sch_overview.param.agenda_ids": 'Comma-separated feed item IDs for the visit agenda; omitted means all current items.',
    'tool.sch_insight_snapshot.description': 'Preview changes since the last local review. Save only after the person asks, passing the preview fingerprint as confirm. Never creates measurements or recomputes genomes.',
    'tool.sch_insight_snapshot.param.confirm': 'Fingerprint returned by preview; omit to read without writing.',
    'tool.sch_overview.param.period': 'Observation window: 30, 90 or 365 days.',
    'insight.title': 'What needs attention',
    'insight.empty': 'No supported attention signals in the available data.',
    'insight.details': 'Facts and sources',
    'insight.more': 'Show all ({n})',
    'insight.period': 'Observation window (days): {n}',
    'insight.open': 'Open details',
    'insight.kind.clinical_threshold': '{name}: clinical threshold crossed',
    'insight.kind.abnormal': '{name}: outside the reference interval',
    'insight.kind.repeated_abnormal': '{name}: deviation repeated on separate draws',
    'insight.kind.lab_change': '{name}: change exceeds variation estimated from history',
    'insight.kind.goal_toward': '{name}: moving towards the recorded target',
    'insight.kind.goal_away': '{name}: moving away from the recorded target',
    'insight.kind.prescription_genotype': '{name}: the genotype matters for this prescription',
    'insight.kind.overdue_control': '{name}: planned follow-up is overdue',
    'insight.kind.wearable_change': '{name}: a supported change between recorded periods',
    'insight.kind.planned_test': '{name}',
    'insight.priority.0': 'Existing clinical rule',
    'insight.priority.1': 'Recorded follow-up plan',
    'insight.priority.2': 'Measured deviation',
    'insight.priority.3': 'Observed change',
    'insight.priority.4': 'Existing test proposal',
    'insight.limit.own_history_variation': 'Variation is estimated from your history and may include real changes.',
    'insight.limit.not_clinical_significance': 'A measurable change does not by itself establish a clinical effect or its cause.',
    'insight.limit.independent_days_assumed': 'The uncertainty estimate assumes independent daily observations.',
    'insight.limit.nonoverlapping_median_intervals': 'The recorded median intervals do not overlap.',
    'insight.save': 'Save this review',
    'insight.saved': 'Review saved locally.',
    'insight.changed': 'Data changed; review the refreshed result before saving.',
    'insight.history': 'Changes since the saved review',
    'insight.no_history': 'No previous review has been saved.',
    'insight.diff.new': 'New',
    'insight.diff.changed': 'Changed',
    'insight.diff.unchanged': 'Still present',
    'insight.diff.resolved': 'Latest comparable observation is within range',
    'insight.diff.withdrawn': 'Previous interpretation withdrawn',
    'insight.diff.unavailable': 'No longer supported by the available current data',
    'insight.reason.data': 'Input observations changed',
    'insight.reason.rules': 'Rule or knowledge changed',
    'insight.reason.both': 'Observations and rules changed',
    'insight.reason.date': 'The evaluation date moved the observation window',
    'insight.reason.unknown': 'Reason cannot be established',
    'insight.agenda': 'Visit agenda',
    'insight.select': 'Include in the visit agenda',
    'insight.stat.mean': 'Period mean',
    'insight.stat.median': 'Period median',
    'insight.comparison_unavailable': 'Comparison not established',
    "labs.specimen_urine": "Urine",
    "labs.specimen_respiratory_swab": "Respiratory swab",
    "labs.specimen_unknown": "Specimen not recorded",
    "labs.method_pcr": "PCR",
    "labs.method_urinalysis": "Urinalysis",

    "tool.sch_ingest_labs.param.force": "Re-read previously imported forms after a recognition update. Existing numeric method/conflict rules still apply.",
    "ingest.observations_added": "Typed observations stored: {n}.",
    "ingest.observation_conflict": "Conflicting typed result for {key} at {date}: existing result retained; check the source forms.",

    "labs.observations": "Printed non-scalar results",
    "labs.observations_note": "Recognition rules are proposed. Result and reference are transcribed; no numeric trend or clinical verdict is inferred.",
    "labs.printed_reference": "Printed reference",

    "web.system.route_not_established": "No supported genetic interpretation for choosing a correction route.",
    "web.system.route_support": "Sources and result check",
    "web.system.med_no_class": "Class not recognised",
    "web.system.med_no_map": "Class recognised; system assignment not established",
    "web.system.med_unplaced": "System assignment not established · {n}",
    "web.system.med_class": "Recognised class",
    "web.system.med_dose": "Recorded dose / regimen",
    "web.system.med_name": "Prescription",
    "web.gen.col_confidence": "Confidence",
    "interpretation.automatic_count": "entries with insufficient evidence for a clinical conclusion: {n}",
    "interpretation.automatic_held": "Available interpretations are shown with their confidence levels.",
    "web.gen.context_reference": "Catalogue interpretation",
    "web.gen.context_lower": "Interpretation with limited confidence",
    "web.gen.context_details": "Details and sources",
    "web.gen.context_notice": "Interpretations carry Scholion confidence A–E. The letter opens the guide; a gene opens its panel reference. Confidence and limitations inform the clinician’s judgement.",
    "interpretation.summary": "Interpretation · Scholion {level}: {text}",
    "interpretation.notice": "This is the catalogue interpretation of the available reading, with its stated confidence; it does not establish a diagnosis or a treatment decision.",
    "interpretation.gaps": "Support gaps: {missing}. Consider these when assessing the interpretation.",
    "web.gen.col_reading": "Reading",
    "conclusion.withheld": "Support for an automatic conclusion is incomplete: missing {missing}. Reading status is retained.",
    "conclusion.missing.source_identifier": "an identifiable source or a suitable source passport",
    "conclusion.missing.mechanism": "a mechanism",
    "conclusion.missing.evidence_level": "evidence at level A or B",
    "conclusion.missing.parent_basis": "support for the parent interpretation",
    "conclusion.subclaim.expect": "Marker expectation",
    "conclusion.subclaim.route": "Intake route",
    "conclusion.subclaim.under_load": "Response under load",
    "conclusion.subclaim.next_step": "Proposed next step",
    "conclusion.withheld_count": "rows with incomplete support for an automatic conclusion: {n}; required source or mechanism missing",
    "conclusion.caution_level": "No prescribing interpretation: the evidence level is below B.",
    "conclusion.caution_header": "Genotype recorded; prescribing interpretation not available",
    "conclusion.caution_withheld_count": "Genotype-linked rules below B, shown as a count only: {n}",
    "screen.why.conclusion_basis": "required sources or mechanisms are missing",

    "treatment.title": "Treatment and measurements over time",
    "treatment.invalid_start": "The recorded start must be YYYY-MM-DD or YYYY-MM.",
    "treatment.invalid_plan": "A control needs a known marker, a valid day-by-day date window and its source. Nothing was saved.",
    "treatment.plan_hint": "Optional recorded control. All four fields are required; the same marker and window start update that control, other controls stay.",
    "treatment.marker": "Control marker key",
    "treatment.from": "Acceptable draw from",
    "treatment.due": "Control due by",
    "treatment.source": "Recorded plan source",
    "treatment.scope": "Recorded events, not an assessment of treatment response. An observation after a start does not establish an effect.",
    "treatment.intake_start": "Intake start",
    "treatment.intake_start_missing": "Exact intake start date not recorded",
    "treatment.scheme_date": "Prescription scheme date",
    "treatment.start": "Prescription start",
    "treatment.undated": "Start date not recorded or invalid",
    "treatment.overdue": "Control date passed — no matching draw recorded in this profile",
    "treatment.control": "{name} · {marker} · planned {start}–{due}",
    "treatment.plan_source": "Plan source: {source}",
    "treatment.unresolved": "Monitoring text has no usable recorded date window; no deadline inferred.",
    "treatment.status.recorded": "Draw recorded; clinical review still needed",
    "treatment.status.scheduled": "Scheduled",
    "treatment.status.inactive": "Prescription not current",
    "treatment.status.overdue": "Control date passed; no matching draw recorded",
    "treatment.status.unresolved": "Plan needs clarification",

    # ── overview ─────────────────────────────────────────────────────────
    "overview.title": "**Overview.**",
    "overview.counts": "markers: {total}; current abnormalities: {abnormal}",
    "overview.stale_note": " (plus {n} older than 12 months — not a current status)",
    "overview.high": "**Above range ({n}):**",
    "overview.low": "**Below range ({n}):**",
    "overview.suggestions": "**Test proposals and unresolved candidates:** {n} item(s)",
    "overview.suggestions_priority": ", {n} of them a priority",
    "overview.genome": "**Genome:** {state}",
    "overview.genome_gaps": "; gaps: {genes}",
    "overview.medications": "**Prescriptions in the regimen:** {n}",
    "overview.lifestyle_watch": "**Lifestyle — worth watching:** {items}",

    # ── shared vocabulary ────────────────────────────────────────────────
    "genome.connected": "connected",
    "genome.not_connected": "not connected",
    "common.none": "none",
    "common.no_data": "no data",

    # ── data layout and external storage ─────────────────────────────────
    "layout.header": "Where the data lives:",
    "layout.missing": "  ✗ {slot}: source not connected, expected at {path}",
    "layout.external": "  ↗ {slot}: {path} (external storage)",

    # ── first run ────────────────────────────────────────────────────────
    "init.empty_profile": "⚠ profile is empty: {path}",
    "init.empty_hint_files": "  lay out the files:  scholion init",
    "init.empty_hint_demo": "  see the demo:       scholion init --demo",

    # ── suffixes shared by every marker line ─────────────────────────────
    "common.trend": "trend {arrow}{pct}",
    "common.stale": "older data",
    "near.upper": "upper",
    "near.lower": "lower",
    "near.at_edge": "at the edge: {margin} % from the {side} bound {bound}",
    "near.corridor": "{pct} % of the corridor width",
    "decision.sex_unknown_most_cautious": "sex is not recorded, so the more sensitive of the two published bounds was used for this threshold — a decision limit errs towards asking, unlike a reference interval",
    "decision.crossed": "threshold crossed: {label} ({sign} {value})",
    "decision.not_reached": "action threshold {value} ({label}) — not reached",
    "decision.not_comparable": "action threshold {value} ({label}) — could not be compared: the value is not a number, so whether it is crossed is unknown",
    "decision.basis_gap": "Clinical threshold interpretation withheld: missing {parts}.",
    "conclusion.missing.clinical_scope": "held clinical applicability",
    "conclusion.missing.reference_high": "the applicable upper reference bound",
    "decision.withheld": "catalogue boundary {value}: {reason} No clinical threshold verdict or safety reassurance is established.",
    "decision.censored": "threshold {value} ({label}): the result is censored or the applicable upper bound is unavailable; a crossed verdict is withheld",
    "decision.action_gap": "Proposed action withheld: {reason}",
    "web.labs.fact_uncompared": "without a held comparison interval",
    "web.labs.fact_threshold_unresolved": "clinical thresholds unresolved, not a safety verdict",
    "web.decision.not_comparable": "action threshold {value} ({label}) — could not be compared: the value is not a number, so whether it is crossed is unknown",
    "labs.thresholds_not_comparable": "action thresholds that could not be compared: {n}",
    "unresolved.labs_not_comparable": "Lab monitoring: {names} — the value could not be compared with the action threshold, so whether it is crossed is unknown.",
    "tests.last_date_unreadable": "the date of the last measurement cannot be read («{date}») — not counted as recently done",
    "web.tests.last_date_unreadable": "the date of the last measurement cannot be read («{date}») — not counted as recently done",
    "overview.lifestyle_unread": "**Lifestyle:** the wearable data could not be read ({reason}) — nothing is said about it here.",
    "drug.not_checked_unreachable": "«{drug}» is not in this build's own base, and the international name could not be looked up: the RxNorm request got no answer (network or service failure). Nothing was established about this drug either way — try again later.",
    "interactions.not_checked_unreachable": "The drug is not in the local base, and the international database did not answer, so its class and interactions could not be looked up. Nothing was established either way — try again later.",

    # ── reference corridors, printed next to a value ────────────────────
    "ref.sex_unknown": "⚠ this interval differs by sex and the profile has none recorded — it may be the wrong corridor (`scholion profile --sex …`)",
    "ref.age_other_no_range": "(no corridor: the reference interval on record belongs to another age band — the range printed on your own form is what applies)",
    "ref.age_unknown_no_range": "(no corridor: the reference interval on record is for one age band and the profile records no age — `scholion profile --birth-year …`, or the range printed on your own form)",
    "ref.origin_profile": "(the range recorded for the marker — this draw's form printed none)",
    "labs.corridors_differ": "the reference interval changed between draws ({spans}): the values compare, the flags do not",
    "ref.sex_unreviewed_no_range": "(no corridor: the reference interval on record has not been checked for whom it applies — the range printed on your own form is what applies)",
    "ref.sex_not_applicable": "(a test that exists for the male sex only — the value is shown; no interval applies)",
    "ref.age_unbanded_no_range": "(no corridor: laboratories band this interval by age and the band of the one on record is not known — the range printed on your own form is what applies)",
    "ref.sex_other_no_range": "· no interval shown: the corridor in the reference base was transcribed from the forms of the other sex, and one borrowed across that boundary produces a verdict — the wrong one",
    "ref.sex_unknown_no_range": "· no interval shown: this marker's range differs by sex and the profile has none recorded, so a corridor here would be a guess",
    "profile.recorded": "recorded: {fields}",
    "markers.none_local": "no locally added marker entries yet",
    "markers.local_header": "Marker proposals and local entries — {n}. A `proposed` one is read and shown but makes no claim about the norm; `confirmed` means a person vouched for it.",
    "markers.local_footer": "file: {path} — one line of JSON per entry, checkable by eye and shareable upstream",
    "markers.entry_status": "{key}: {status}",
    "markers.need_marker_and_unit": "a marker key and the unit as printed are both needed",
    "markers.need_factor_or_reason": "propose either a conversion factor or a reason the form cannot be converted",
    "markers.need_pattern": "a pattern is needed",
    "markers.need_example": "an example row is required: a pattern without the line that produced it cannot be reviewed and cannot become a regression fixture",
    "markers.bad_rule_kind": "{kind} is not a rule kind — use `alien` (the row belongs to somebody else) or `label` (the row IS a labelled row)",
    "markers.bad_pattern": "that is not a valid regular expression: {why}",
    "markers.unit_proposed_not_applied": "A proposed conversion for this unit exists and was NOT applied: an unconfirmed factor would change the number itself, not just the corridor. Confirm it with `scholion marker --confirm '{key}'` and re-run the import.",
    "markers.overlay_unreadable": "The local marker file cannot be read ({where}). Nothing was written over it: repair or move it, and the proposals, units and rules in it are kept.",
    "markers.need_key": "a canonical key is needed (latin, lower case, underscores)",
    "markers.need_names": "at least one printed name is needed — that is what recognises the row",
    "markers.already_shipped": "{key} already exists in the shipped dictionary; a local entry never shadows a reviewed one",
    "markers.no_such_proposal": "there is no local entry called {key}",
    "markers.proposed_no_flag": "read by a proposed rule, not yet confirmed — the value is kept, no statement about the norm is made (`scholion marker --confirm {key}`)",
    "ref.range": "normal {low}–{high}",
    "ref.max": "normal <{high}",
    "ref.min": "normal >{low}",

    # ── drug × gene check ────────────────────────────────────────────────
    "drug.reference": "Reference: {url}",
    "drug.headline": "**{drug}** → gene **{gene}** ({drug_class}) — level: **{level}**",
    "drug.why_gene": "Why the gene matters: {text}",
    "drug.cpic_header": "CPIC, verbatim — {phenotype}, strength of recommendation: {classification}:",
    "drug.co_phenotype": "Also {gene}: {phenotype} — {label}",
    "drug.guidance.context": "The gene readings remain available, but the held prescribing table does not apply to this input.",
    "drug.guidance.quote_identity": "The quotation does not match independently recorded support for its wording and context; it is withheld, not replaced with a different prescribing table.",
    "drug.guidance.quote_withheld": "CPIC quotation withheld: {reason}",
    "drug.guidance.claim_text": "The held row has no usable clinical statement; its stored level is not a patient assessment.",
    "drug.guidance.indication_unheld": "The held prescribing table depends on the treatment indication and context. A drug name alone does not establish them; no dose or substitute-drug recommendation follows. Discuss the applicable table with the prescriber.",
    "drug.driven_by": "The caution above is driven by {gene} (the more severe of the genes for this drug).",
    "drug.phenotype": "Patient phenotype: **{phenotype}** — {label}",
    "drug.discuss": "**What to discuss with the doctor:** {text}",
    "drug.markers_header": "Patient markers for this gene:",
    "drug.marker_computed": "variant copies: {copies}, function: {function}",

    # ── a single locus in the genome ─────────────────────────────────────
    "gene.unresolved_no_annotation": "Gene {gene} could not be resolved to coordinates: no local Ensembl annotation was found on this machine and the live lookup did not answer. This is a gap in the lookup, not a statement about the genome. Folders searched:",
    "gene.assembly_mismatch": "The coordinates of {gene} are {coords}, and this file was called against {file}: the same numbers name different bases there, so the region is not read rather than read in the wrong place.",
    "gene.unresolved_not_in_annotation": "Gene {gene} is not in the annotation that was read, and the live lookup did not answer. Either the symbol is spelled differently there (an alias, or an older name), or the file does not cover it. Read:",
    "gene.unresolved": "Gene {gene} could not be resolved to coordinates: no local Ensembl annotation was found on this machine, and the live lookup did not answer. This is a gap in the lookup, not a statement about the genome.",
    "gene.not_computed": "not computed",
    "gene.kind.synonymous": "synonymous",
    "gene.kind.missense": "missense",
    "gene.kind.nonsense": "nonsense (stop gained)",
    "gene.kind.start_lost": "start codon lost",
    "gene.kind.stop_lost": "stop codon lost",
    "gene.kind.not_coding": "outside the coding sequence",
    "gene.kind.not_substitution": "an insertion or deletion — the consequence is not computed here",
    "gene.kind.reference_mismatch": "the reference disagrees with the file — not computed",
    "gene.kind.error": "could not be computed",
    "gene.reader_failed": "{gene} was found in the annotation and the file is connected, but the reader failed on the region ({detail}). Nothing was read, so nothing is counted: this is not «no variants in the gene». Check that the index sits beside the file and matches it (`tabix -p vcf` rebuilds it), then ask again.",
    "gene.no_cds": "the annotation knows no coding exons for {gene}, so coding variants cannot be told apart from the rest of the interval",
    "gene.no_reference": "the reference FASTA is not on this machine, so what each variant does to the protein was not computed",
    "gene.reference_contig": "the reference carries no contig {chrom}",
    "gene.coverage_no_bam": "the alignment (BAM) is not on this machine, so «no such variant» cannot be qualified by how much of the region was actually read",
    "gene.coverage_contig": "the alignment carries no contig {chrom}, under either spelling of its name",
    "gene.blind_cnv": "short reads do not call large deletions or duplications of whole exons — for some genes those are a real share of the pathogenic alleles",
    "gene.blind_noncoding": "deep intronic and regulatory variants lie inside the interval but are not interpreted here",
    "gene.header": "**{gene}** — {chrom}:{start}–{end} ({strand}), {assembly}, transcript {transcript}",
    "gene.coords_from": "coordinates from: {source}",
    "gene.counts": "variants in the gene: {total} · in the coding sequence: {coding} · changing the protein: {consequential}",
    "gene.whole": "whole gene",
    "gene.cds": "coding sequence",
    "gene.coverage_line": "{what}: mean {mean}×, minimum {min}×, ≥10× on {pct10}% of bases, ≥20× on {pct20}%",
    "gene.coverage_not_computed": "it was not computed for this answer, and nothing here "
                                  "says why — which is itself the thing to report",
    "gene.coverage_missing": "coverage not measured — {why}",
    "gene.no_flagged": "no flagged ClinVar finding inside the interval. That is «nothing flagged», not «nothing there»: the table holds the findings the ClinVar step kept.",
    "gene.flagged": "flagged ClinVar findings inside the interval:",
    "gene.gaps": "**Not answered:**",
    "gene.blind": "**What this cannot see:**",
    "gene.coding_none": "no variant of the coding sequence.",
    "genome.unknown_gene": "Gene {gene} is not in the coordinate reference.",
    "genome.no_database": "the full genome database is not connected yet.",
    "genome.loci": "**{gene}** — loci:",
    "genome.called": "called from the VCF",
    "genome.assumed_ref": "reference (the site is not variant)",
    "genome.depth_unverified": "Read from the file; the depth of reading is not verified — the row states none, and no alignment is here to measure it.",
    "genome.depth": "depth {value}",
    "genome.gene_at": 'gene **{gene}** ({assembly}{chrom}:{pos})',
    "genome.genotype": "genotype **{genotype}**",
    "genome.significance": "Clinical significance (ClinVar/Ensembl): {values}",
    "genome.consequence": "Consequence: {text}",
    "genome.resolved_by": "coordinate obtained: {source}",
    "clinvar.gene_unresolved": "The coordinates of {gene} could not be obtained, so no "
                               "finding can be matched to it. This is a gap in the gene "
                               "lookup, not a statement about the genome: a local Ensembl "
                               "GFF3 (SCHOLION_GENE_GFF3) or a live Ensembl lookup closes it.",
    "drug.not_checked_offline": "«{drug}» is not in this build's own base, and the "
                                "international name could not be looked up: the network is "
                                "off (SCHOLION_OFFLINE). Nothing was established about this "
                                "drug either way.",
    "drug.no_pair_in_snapshot": "Recognised, and there is no gene–drug pair for it in this "
                                "build's copy of the CPIC guidelines (refreshed {date}). That "
                                "is a statement about the copy: either no guideline exists for "
                                "this drug, or one exists and this build does not carry it — "
                                "the date tells you which is worth checking.",
    "medications.in_pgx": "[pharmacogenetics: {gene}]",
    "medications.pgx_unavailable": "[pharmacogenetics: not checked — the base could not be "
                                   "read ({reason})]",
    "medications.not_current": "[not current: {status}]",
    "medications.pgx_legend": "_Marked entries are the ones this build can answer about "
                              "pharmacogenetically. The rest are outside the model — not "
                              "unexamined, but outside what a genotype can say anything about._",
    "overview.build_ageing": "This build is {version}, released {released} — {ago} ago. "
                            "A newer one may fix what you are looking at: `pip install -U scholion`.",
    "version.title": 'Scholion {version}',
    "version.released": 'released {released} — {ago} ago',
    "version.last_used": 'your data was last used with {version}',
    "version.not_recorded": 'the version your data was last used with is not recorded — `scholion version --seen` records this one; `scholion version --since <your previous version>` lists what the releases after it ask',
    "version.since_head": 'Since {since}, {entries} of the journal bring something new or ask for an action:',
    "version.nothing_since": 'Since {since}, no release asks you to recompute anything.',
    "version.run": 'run {commands} — {condition}',
    "version.news": "new: {news}",
    "version.by_hand": 'by hand — {condition}',
    "version.seen_hint": 'When you have read this: `scholion version --seen`.',
    "version.how_to_update": 'To look for a newer version: `scholion version --check`. To update the pip package: `pip install --upgrade scholion`; the other deliveries are described in `scholion doc readme`, section «Updating».',
    "version.seen_done": 'recorded: your data is now used with {version}',
    "version.seen_no_profile": 'there is no profile to record the version beside — `scholion init` lays one out',
    "version.check_offline": 'SCHOLION_OFFLINE=1 is set, so the registry was not asked. Unset it to check.',
    "version.check_unreachable": 'The registry did not answer; this build is {installed}.',
    "version.check_newer": 'A newer version is published: {latest} (this build is {installed}). Update: `pip install --upgrade scholion`, then `scholion version`.',
    "version.check_current": 'This build is the current published version: {installed}.',
    "version.written_before_head": 'Files written by an earlier build that a later release asks to rebuild:',
    "version.written_before_row": '{file} — written by {engine}; asked by {releases}: {commands}',
    "version.unstamped": "Written before files carried the build's version, so which release they predate is not known: {files}. `scholion version --since <the version you updated from>` lists what to rebuild.",
    "web.update.note": 'Scholion was updated from {from} to {to}.',
    "web.update.pending": '{entries} of the journal bring something new or ask for an action since then.',
    "web.update.nothing": 'No release since then asks you to recompute anything.',
    "web.update.show": 'What to do',
    "web.update.seen": 'Understood',
    "web.update.check": 'Check for a newer version',
    "pgx.snapshot_unreadable": "unreadable ({reason})",
    "clinvar.truncated_for_gene": "Only {read} of {of} findings were read, so «none in this "
                                  "gene» cannot be said: a finding may be past the cut.",
    "web.genome.nav_screen": "Screening by class",
    "tool.sch_screen.description": "Screening by class of disease, for a person with no prescription in hand: which genes this build holds for a class, which of them were read in this profile, and what it holds no list for at all. With no class, lists the classes. Never says a class is clear when part of it was unread.",
    "tool.sch_screen.param.disease_class": "the class of disease, in either language (for example «oncology» / «онкология»). Omit to list the classes this build can answer for.",
    "tool.sch_system.description": "One body system of the radar as a card: the laboratory now and its movement, the genetic half of the system and how much of it was read, the prescriptions acting on it, the target a clinician set, what to test, and the questions for the clinician — the next step in three baskets, none of them ever silently empty. With no key, lists the systems. Never calls a system clear while part of its genetic half is unread.",
    "tool.sch_system.param.key": "the system's key: thyroid, lipids, cardio, glucose, inflammation, adrenals, gonads, growth, pancreas, liver, micronutrients, renal, immune, musculoskeletal, amino_acids, fitness. author_list reads the complete list, including pending/refused positions and author opinions; register=clinician adds local calls and separately labelled values recorded in the profile, never new conclusions. The default is the reference list without patient readings. Omit to list systems.",
    "tool.sch_system.param.register": "«patient» (default) or «clinician»: the same facts at two densities — the clinician's register adds rsID, genotype, depth, classification, submitter and the gate's counts. The verdict is the same in both.",
    "tool.sch_sources.description": "READ-ONLY: the register of external sources — the mirrored databases, the pipeline downloads and the live services — and when each was last imported into this build. Refreshing is the owner's command to type, not a tool.",
    "tool.sch_array.description": "READ-ONLY: the genotyping-array report — what a chip-based file can and cannot answer beside a full genome, and which of the catalogue's positions it actually carries.",
    "tool.sch_flag_rate.description": "READ-ONLY: how often the laboratory's own flags and the dictionary's corridors disagree over this profile — the rate, and the markers where they part.",
    "tool.sch_lab_draw.description": "WRITES what the person said: why one day holds two measurements of a marker and what stood between them — an infusion, a dose, a stress test. Records the reason verbatim; never touches a value.",
    "tool.sch_lab_draw.param.day": "the day that holds two draws, YYYY-MM-DD",
    "tool.sch_lab_draw.param.reason": "the reason the person gave for the second draw, in their own words",
    "tool.sch_lab_draw.param.between": "what stood between the two draws — an infusion, a dose, a test — as the person described it",
    "tool.sch_marker_propose.description": "WRITES a proposal, not a fact: a laboratory marker the dictionary does not know, under a key, with the names it appears under on the person's forms. Stored as proposed by a model and used for nothing until a person confirms it with `scholion marker --confirm`.",
    "tool.sch_marker_propose.param.key": "the key for the marker, lower case with underscores (for example «lp_a»)",
    "tool.sch_marker_propose.param.names": "the names the marker appears under on the forms, separated by «;»",
    "tool.sch_marker_propose.param.unit": "the unit the forms print the value in",
    "tool.sch_marker_propose.param.names_en": "English names for the same marker, separated by «;», if any",
    "system.unknown_register": "no such register: «{register}» — the registers are: {registers}",
    "ingest_labs.reason_invalid_section_date": "The section date {date} is not valid; its measurements were not dated or imported.",
    "selfcheck.unparsed_sections": "Laboratory sections not assessed: {n}.",
    "reconcile.completeness_unknown": "Completeness cannot be confirmed for the sections not assessed.",
    "ingest_labs.folder_not_named": "no folder was named — nothing is read from the current directory by default; name the folder that holds the laboratory forms",
    "screen.title": "Screening by class of disease",
    "screen.classes_header": "classes this build can screen",
    "screen.class_row": "{label} — genes: {count}, from {source}",
    "screen.named_header": "classes named and not held by this build",
    "screen.no_named": "no class has been named for this build that it does not already hold — the curated list is empty, and that is a statement about the build",
    "screen.dropped": "class lists carrying no source, not used: {n}",
    "screen.finding": "something reportable was found in this list — genes: {genes}, findings: {n}",
    "screen.and_unread": "and {unread} of {total} were not read",
    "screen.clear_measured": "nothing reportable was found, and all {total} rows of the list were read. This is a measured result and not a verdict on health: it says what this method saw at these entries",
    "system.gen.state.file_only": "read, depth unmeasured",
    "screen.and_depth_unmeasured": "and for {rows} of them the depth of reading is unmeasured",
    "screen.clear_file_only": "nothing reportable was found in the {total} rows of this list; for {depthless} of them the file is what read the gene and the depth is unmeasured",
    "screen.clear_partial": "nothing reportable was found; {unread} of {total} were not read",
    "screen.unread_next": "what stands in the way: {why}",
    "screen.unread.other": "{rows} for reasons named on the rows themselves",
    "screen.unread.clinvar": "{rows} the ClinVar annotation did not reach — annotating the file closes that",
    "screen.unread.no_row": "{rows} with no row in the genome file — genotyping them from the alignment closes that",
    "screen.unread.no_table": "{rows} with the depth never measured — a coverage table from the alignment closes that",
    "screen.unread_all.thin": "insufficient sequencing data for a confident assessment",
    "screen.unread_thin_panel.one": "There are insufficient sequencing data to confidently assess {affected} of {n} entry in the genetic panel.",
    "screen.unread_thin_panel.few": "There are insufficient sequencing data to confidently assess {affected} of {n} entries in the genetic panel.",
    "screen.unread_thin_panel.many": "There are insufficient sequencing data to confidently assess {affected} of {n} entries in the genetic panel.",
    "screen.unread_all.no_table": "the depth of reading is unmeasured for all of them — a coverage table from the alignment closes that",
    "screen.unread_all.no_row": "none of them has a row in the genome file — genotyping them from the alignment closes that",
    "screen.unread_all.clinvar": "the ClinVar annotation reached none of them — annotating the file closes that",
    "screen.unread_all.other": "for reasons named on the rows themselves",
    "count.rows.one": "{n} row",
    "count.rows.few": "{n} rows",
    "count.rows.many": "{n} rows",
    "screen.unread.build": "{rows} where the build of the genome file is not established — naming it settles them",
    "screen.unread_all.build": "for all of them the build of the genome file is not established — naming it settles them",
    "screen.unread.thin": "{rows} with insufficient coverage for a confident assessment",
    "screen.and_carriers": "entries reporting one copy of a recessive variant (carrier status): {n}",
    "screen.not_determined": "this build cannot answer for this list — {why}",
    "screen.why.not_ready": "the genome is not readable on this profile — see the genome status",
    "screen.why.unavailable": "the genome could not be opened — see the genome status",
    "screen.why.empty_panel": "this catalogue has no entries to assess; no genetic result is established",
    "screen.why.no_panel": "no genetic list for this system is in this build — nobody has authored one, and that is a statement about the build, not about the person",
    "screen.why.no_genetic_half": "this system has no genetic half by design: it is built from wearable metrics",
    "screen.why.class_not_held": "no gene list for it is in this build, neither published nor curated; the list of classes above says what there is",
    "screen.why.scan_not_run": "the screen has not been run on this profile — `scholion acmg-scan`",
    "screen.gene_row": "{gene} — {phenotype}, inheritance {inheritance}",
    "screen.gene_unread": "not read well enough in this file",
    "screen.gene_findings": 'Variants in the screening result: {n}',
    "screen.scanned_on": "screen run on {date}",
    "decision.rule_fires": "this build holds a rule for this pair and the reading selects "
                           "a row that is not the neutral one ({genes}) — the sections below "
                           "say which",
    "decision.rule_silent": "this build holds a rule for this pair ({genes}) and the reading "
                            "selects the neutral row: nothing here changes the choice, and this "
                            "is a statement about the rule, not clearance",
    "decision.no_rule": "this build reached no rule that could bear on the choice — {why}",
    "decision.why.not_asked": "the guideline source was not asked; the section below says why",
    "decision.why.no_pair": "no gene-drug pair for it is in this build",
    "decision.why.guidance_unavailable": "no applicable prescribing table is held for this drug and phenotype",
    "decision.kind.mechanism": "handles this substance, no dosing rule follows",
    "decision.kind.asked_about": "no clinical guideline — nothing follows from it here",
    "decision.kind.unassigned": "named on the list, and neither the class of link nor what follows from it has been written yet",
    "decision.not_written_yet": "named on the list, and what follows from it has not been "
                                "written yet — this build will not fill that in",
    "decision.kind.no_variant": "named in the context list, and this build has no variant "
                                "to report there",
    "decision.variant.variant_called": "and that is not the state of this file: positions "
                                       "carrying a called variant here: {n}",
    "decision.variant.no_variant_called": "read and matching the reference: {n}, of positions held {total}, at {depth} — a measured absence of a finding, not an absence of measurement",
    "decision.variant.and_unread": "positions with no row in this file, and no answer about them: {n}",
    "decision.variant.not_read": "the positions this build holds for it ({n}) were not read in "
                                 "this file — an absence of measurement, not of a finding",
    "decision.variant.no_positions": "this build holds no position for this gene, so it has "
                                     "nothing to say about variants in it — a statement about "
                                     "the build, not about the person",
    "decision.source": "source: {source}",
    "decision.no_context_list": "no curated list of genes for this prescription is in this build — "
                                "that is a statement about the build, not about the genome, and "
                                "it is printed because a silence here gets filled by whoever is "
                                "answering",
    "decision.entries_without_source": "entries in the context list carry no source and were not printed: {n}",
    "decision.via_system": "{source} — through the system «{system}» this prescription's class acts on",
    "decision.through_systems": "the genetic half of the systems this prescription's class acts on: {systems}",
    "decision.system_reached": "reached through the system «{system}»: genes in its genetic half — {n}",
    "decision.system_not_composed": "reached through the system «{system}», whose genetic half is not composed in this build — nothing is inherited from it, and that is a statement about the build",
    "decision.excluded_by_clinician": "genes struck from the inherited list by the clinician, with a source: {genes}",
    "genome.locus_no_basis": "this build holds no reading for this position: neither a "
                             "guideline rule nor a curated note. The genotype is named and "
                             "not interpreted",
    "genome.locus_pair_only": "{gene} is a recognised pharmacogene, and this build holds no "
                              "guideline table for it — the genotype is named and not turned "
                              "into a decision",
    "gene.verdict": "what this build has decided about this gene: {text}",
    "gene.verdict_source": "quoted from {source} — a verdict is not printed without its origin",
    "gene.coverage.low": "coverage: {pct}% of this gene read at 20× against {median}% "
                         "typical for this file — an answer about it carries LOW confidence, "
                         "and «nothing found» here means little",
    "gene.coverage.fine": "coverage: {pct}% at 20×, in line with the rest of this file "
                          "(not the same as «enough» — that depends on the question)",
    "gene.coverage.not_in_table": "coverage: not measured for this gene — it is not among "
                                  "the genes the table covers ({n})",
    "gene.layers_header": "What this build holds about {gene}",
    "gene.layer.catalogue": "curated loci: {count}",
    "gene.layer.catalogue_none": "curated loci: none — this gene has no catalogued positions",
    "gene.layer.clinvar": "ClinVar: {count} in {chrom}:{start}–{end} ({source})",
    "gene.layer.clinvar_unresolved": "ClinVar: cannot be asked — the gene's coordinates "
                                     "were not obtained",
    "gene.layer.acmg_in": "ACMG SF panel: in it, {findings}",
    "gene.layer.acmg_out": "ACMG SF panel: not in it",
    "gene.layer.acmg_unread": "ACMG SF panel: in it, and the panel reports this gene as not read",
    "gene.layer.acmg_not_run": "ACMG SF panel: in it — and the screen has not been run, so "
                               "there is no count to give; `scholion acmg-scan` produces one",
    "gene.layer.acmg_unavailable": "ACMG SF panel: could not be asked ({status})",
    "gene.layer.clinvar_not_run": "ClinVar: the gene's coordinates are known, and the scan "
                                  "has not been run — no finding can be counted until it is",
    "gene.layer.clinvar_unavailable": "ClinVar: could not be asked ({status})",
    "gene.layer.coverage_no": "coverage: not measured — «nothing found» means «nothing in "
                              "the part that was read»",
    "gene.coverage.unavailable": "coverage: the table could not be read ({reason}) — not "
                                 "«not measured»: the measurement exists and did not open",
    "clinvar.gene_of_scanned": " (of {total} in the whole table)",
    "count.findings.one": "{n} finding",
    "count.findings.few": "{n} findings",
    "count.findings.many": "{n} findings",
    "count.days.one": "{n} day",
    "count.days.few": "{n} days",
    "count.days.many": "{n} days",
    "genome.no_curated_reading": "This position is not in the project's curated set: "
                                 "the genotype was read, and the project offers no "
                                 "clinical reading of it. Anything said about what it "
                                 "means comes from somewhere else and should say so.",

    # ── ClinVar block inside a drug report ───────────────────────────────
    "clinvar_block.header": "ClinVar for this drug:",
    "clinvar_block.via_gene": "gene {gene}",
    "clinvar_block.via_name": "by drug name",
    "clinvar_block.genotype": "genotype {genotype}",

    # ── second opinion on a new prescription ─────────────────────────────
    "source.local": "project database",
    "source.none": "not recognised",
    "common.in_range": "in range",
    "unresolved.pgx": "the phenotype — not read: {names}; a full VCF closes this",
    "unresolved.drug_not_classified": "the drug's class was not determined, so interactions were not checked",
    "unresolved.no_baseline": "there are no current prescriptions to compare against",
    "unresolved.baseline_partial": "part of the current list was not recognised and took no part "
                                   "in the comparison: {names}",
    "prescription.unresolved_h": "⚪ Not determined — and what would close it:",
    "prescription.unresolved_gene": "{detail} ({gene})",
    "drug.phenotype_unmapped": "The {gene} result on file («{label}») is not a phenotype this guidance is written for — it is not read as normal.",
    "drug.co_gene_not_determined": "Not determined for this drug: {genes} — the dose follows the more severe of the genes, so the answer cannot be reassuring until it is read.",
    "drug.phenotype_not_determined": "The {gene} phenotype was not determined from your data — what follows is the general rule, not a statement about you.",
    "drug.no_guidance_for_phenotype": "The catalogue records no recommendation for the phenotype {phenotype} of {gene} for this drug. This is a gap in the reference data, not a finding about you — take the question to the doctor.",
    "drug.guidance.drug_table_mismatch": "The held table is for {table}, not for the requested drug or class. This build cannot supply an applicable prescribing recommendation; discuss the missing drug-specific guidance with the prescriber.",
    "drug.guidance.joint_phenotype_unheld": "Both {genes} have an intermediate phenotype. The held single-gene IM table does not cover this joint state; no dose recommendation follows from that table. Discuss the missing joint guidance with the prescriber.",
    "basis.read": "Read {read} of {total} markers of the model.",
    "basis.missing": "Not read: {names}.",
    "basis.obtainable": "These positions are in the locus catalogue: a full genome (VCF) built from your own reads, or a targeted pharmacogenetic test that covers them, would close this gap and turn the general rule into a statement about this person.",
    "basis.not_in_catalogue": "They are not in the locus catalogue either — a laboratory test is needed.",
    "basis.not_called": "The VCF is connected, but {names} have no row in it — that is either the reference or no coverage, and the file cannot tell them apart. Building another VCF changes nothing; those positions have to be genotyped from the aligned reads, and until they are they count as unread.",
    "basis.not_modelled": "The project's catalogue knows {names} for this gene and the interpretation model does not use that yet — so even a full VCF leaves this part unanswered.",
    "phenotype.from_reported_diplotype": "from the diplotype {diplotype}, as stated by {source} — reported rather than called from your own reads, and it outranks a tag-SNP estimate for the same reason: whoever stated it resolved what tag SNPs cannot",
    "phenotype.source_unnamed": "a source that did not name itself",
    "phenotype.from_called_diplotype": "from the called diplotype {diplotype} (PyPGx/PharmCAT — copy number and phase resolved), which outranks a tag-SNP estimate",
    "phenotype.assumed": "{label} — ASSUMED, not every marker was read",
    "prescription.title": "**Second opinion: {drug}** — verdict: **{overall}**",
    "prescription.class": "class: {value}",
    "prescription.source": "source: {value}",
    "prescription.genome_header": "Your genome:",
    "prescription.pgx_unchecked": "Pharmacogenetics was NOT checked against CPIC — {why}. "
                                 "That is not the same as «this drug has none».",
    "pgx_unchecked.offline": "the network is switched off (SCHOLION_OFFLINE)",
    "pgx_unchecked.unreachable": "the database did not answer",
    "pgx_unchecked.not_identified": "the drug was not identified in RxNorm, so there was no "
                                    "identifier to ask by",
    "prescription.labs_no_rule": "The catalogue holds no lab-monitoring rule for this class "
                                 "({classes}) — which is not the same as «no monitoring is needed».",
    "prescription.labs_class_unknown": "The class of this drug was not determined, so nothing "
                                       "can be said about lab monitoring.",
    "unresolved.pgx_source": "Pharmacogenetics: CPIC was not queried — {why}.",
    "unresolved.labs_no_rule": "Lab monitoring: the catalogue has no rule for the class {classes}.",
    "prescription.no_pgx": "No gene-based dosing or effect guidance for this drug was found in the CPIC catalogue dated {date}.",
    "common.unknown_date": "undated",
    "prescription.actionable": "important",
    "prescription.gene_phenotype": "your phenotype **{phenotype}** — {label}",
    "prescription.tag_snps_only": "tag SNPs read here, which do not by themselves give the diplotype: {list}",
    "prescription.variants": "variants: {list}",
    "prescription.labs_header": "Your labs:",
    # ── red flags from the owner's own profile ───────────────────────────
    "prescription.genotype_h": "A prescription against a genotype that was read:",
    "prescription.genotype_line": "{drug} · {gene} {rsid}: {genotype} · evidence level {level}",
    "prescription.safety_h": "A red flag from your own profile:",
    "prescription.safety_factor": "**Factor:** {text}",
    "prescription.safety_why": "Why it matters: {text}",
    "prescription.safety_pro": "What argues for a low risk: {text}",
    "prescription.safety_unknown": "What is unknown: {text}",
    "prescription.safety_action": "**Action:** {text}",
    "prescription.safety_source": "Source: {text}",

    "prescription.no_lab_control": "No lab monitoring specific to this class is required.",
    "prescription.monitor": "Monitor: {text}",
    "prescription.already_abnormal": "You are already out of range on: **{names}** — "
                                     "that matters with this drug.",
    "prescription.threshold_crossed": "{name} {value} — the clinical action threshold "
                                      "{threshold} ({label}) has been crossed.",
    "prescription.source_ref": "source: {source}",
    "prescription.near_edge": "In range, but at the edge of the corridor: **{names}** — "
                              "watch these especially closely on this drug.",
    "prescription.not_tested": "not recorded in this profile",
    "monitoring.withheld": "Monitoring proposal for {cls} withheld: {reason}",
    "monitoring.selection_withheld": "Proposed monitoring use of {name} withheld: {reason}",
    "monitoring.observations": "Catalogue-selected laboratory records below are observations, not a validated monitoring plan.",
    "monitoring.selection_supported": "Monitoring proposal for {name}",
    "monitoring.gaps": "Monitoring proposals withheld",
    "interactions.scope.estrogen_study": "The held study concerns menopausal estrogen therapy, not the queried contraceptive; its effect and timing are not transferred to this pair.",
    "interactions.scope.b12_study": "The held observational study concerns acid suppression and B12 deficiency, not the benefit or harm of this drug/supplement pair; it does not establish that supplementation corrects an effect here.",
    "interactions.scope.iron_study": "The held study concerns simultaneous ferrous sulfate and levothyroxine ingestion; the catalogue has not established that specific context for its statement.",
    "prescription.interactions_header": "Your prescriptions:",
    "prescription.interaction": "with **{meds}** — {effect} (mechanism: {mechanism}).",
    "prescription.interaction_unassessed": "with **{meds}** — {effect}",
    "prescription.what_to_do": "What to do: {text}",
    'prescription.excluded_from_check': 'Not included in the comparison: {names} — the file records these as no longer current, so a new drug is not checked against them. If one of them is in fact being taken, its status in the prescription file is what says so.',
    'prescription.status_not_recorded': 'Counted as current without a recorded status: {names}. No status is recorded for these entries; they take part in the comparison, and that is an assumption rather than a fact — `add-med --status` records one.',
    "prescription.no_interactions_partial": "No explicit interactions were found with the part "
                                            "of the current list that was recognised. NOT compared, "
                                            "because the class could not be determined: {names}.",
    "prescription.no_interactions": "No explicit interactions with the current "
                                    "prescriptions were found.",
    "prescription.dose_header": "Dose and critical-claim context:",
    "prescription.doses": "Doses: nutraceutical {nutritional} · pharmacologic {pharmacologic}.",
    "prescription.effect": "effect: {text}",
    "prescription.by_dose": "on dose: {text}",
    "prescription.not_measured": "{name}: not measured",
    "prescription.your_numbers": "your numbers: {items}",
    "prescription.forms": "Forms: {text}",
    "prescription.alternative": "alternative: **{name}**",
    "prescription.alt_melatonin": "melatonin / sleep",
    "prescription.alt_metabolic": "metabolic",
    "prescription.alt_caveat": "caveat",

    # ── labs ─────────────────────────────────────────────────────────────
    "labs.header": "**Labs:** {abnormal} out of range among {total}",
    "labs.near_more": "{n} more at the edge of the corridor",
    "labs.crossed": "clinical action thresholds crossed: {n}",
    "labs.draw_context_saved": "recorded for {day}: {context} — markers measured twice that day: {n}",
    "labs.fasting_after_event": "⚠ the thresholds below presume a fasting sample; this draw followed — {text} — so a crossing here is not the labelled condition",
    "labs.condition_unknown": "⚠ this is the second draw of the day and the thresholds below presume a fasting sample — until it is said what stood between the two, treat the labelled crossing as unconfirmed",
    "labs.same_day_repeat": "two measurements on {day}: {points} — a repeat, not a disagreement in the data",
    "labs.same_day_context": "between them: {text}",
    "labs.same_day_ask": "why was it taken twice that day, and what happened between the two — a procedure, a dose, a load? `scholion lab-draw --day <date> --reason … --between …`",
    "labs.near_limit_is_flat": "«At the edge» uses a flat 10 % of the bound for every analyte. That is a heuristic, not a reference change value: between draws sodium moves a fraction of a per cent and CRP moves tens, so this zone is too lax for some markers and too strict for others.",
    "labs.below_own_scatter": "within this marker's own scatter: it has told changes apart only from {pct}% up, measured on its own history ({pairs} intervals)",
    "labs.ref_from_reference_base": "the interval is the general reference one, not printed on your form",
    "labs.printed_reference_table": "Form's scale/conditional rows (not a single normal interval)",
    "labs.printed_grade": "Form's grade: {grade} (reported label, not a diagnosis)",
    "labs.inventory.missing_unit": "The result has no printed unit. Check the original before comparing.",
    "labs.inventory.registration": "This report uses the registration date. The sample collection date is not stated separately.",
    "labs.inventory.latest_issued": "Latest issued report for review. Conflicting readings remain separate.",
    "labs.inventory.latest_created": "Latest PDF on the same issue date. A later export does not establish a correction.",
    "labs.inventory.earlier": "Earlier report retained for comparison.",
    "labs.inventory.unverified_draw": "Collection date unconfirmed. The issue date cannot identify the sample.",
    "labs.inventory.secondary_summary": "Generated summary. Check the original reports for measurements.",
    "labs.inventory.details": "Review by document and page",
    "labs.inventory.review": "Check the source row",
    "labs.inventory.page": "Unresolved page layout",
    "labs.inventory.absent": "No record for this draw",
    "labs.inventory.conflict": "Conflicting results",
    "labs.inventory.unassessed": "Some sections were not assessed",
    "labs.inventory": "Before import · exact matches {matched} · same reading without specimen verification {value_only} · absent from profile {unique_absent} unique records ({absent} rows) · conflicting rows {conflict} · review signals {review} · unresolved pages {page} · explained hints and linked cells {context} · files with unchecked sections {unassessed}. Repeated readings across sources {repeats}.",
    "ingest.unrecognised_rows": "{file} · label and layout notices — {n}. Check for existing results before adding anything.",
    "ingest_labs.reason_mixed_forms": "Blood and stool forms are mixed; split the document before importing. Nothing from this document was added.",
    "ingest_labs.reason_stool_count_not_a_score": "A numeric stool count cannot be stored on the worded 0–4 score scale; review the original form. Nothing from this document was added.",
    "labs.genome_link": "genome: {text}",
    "labs.owner_note": "owner's note: {text}",
    "count.abnormal.one": "{n} value",
    "count.readings.one": "{n} reading",
    "count.readings.few": "{n} readings",
    "count.readings.many": "{n} readings",
    "count.entries.one": "{n} entry",
    "count.entries.few": "{n} entries",
    "count.entries.many": "{n} entries",
    "count.steps.one": "{n} step",
    "count.steps.few": "{n} steps",
    "count.steps.many": "{n} steps",
    "count.genes_more.one": "and {n} more",
    "count.genes_more.few": "and {n} more",
    "count.genes_more.many": "and {n} more",
    "count.variants.one": "{n} variant",
    "count.variants.few": "{n} variants",
    "count.variants.many": "{n} variants",
    "count.weeks.one": "{n} week",
    "count.weeks.few": "{n} weeks",
    "count.weeks.many": "{n} weeks",
    "count.positions.one": "{n} position",
    "count.positions.few": "{n} positions",
    "count.positions.many": "{n} positions",
    "count.chromosomes.one": "{n} chromosome",
    "count.chromosomes.few": "{n} chromosomes",
    "count.chromosomes.many": "{n} chromosomes",
    "command.spelled_here": "On this machine `scholion` is not on the PATH, so the commands above are typed as `{prefix} …` — `{example}`, for instance. The other way is to install the package so that its command lands on the PATH.",
    "recompute.title": "What to recompute for this build",
    "recompute.since": "Your data was last used with {since}; this build is {installed}.",
    "recompute.since_unknown": "Your data has not recorded which version it was used with, so only what the data itself lacks is planned; `scholion recompute --since 0.4.8` plans from a version you name. This build is {installed}.",
    "recompute.nothing": "Nothing to recompute: no release since then asks for it, and the genome files this build reads are current.",
    "recompute.state.ready": "will run",
    "recompute.state.needs_input": "cannot run yet",
    "recompute.state.not_applicable": "does not apply",
    "recompute.state.already_current": "already done",
    "recompute.state.not_run_here": "run it yourself",
    "recompute.state.by_hand": "for you to do",
    "recompute.step.by_hand": "By hand — {condition}",
    "recompute.from_releases": "asked by {versions}",
    "recompute.from_data": "your genome files lack it",
    "recompute.why.no_file": "there is no {file} to rebuild",
    "recompute.why.written_by": "{file} was written by {engine}, which already includes it",
    "recompute.why.no_folder": "the folder of forms is not named; `scholion set-folder {domain} <path>` names it",
    "recompute.why.not_runnable": "this command is not run from here",
    "recompute.why.no_vcf": "no genome is connected",
    "recompute.why.sites_current": "the catalogue positions are genotyped for this catalogue",
    "recompute.why.sites_missing": "the catalogue's {positions} were never genotyped from the alignment, so every one missing from the VCF reads as not read",
    "recompute.why.sites_older_than_catalogue": "the positions file was made for an earlier catalogue than this one of {positions}; the positions added since read as not read",
    "recompute.why.no_bam": "the alignment (BAM) is not on this machine, and no setting names one: `scholion choose-genome --bam /path/to/sample.bam` records it beside the profile, for this run and every run after; `SCHOLION_GENOME_BAM=/path/to/sample.bam` names it for one run only",
    "recompute.why.no_index": "the alignment has no index; `samtools index` makes one",
    "recompute.why.no_reference": "the reference FASTA with its .fai is not found, and no setting names one: `scholion choose-genome --reference /path/to/reference.fa` records it beside the profile; `SCHOLION_GENOME_REFERENCE=/path/to/reference.fa` names it for one run only",
    "recompute.why.no_bcftools": "bcftools is not installed",
    "recompute.why.no_clinvar": "the published ClinVar VCF is not in the genome folder; `scholion acmg-scan` names the one download it needs",
    "recompute.why.acmg_missing": "the ACMG secondary-findings screen has never been run on this genome, and «not run» is not «nothing found»",
    "recompute.why.alignment_unreadable": "the alignment could not be read as a BAM",
    "recompute.why.alignment_build_unknown": "the build of the alignment could not be told from its header",
    "recompute.why.no_positions_in_build": "the catalogue has no positions in the build of the alignment",
    "recompute.hint_run": "`scholion recompute --yes` runs the ready steps ({steps}) in order and prints how far each one is; a file a step rewrites is copied into the archive first.",
    "recompute.hint_nothing_ready": "Nothing here can run by itself; each line says what it needs.",
    "recompute.running_now": "A recompute is running now; `scholion recompute --status` shows how far it is.",
    "recompute.per_call_host": "Nothing was started: this host ({host}) runs Scholion in a fresh process for every call, and a recompute started here would stop when this answer ends. The plan below is what needs doing; it runs from the command line or the page (`scholion recompute --yes`, or the Recompute button).",
    "recompute.busy": "A recompute is already running; `scholion recompute --status` shows it and `--stop` stops it.",
    "recompute.not_confirmed": "Nothing was started: a recompute runs only when it is confirmed.",
    "recompute.nothing_ready": "Nothing was started: no step is ready to run.",
    "recompute.progress.step": "[{i}/{n}] {command}",
    "recompute.progress.items": "{done} of {total}",
    "recompute.progress.percent": "{pct}%",
    "recompute.progress.elapsed": "{time} spent",
    "recompute.progress.left": "about {time} left",
    "recompute.job_step.waiting": "waiting",
    "recompute.job_step.running": "running",
    "recompute.job_step.done": "done",
    "recompute.job_step.failed": "failed",
    "recompute.job_step.stopped": "stopped",
    "recompute.status.none": "No recompute has run for this profile.",
    "recompute.status.running": "Recompute running since {started}.",
    "recompute.status.finished": "Recompute finished at {finished}.",
    "recompute.status.failed": "Recompute stopped at {finished} on a step that failed; the steps after it did not run.",
    "recompute.status.stopped": "Recompute stopped at {finished}, as asked. The stopped step records nothing as done; running it again starts it from the beginning.",
    "recompute.status.interrupted": "The recompute started at {started} was interrupted: its process is gone. A step cut short records nothing as done, so running it again starts that step from the beginning; the copies made before the run are in the archive.",
    "recompute.backup": "Copies of the files it rewrote: {path}",
    "recompute.recorded": "Your data is now recorded as used with {version}.",
    "recompute.not_recorded_since_unknown": "The version is not recorded: your data never said which version it was used with, so what earlier releases ask was not planned. `scholion recompute --since <version>` plans it, and `scholion version --seen` records the version once you have checked.",
    "recompute.remaining": "Not recorded as done: {by_hand} by hand and {needs_input} that could not run are still open.",
    "recompute.stop_requested": "Stop requested: the job stops after the item it is reading.",
    "recompute.stop_not_running": "No recompute is running.",
    "coverage.progress": "gene {i} of {n}: {gene}",
    "coverage.progress_write": "writing the table",
    "coverage.done": "✓ {genes} measured from the alignment ({seconds} s) → {path}",
    "coverage.without_clinvar": "genes with no ClinVar record, so with no coordinates and no row: {n}. The card says of each that the table does not hold it — which is true, and different from «read poorly»",
    "coverage.stopped": "Stopped after {measured} of {genes}; what was measured is kept and the next run continues from there.",
    "coverage.failed": "✗ the measurement produced nothing: {error}",
    "recompute.why.coverage_current": "the coverage table already covers every gene the panels read",
    "recompute.why.coverage_missing": "the coverage of your genes has never been measured, so no gene of the panels can be called read",
    "recompute.why.coverage_older_than_panels": "the coverage table was measured over fewer genes than the panels now read",
    "recompute.why.no_samtools": "samtools is not installed",
    "sites.progress": "chromosome {i} of {n}: {chrom}",
    "sites.progress_merge": "joining the chromosomes into one file",
    "sites.done": "✓ {positions} genotyped from the alignment ({assembly}, {chromosomes}, {seconds} s) → {path}",
    "sites.failed": "✗ bcftools failed at {step} (exit code {rc}): {error}",
    "sites.stopped": "Stopped before the file was replaced; the previous file is as it was.",
    "system.genetics.assumed_ref_hint": "{positions} not read because the catalogue positions were not genotyped from the alignment; `scholion recompute` plans that step.",
    "web.recompute.open": "What to recompute",
    "web.recompute.h": "Recompute",
    "web.recompute.cli": "The same in a terminal: scholion recompute --status",
    "web.recompute.start": "Start",
    "web.recompute.stop": "Stop",
    "web.recompute.close": "Close",
    "web.recompute.later": "Later",
    "web.recompute.pending": "{steps} of the recompute are ready after this update.",
    "web.recompute.confirm": "Run the ready steps ({steps}) now? A file a step rewrites is copied into the archive first. Reading the forms or the alignment again can take minutes; the progress stays on this page and survives a reload.",
    "count.results.one": "{n} result",
    "count.results.few": "{n} results",
    "count.results.many": "{n} results",
    "count.genes.one": "{n} gene",
    "count.genes.few": "Genes: {n}",
    "count.genes.many": "Genes: {n}",
    "count.bytes.one": "{n} byte",
    "count.bytes.few": "{n} bytes",
    "count.bytes.many": "{n} bytes",
    "count.abnormal.few": "{n} values",
    "count.abnormal.many": "{n} values",
    "count.markers_of.one": "{n} marker",
    "count.markers_of.few": "{n} markers",
    "count.markers_of.many": "{n} markers",

    # ── medications ──────────────────────────────────────────────────────
    "medications.empty": "The regimen is empty — there are no prescriptions in the profile.",
    "medications.header": "**Regimen ({n}):**",

    # ── markers (the profile's catalogue) ────────────────────────────────
    "markers.empty": "There are no markers in the profile yet.",
    "markers.header": "**Markers in the profile: {n}**",
    "markers.note": "An empty corridor is not a mistake: it is taken from your own lab form, "
                    "and without it the marker is printed WITHOUT an out-of-range flag.",

    # ── health radar ─────────────────────────────────────────────────────
    "radar.overall": "**Overall health index: {score}/100**",
    "radar.delta": "{delta} against the previous measurement",
    "radar.domain_counts": "{abnormal} out of range of {total}",
    "radar.domain_partial": "{abnormal} out of range of the {measured} measured — "
                            "the domain declares {total}",

    # ── second look before a doctor's visit ──────────────────────────────
    "second_opinion.title": "**A second look before the doctor's visit**",
    "second_opinion.abnormal": "**Out of range ({n}):**",
    "second_opinion.no_abnormal": "**Nothing is out of range.**",
    "second_opinion.stale": "older data, not a current status",
    "second_opinion.pgx": "**Pharmacogenetics — for the future ({n}):**",
    "second_opinion.pgx_none": "**Pharmacogenetics:** no notable flags.",
    "second_opinion.tests": "**Test proposals and unresolved candidates ({n}):**",
    "second_opinion.tests_none": "**No pending catalogue candidates. This does not establish that no tests are needed.**",
    "second_opinion.note": "This is a list of questions for the doctor, not a prescription.",

    # ── personal health metrics ──────────────────────────────────────────
    "metrics.title": "**Personal health metrics**",
    "metrics.age": "age {value}",
    "metrics.height": "height {value} cm",
    "metrics.bmi": "BMI {value} ({category})",
    "metrics.empty": "Nothing filled in yet.",
    "metrics.empty_hint": "Add weight, sleep and steps on the «Metrics» tab.",

    # ── suggested tests ──────────────────────────────────────────────────
    "tests.none": "No catalogue rule fired on the available profile. This does not establish that no tests are needed.",
    "tests.header": "**Test proposals and unresolved catalogue candidates** ({n}):",
    "tests.proposal_withheld": "Test proposal not supported: insufficient evidence for an automatic recommendation.",
    "tests.not_an_order": "A catalogue trigger alone does not establish that this test is needed.",
    "tests.basis": "{claim}: {detail}",
    "tests.claim.suggest": "Test selection support",
    "tests.claim.why": "Reason support",
    "tests.claim.condition": "Trigger applicability support",
    "tests.claim.priority": "Priority support",
    "tests.claim.specialist": "Referral support",
    "tests.claim.recheck": "Monitoring interval support",
    "conclusion.missing.claim_text": "claim text",
    "conclusion.missing.timing": "a valid explicit interval",
    "conclusion.missing.individual_applicability": "confirmed individual applicability",
    "conclusion.missing.unit_match": "matching target and observation units",
    "conclusion.missing.target_value": "a finite target and valid comparison",
    "tests.specialist": "who to see: {name}",
    "tests.why": "why: {text}",
    "tests.nothing_pending": "No pending catalogue candidates; recorded monitoring is listed below. This is not a complete assessment of test needs.",
    "tests.rule_error": "Test proposal not assessed: {name}.",
    "tests.proposal_unavailable": "test selection",
    "tests.routine_header": "**Routine follow-up — already done, tracked by interval:**",
    "tests.done": "{name} — measured {date}, repeat in ~{months} months.",

    # ── goal ─────────────────────────────────────────────────────────────
    "goal.not_set": "No goal has been set yet. profile/health_goals.json carries a "
                    "worked example under `_meta._example` — copy it to the top level "
                    "and rewrite it for your own goal.",
    "goal.title_default": "Goal",
    "goal.origin.complaint": "complaint",
    "goal.origin.lab": "laboratory finding",
    "goal.origin.genome": "genome",
    "goal.origin.history": "history",
    "goal.origin.clinician": "clinician",
    "goal.origin.prevention": "prevention",
    "goal.origin.unspecified": "origin not recorded — needs clarification",
    "goal.origin.line": "Origin: {origin} · {reason}",
    "goal.origin.invalid": "Choose a goal origin and state its reason; no origin is inferred from measurements.",
    "goal.origin.stale": "This goal has changed or is no longer present. Refresh before recording its origin.",
    "goal.origin.heading": "Recorded goals and their origins",
    "goal.origin.edit": "Record origin",
    "goal.origin.choose": "Choose the stated origin",
    "goal.origin.reason": "Reason stated by the person or clinician",
    "goal.origin.saved": "Origin recorded; target and measurements unchanged.",
    "genome.route.decision_now": "decision now",
    "genome.route.first_lab": "first a lab",
    "genome.route.no_marker": "no marker",
    "genome.route.notice": "Data workflow only — not a test order or a treatment decision.",
    "genome.route.line": "Route: {label} · {reason}",
    "genome.route.known_marker": "the named measurement is available; clinical interpretation still uses the position's own support",
    "genome.route.undeclared_marker": "no independently supported laboratory link is declared in this build; this does not establish that no marker exists",
    "genome.route.block.reference_only": "reference book, not a reading of this person",
    "genome.route.block.evidence_level": "this evidence level does not support a conclusion",
    "genome.route.block.basis": "the clinical statement lacks its own complete support",
    "genome.route.block.genotype": "the genotype has not been positively read",
    "genome.route.block.confirmation": "the reading still requires confirmation",
    "genome.route.block.measurement": "an exact dated measurement with units is not available in the current data",
    "genome.route.block.marker_basis": "the marker association is withheld for incomplete independent support",
    'clinical.summary': 'Automatic clinical conclusion lacks {missing}. Reading retained.',
    'system.row.allele_present': 'named allele present; not a clinical finding by itself',
    "system.row.withheld": "automatic clinical finding not established: support incomplete",
    'system.q.withheld': '{gene} {rsid}: {reason} Is there sufficient independent evidence for a clinical interpretation?',
    "panel.withheld_count": "A/B entries with incomplete support for automatic clinical findings: {n}. Available interpretations remain visible with confidence and limitations.",
    "clinical.basis": "Support: {detail}",
    "clinical.withheld": "Support for an automatic clinical conclusion is incomplete",
    "clinical.dose_unresolved": "Dose-context claims lack complete independent support; the recorded dose is not changed.",
    "clinical.genome_limit": "Genotypes and catalogue allele counts are not individual risk estimates or treatment advice.",
    "clinical.penetrance_limit": "This build reports source classifications; it does not estimate individual penetrance or diagnose disease.",
    "clinical.lipid_counts": "Read PCSK9 positions: {read}; catalogue allele carriers: {carriers}. These counts are not a risk estimate.",
    "clinical.display_limit": "Display indices compare recorded values with catalogue comparators, not clinical targets. Colours and movement do not estimate health, risk or treatment benefit.",
    "clinical.model_limit": "Population-model calculation, not an individual prognosis or a treatment recommendation. Nine recorded laboratory inputs and chronological age enter the published formula; this is not a DNA-methylation measurement.",
    "clinical.recorded_focus": "Recorded focus and lever notes from this container's focus.json, not Scholion clinical advice. Recorded expectations are not measured treatment effects.",
    "goal.as_of": "data as of {date}",
    "web.metrics.from_device": "{device}, {date}",
    "web.metrics.from_hand": "entered by hand, {date}",
    "web.metrics.also_hand": "by hand: {value} ({date})",
    "web.metrics.also_device": "{device}: {value} ({date})",
    "goal.no_now.unknown_metric": "nothing in the profile carries this series",
    "goal.no_now.several_devices": "more than one device measures this — the goal "
                                   "must say whose series, e.g. wear:garmin:<metric>",
    "goal.no_now.empty_series": "the series exists and has no points yet",
    "goal.measured_by": "measured by {device}",
    "goal.headline": "In one sentence: {text}",
    "goal.targets_header": "Target values (now → goal · best):",
    "goal.best": "best {value}",
    "goal.live_note": "Values and series are LIVE from the single data model "
                      "(labs.json + wearable_trends.json).",
    "goal.progress_rule": "Progress = fat down while muscle holds.",

    # ── ClinVar findings ─────────────────────────────────────────────────
    "clinvar.how_to_run": "The ClinVar annotation is part of preparing the genome, which "
                          "runs from the project's source tree rather than the installed "
                          "package. `scholion doc preparing-the-genome` describes the whole "
                          "route.",
    "capabilities.title": "**What this build can do** — Scholion {version}, commands: {n}",
    "capabilities.how_to_read": "Generated from the command parser and the entry-point map, so "
                                "it cannot fall behind them. If the instruction you were given "
                                "and this list disagree, this list is the build in front of you. "
                                "Every command takes `--json`.",
    "capabilities.reads_h": "Reads only — commands: {n}. Safe to call to answer a question.",
    "capabilities.writes_h": "CHANGES something — commands: {n}. Not to be called to answer a question. Two kinds, marked on each line: one AUTHORS values into the profile and is never handed to a model as a tool; the other TRANSCRIBES the person's own documents into the profile and invents nothing — that one a model may hold.",
    "capabilities.kind.authors": "authors values — never a model's tool",
    "capabilities.kind.transcribes": "transcribes the person's own documents",
    "capabilities.face.web": "in the web interface",
    "capabilities.face.through": "no tool of its own — reached through {tools}",
    "clinvar.low_confidence": "low-confidence (0-1 stars): the review level does not support this at the strength its class implies",
    "clinvar.low_confidence_note": "{n} of these rest on a 0-1 star ClinVar review — a pathogenic call at that review level is the single most over-reported class for consumer sequencing; treat as a lead to confirm, not a finding.",
    "clinvar.empty": "No significant ClinVar variants were extracted from your VCF.",
    "clinvar.header": "**Clinically significant findings (ClinVar): {n}**",
    "clinvar.shown": "(first {n} shown)",
    "clinvar.how_to_read": "**How to read this.**",

    # ── ACMG secondary findings ──────────────────────────────────────────
    "acmg.unread_header": "Not read deeply enough to decide — genes of the panel: {n}. A negative result in these is not a statement:",
    "acmg.needs_phase_header": "Hits in genes that need BOTH copies affected, found as two heterozygous variants: {n}. Whether they sit on different chromosomes — which is what would make them biallelic — an unphased file cannot say; in cis the person is an ordinary carrier. A parent's genotype or long reads settle it:",
    "acmg.needs_class_header": "Hits in genes ACMG reports only for a narrow class of variant: {n} — the class has to be established before any of these is a finding:",
    "acmg.how_to_run": "Run `scholion acmg-scan` — it checks your VCF against the ACMG "
                       "Secondary Findings gene list. It needs the published ClinVar file for "
                       "your build and nothing else, and prints that one download when it is "
                       "not at hand. An assistant starts the same scan through sch_recompute, "
                       "with the person's yes.",
    "acmg.header": "**Secondary findings — {version}** ({genes} genes, {scanned} checked)",
    "acmg.reportable": "**Worth discussing with a geneticist: {n}**",
    "acmg.coverage_unknown": 'Gene coverage has not been measured yet. The proportion of the selected genes that could be checked is unknown.',
    "acmg.negative_qualified": 'Some genes were not fully checked: of {genes} genes, {weak} have less than {threshold}% coverage at 10× depth, and {unmeasured} have unknown coverage. Variants in these regions may remain undetected.',
    "acmg.no_reportable": "No actionable findings.",
    "acmg.no_alt_records": "ClinVar panel records without an alternate allele: {count}. These records were outside the scope of this variant screen.",
    "acmg.carriers": "Carrier status (not significant for you, significant for family "
                     "planning): {n}",
    "acmg.caveat": "An empty result does not mean «there are no genetic risks»: short reads "
                   "miss structural variants, repeat expansions and regions with pseudogenes.",

    # ── polygenic risks ──────────────────────────────────────────────────
    "prs.not_ready": "Polygenic scores have not been computed yet.",
    "prs.title": "**Polygenic risks (PGS)**",
    "prs.reliable": "{reliable}/{total} reliable",
    "prs.population_not_stated": "⚠ these percentiles were computed against the {population} reference population, which is a DEFAULT — nobody asked you. A percentile is a position within a population; against the wrong one it is not your position. `scholion profile --ancestry EUR|AFR|EAS|SAS|AMR`",
    "prs.reference": "reference {population}",
    "prs.above_average": "Noticeably above average (screening):",
    "prs.withheld_by_sex": "not shown: this trait exists only for the {sex} sex, and a percentile about an organ the reader does not have is not a smaller error for being printed politely",
    "prs.withheld_sex_unknown": "Not shown: this trait applies only to {sex}, and sex is not recorded in the profile.",
    "prs.caveat.strand_ambiguous": "A/T and C/G allele pairs match both strands. An unresolved model orientation cannot establish a homozygous effect-allele dosage or a verified percentile; exact-model source review is required. Array readings retain their ambiguity warning.",
    "prs.caveat.missing_as_zero": "a variant of the model that is absent from your file is not added to the sum, which is arithmetically an imputed zero dose and biases the score downward; how much of the model's WEIGHT was actually present is measured and shown, and a percentile below the threshold is withdrawn from trust rather than footnoted",
    "prs.caveat.hard_genotypes": "hard genotypes only: an uncertain call is counted as a certain one, with no dosage",
    "prs.caveat.panel_out_of_date": "These percentiles were computed against the {used} reference panel, and the panel determined from your genome is {applies}. A percentile is a position within a population — against another one it is not your position. Recompute them to have the two agree.",
    "prs.caveat.panel_defaulted": "The saved results use the {used} reference panel, but a reference population has not been established in this profile and the recorded choice is not verified. Genome preparation can determine the population automatically when suitable data are available.",
    "prs.caveat.panel_missing": "The reference population used for the saved PGS results was not recorded. A current genome-derived population does not establish which panel an older calculation used; verify or rebuild the scoring report.",
    "prs.population.reason.no_vcf": 'no unambiguous genome is connected',
    "prs.population.reason.no_bam": 'an alignment is needed to prepare complete genotype sites',
    "prs.population.reason.no_index": 'the alignment index is missing',
    "prs.population.reason.no_reference": 'the indexed reference FASTA is missing',
    "prs.population.reason.no_bcftools": 'bcftools is unavailable',
    "prs.population.reason.build_mismatch": 'genome, alignment and reference assemblies disagree or are unknown',
    "prs.population.reason.genotyping_failed": 'preparation of the genotype sites failed',
    "prs.population.reason.determined": 'the determination no longer matches its source files',
    "prs.population.reason.current": 'the determination no longer matches its source files',
    "prs.population.preparing": 'Preparing the genome reference population…',
    "prs.population.scope": 'A coarse reference-panel assignment, not ethnicity or admixture fractions. Each genetic model still needs its own evidence and calibration.',
    "prs.population.reason.needs_genotypes": "prepared genotype sites are missing",
    "prs.population.reason.insufficient_genotypes": "too few independent depth-checked genotype sites",
    "prs.population.reason.invalid_genotypes": "the genotype input or rsID map cannot be read reliably",
    "prs.population.reason.reference_unavailable": "suitable reference frequencies are unavailable",
    "prs.population.reason.ambiguous": "the reference-panel comparison is ambiguous",
    "prs.population.reason.sample_mismatch": "the prepared genotypes and scoring input name different samples",
    "prs.population.unresolved": "The reference population could not be determined automatically ({reason}). Prepare depth-checked longevity sites and their rsID map beside the scoring input, then retry. No European reference was silently substituted.",
    "prs.population.genome": "The reference population was determined automatically from the genome: {population}.",
    "prs.population.stated": "The reference population is explicitly overridden in the profile: {population}.",
    "prs.population.matches": "The saved PGS results use {population}; the reference panels match.",
    "prs.population.source_unrecorded": "The source of the original panel choice was not recorded in the older results; their calibration is checked separately.",
    "prs.caveat.reference_panel": "the percentile is a position within a reference sample; the scoring package is pinned by version rather than by hash, and the reference panel it downloads on first use is not pinned at all — two machines can in principle place the same genome against different reference data",
    "prs.no_model": "no model",
    "prs.measure_legend": "Under each percentile — the STABILITY of the number (its spread across the five reference populations · its spread across the models scored for the trait · the share of the model covered by your file) and the INFORMATIVENESS of the model (AUROC — how often the score alone tells a case from a non-case · what the score's range from P10 to P90 does to the outcome, read per standard deviation as the catalogue reports it). «not recorded» means the figure is not on this machine, not that it is small.",
    "prs.measure_line": "stability: {stability} | informativeness: {informativeness}",
    "prs.stab_ancestry": "across {pops} the percentile spreads by {pp} points",
    "prs.stab_ancestry_missing": "spread across populations not recorded",
    "prs.stab_models": "across {models} it spreads by {pp} points",
    "prs.stab_models_missing": "spread across models not recorded — recompute the panel to have it",
    "prs.stab_coverage": "coverage {pct} %",
    "prs.info_auroc": "AUROC {auroc}",
    "prs.info_ratio": "{kind} P90 vs P10 ×{x}",
    "prs.info_shift": "P90 vs P10 moves the trait by {value} in the study's own units",
    "prs.info_missing": "effect size not stated by the model",
    "prs.models_line": "    · {scored} scored of {candidates}; {not_scored} not scored — beyond --models {limit}",
    "count.models.one": "{n} model",
    "count.models.few": "{n} models",
    "count.models.many": "{n} models",
    "count.candidates.one": "{n} candidate",
    "count.candidates.few": "{n} candidates",
    "count.candidates.many": "{n} candidates",
    "count.populations.one": "{n} reference population",
    "count.populations.few": "{n} reference populations",
    "count.populations.many": "{n} reference populations",
    "prs.evidence_legend": "Level of evidence: ✚ clinically validated · · supporting context · "
                           "no mark — research grade",

    # ── longevity layer ──────────────────────────────────────────────────
    "longevity.verdict.see_apoe": "read it in the APOE card above",
    "longevity.verdict.plus": "carrier, full dose",
    "longevity.verdict.plus_partial": "carrier, one copy",
    "longevity.verdict.lean_plus": "leans favourable",
    "longevity.verdict.good": "a favourable variant",
    "longevity.verdict.neutral": "no effect in this direction",
    "longevity.verdict.flag": "a variant worth knowing about",
    "longevity.not_ready": "The longevity layer has not been built yet.",
    "longevity.title": "**Longevity — the genetic layer (LongevityMap)**",
    "longevity.apoe": "APOE: **{epsilon}** (rs429358={rs429358}, rs7412={rs7412})",
    "longevity.key_markers": "Key markers:",
    "longevity.carries": "carries the allele",
    "longevity.significant": "Significant carrier states: {carriers} across {genes}.",
    "longevity.genes_first": "Genes (first ones): {genes}",
    "count.genes_in.one": "{n} gene",
    "count.genes_in.few": "Genes: {n}",
    "count.genes_in.many": "Genes: {n}",

    # ── lifestyle (wearables) ────────────────────────────────────────────
    "lifestyle.empty": "There is no lifestyle data (wearable devices) yet.",
    "lifestyle.title": "**Lifestyle (wearable devices)**",
    "lifestyle.fitness_score": "display index: {score}/100",
    "lifestyle.coverage": "days with a reading: {n} (of {days})",
    "lifestyle.not_distinguishable": "the movement over these months is {delta} {unit}, and this data can tell a difference of {mdd} from its own sampling — so no direction is claimed",
    "lifestyle.improving": "toward the catalogue comparator",
    "lifestyle.worsening": "away from the catalogue comparator",
    "lifestyle.comparable_from": "the series is comparable from {date} "
                                 "(earlier — a different device)",
    "lifestyle.workouts": "Workouts of all time (top): {items}",

    # ── reconciliation of lab forms against the profile ──────────────────
    "reconcile.title": "**Lab forms ↔ profile (labs.json)**",
    "reconcile.folder": "Folder: {path}",
    "reconcile.pdf_total": "PDFs in total: {n}",
    "reconcile.pdf_non_lab": "non-lab / other: {n}",
    "reconcile.points_matched": "points matched: {n}",
    "reconcile.markers_seen": "markers recognised: {n}",
    "reconcile.unreadable": "NOT READ ({n}) — data may be lost; open the files on the Mac "
                            "(so iCloud materialises them) and run this again:",
    "reconcile.bytes": "{bytes}",
    "reconcile.all_readable": "No unreadable files — every PDF gave up its text.",
    "reconcile.missing": "MISSING from the profile ({n}) — present on the form, absent "
                         "from labs.json:",
    "reconcile.no_missing": "No missing points — every value recognised on the forms "
                            "is in the profile.",
    "reconcile.mismatch": "DISCREPANCIES ({n}) — same date, different value (a recognition "
                          "error or a unit conflict → check by hand):",
    "reconcile.mismatch_row": "{marker} {date}: {pdf} on the form ≠ {profile} in the profile",
    "reconcile.provenance": "Provenance recorded: {path}.",
    "reconcile.read_only": "The tool only reads — labs.json is not changed.",
    "reconcile.how_to_fill": "Enter the missing points with the ingest-labs command, "
                             "or by hand after checking.",

    # ── lifestyle brief ──────────────────────────────────────────────────
    "brief.not_compiled": "The brief has not been compiled: {reason}",
    "brief.title_default": "Lifestyle brief",
    "brief.compiled": "compiled {date}",
    "brief.needs_review": "NEEDS REVIEW (new data has arrived since the last edit):",
    "brief.stale_block": "{title} — last edited {reviewed}, fresh data {newest}",
    "brief.review_hint": "what to revisit: {text}",
    "brief.actions": "WHAT TO DO",
    "brief.dropped": "ALARMS DROPPED",

    # ── focus of attention ───────────────────────────────────────────────
    "focus.not_set": "No focus has been set.",
    "focus.title": "**Focus of attention: {title}**",
    "focus.since": "since {date}",
    "focus.now": "**{label}:** now {value}",
    "focus.as_of": "as of {date}",
    "focus.last_nights_export": "last {nights} of the export "
                                "({window_from} → {window_to}): {value} {unit}",
    "focus.last_nights": "last {nights}: {value} {unit}",
    "focus.baseline": "baseline {value} ({note})",
    "focus.shift": "shift {delta} ({direction})",
    "focus.target": "target {value} {unit} — {note}",
    "focus.levers": "**Levers** (observations on one's own data, not prescriptions):",
    "focus.lever": "{title} — expected effect {expected}",
    "focus.lever_now": "now: {text}",
    "focus.journal": "**Episode log:**",
    "focus.tracks": "**GOALS ({n}):**",
    "focus.closed": "closed: {text}",
    "focus.evidence": "**Already done instrumentally ({n}):**",
    "focus.does_not_answer": "does not answer: {text}",
    "focus.open": "**Still open:**",
    "focus.questions": "**Questions:**",
    "count.nights.one": "{n} night",
    "count.nights.few": "{n} nights",
    "count.nights.many": "{n} nights",

    # ── genome status ────────────────────────────────────────────────────
    "genome_status.connected": "**Genome connected.**",
    "genome_status.several_files": "**{count} genome files are lying in that folder, and none of them is «the» one until you say so.** Reading whichever sorts first is how a per-chromosome set answers APOE from chromosome 1, and how a folder holding two people answers about whichever name comes earlier in the alphabet. Both of those look like answers.",
    "genome_status.several_files_fix": "Choose your genome file with {cmd} or set SCHOLION_GENOME_VCF to its full path.",
    "genome_status.several_files_patient_fix": "Choose the file for this patient with {cmd}.",
    "genome_status.several_samples": "**This file holds {count} samples — {names} — and the tenth column is not a person's name.** A trio or a joint call puts several people side by side; reading the first one silently reports somebody, possibly a relative, as you.",
    "genome_status.several_samples_fix": "Say which sample is yours: {cmd}",
    "genome_status.sample": "Sample: {name}",
    "genome_status.sample_not_found": "**The sample you named is not in this file.** It holds: {names}.",
    "genome_status.sample_not_found_fix": "Name one of them: {cmd}",
    "genome.refused_head.sample_not_found": "the sample named in SCHOLION_GENOME_SAMPLE is not in this file.",
    "genome.refused_head.sample_not_chosen": "the file holds several samples and none was chosen.",
    "genome.refused.sample_not_found": "The coordinate was found, and so is your file. The sample named in `SCHOLION_GENOME_SAMPLE` is not one of the samples in it — `scholion genome-status` lists the names the file does carry.",
    "genome.refused.sample_not_chosen": "The coordinate was found. The file holds several samples and none was chosen; `SCHOLION_GENOME_SAMPLE` says which one is yours.",
    "genome_status.foreign_head": "**No readable VCF — but the folder is not empty, and what is in it is genomic data.**",
    "genome_status.foreign_bcf": "  · {path} — a BCF. Convert it once: `bcftools view -Oz -o <file>.vcf.gz {path} && tabix -p vcf <file>.vcf.gz`",
    "genome_status.foreign_vcf_container": "  · {path} — a VCF in a container the readers cannot seek into. Recompress it with bgzip and index it.",
    "genome_status.foreign_gvcf": "  · {path} — a gVCF: it carries reference blocks rather than one row per site, and a position inside a block is not a row. Convert it to a plain VCF first (`bcftools convert --gvcf2vcf`).",
    "genome_status.foreign_alignment": "  · {path} — an alignment (BAM/CRAM), not variant calls. This is the input to the pipeline, not its output: see `scholion doc preparing-the-genome`, §5.",
    "genome_status.foreign_reads": "  · {path} — raw reads (FASTQ). They have to be aligned and called first; the route is in `scholion doc preparing-the-genome`.",
    "genome_status.foreign_archive": "  · {path} — an archive. Unpack it and leave the file itself in the folder; archives are not opened blind here.",
    "genome_status.foreign_array": "  · {path} — a consumer array export that could not be read as one. `scholion genome-status` names the vendor when it recognises the file.",
    "genome.sample_not_chosen": "the file holds several samples ({names}) and none was chosen — SCHOLION_GENOME_SAMPLE says which one is yours",
    "genome.no_coordinate": "no coordinate",
    "genome.contig_not_in_file": "The file holds no contig {chrom} at all, so an empty answer here says nothing about the person — it is not the reference.",
    "genome.refused_head.contig_not_in_file": "the file has no such chromosome.",
    "genome.no_row_and_build_unknown": "There is no row at this position, and the build this file was called against has not been established. Those two produce the same silence: a position read in the wrong coordinate system is empty for the same reason an unvaried position is. Naming the build settles it in one variable — `SCHOLION_GENOME_ASSEMBLY=GRCh37 scholion genome <rsid>`.",
    "genome.refused_head.no_row_and_build_unknown": "nothing at this position, and the build of the file is not established.",
    "genome.refused_head.sample_not_chosen_result": "the file holds several samples and none was chosen.",
    "genome.refused_head.no_file": "the full genome database is not connected yet.",
    "genome.refused_head.unreadable_file": "the genome file is there and cannot be read.",
    "genome.refused_head.assembly_unsupported": "the file is in a build this catalogue cannot answer in.",
    "genome.refused_head.chosen_missing": "the genome file that was chosen is no longer there, and no other is put in its place: substituting one would answer out of a file nobody picked",
    "genome.refused_head.several_files": "there is more than one genome file and none was chosen.",
    "genome.refused_head.several_samples": "the file holds several samples and none was chosen.",
    "genome.refused_head.foreign_input": "there is genomic data in the folder, but no readable VCF.",
    "genome.refused_head.subject_unreadable": "the file that says whose the genome is cannot be read, so the genome is not read.",
    "genome.refused_head.composition_unread": "what this file carries could not be read, so an absent row is not the reference.",
    "genome.refused_head.another_person": "the genome in the folder belongs to another person than this profile, so it is not read.",
    "genome.refused_head.engine_unknown": "SCHOLION_GENOME_ENGINE names a reader this project does not have.",
    "genome.refused_head.engine_missing": "the reader named in SCHOLION_GENOME_ENGINE is not installed here.",
    "genome.refused_head.no_engine": "the genome file is there and no reader is installed.",
    "genome.refused_head.multiallelic": "the position carries more than one alternative allele.",
    "genome.refused.multiallelic": "The coordinate is known and so are the alleles observed here "
                                   "({alleles}). Which of the alternatives a study meant is not "
                                   "in the source, and this build does not choose one: a "
                                   "genotype compared against a guessed allele is worse than no "
                                   "comparison. Alternatives seen at this position: {n}.",
    "genome.refused.no_file": "The coordinate was found, but the full genome database is not connected yet (genome/*.vcf.gz + .tbi are needed).",
    "genome.refused.no_answer": "The coordinate was found and the file is connected, but the reader returned nothing at that position — most often a missing or broken index (`.tbi`/`.csi`). `scholion genome-status` says which. An empty answer is not a reference call and is not reported as one.",
    "genome.refused.unreadable_file": "The coordinate was found. The file in the genome folder is not readable as it stands — `scholion genome-status` prints the one command that fixes it. Nothing is missing; nothing needs to be obtained.",
    "genome.refused.assembly_unsupported": "Your indexed genome uses an assembly for which this catalogue has no coordinates. No locus result is available. `scholion genome-status` shows the assembly and preparation steps.",
    "genome.refused.several_files": "The coordinate was found. There is more than one genome file in the folder, and which of them is yours is not ours to guess — `SCHOLION_GENOME_VCF` says so in one variable.",
    "genome.refused.several_samples": "The coordinate was found. The file holds several samples — a trio or a joint call — and reading the first column would report somebody else as you. `SCHOLION_GENOME_SAMPLE` says which one is yours.",
    "genome.refused.foreign_input": "The coordinate was found. The folder holds genomic data that is not a readable VCF — `scholion genome-status` names each file and what it needs.",
    "genome.refused.subject_unreadable": "The coordinate was found, and so is the file — but the SUBJECT.json beside it, the file that says whose the genome is, cannot be read. It is written only beside a genome that is not this profile's, so nothing is read from the genome until it reads again. Repair or restore it; a genome of your own has no such file beside it.",
    "genome.refused.another_person": "The coordinate was found, and so is the file — but the folder's SUBJECT.json says the genome is a published reference sample, and this profile holds another person's data. A genotype of one person beside the laboratory history of another produces conclusions about neither, so nothing is read. Give the reference genome a profile of its own: `scholion init --dir <folder> --subject reference`, then point SCHOLION_PROFILE_DIR and SCHOLION_GENOME_DIR at them.",
    "genome.refused.no_engine": "The coordinate was found and the file is in place, but no reader is installed: bcftools, pysam, or a working `.tbi` index beside the file.",
    "genome.refused_head.truncated": "the genome file ends before its end: it was cut short, and nothing past the cut can be read.",
    "genome.refused_head.pass_failed": "the pass over the genome file stopped part-way, and nothing is read out of it.",
    "genome.refused_head.needs_index": "this file is too large to be read in one pass and needs an index.",
    "genome.refused_head.alleles_not_comparable": "the genotype names an allele that cannot be written beside this locus's own.",
    "genome.refused_head.not_sequenced": "the input is a chip, and a region is not a question a chip can answer.",
    "genome.unreadable_truncated": "the file ends without the end-of-file block bgzip always writes last: it was cut short — a copy or a download that did not finish. Nothing is read out of it, because a position past the cut has no row and would have answered «reference». Get a complete copy and compare the sizes.",
    "genome.unreadable_pass_failed": "Genome file reading failed part-way ({detail}). No genotype result is available from this read. Check file integrity with `gzip -t`.",
    "genome.unreadable_composition_unread": "the file could not be read to learn which kinds of variant it carries ({detail}). Without that, a missing row cannot be told from a variant this file never holds, so it is not reported as the reference. Check that the file is whole and readable, then ask again.",
    "genome.unreadable_reader_failed": "the reader failed at this position ({detail}). Nothing is read here: a failed read has said nothing about the person, and answering «reference» would have been a sentence about them made from an error. Check that the index sits beside the file and matches it (`tabix -p vcf` rebuilds it), then ask again.",
    "genome.unreadable_not_a_vcf": "the file does not open as a VCF — its first line is not a VCF header. Nothing is read out of it.",
    "genome.too_large_for_one_pass": "the file has no index, and it is larger than the {mb} MB the one-pass reader will take on: past that, one pass is not a wait but a hang. What closes it: an index — `bgzip` + `tabix -p vcf` — or `SCHOLION_LINEAR_MAX_MB` raised by somebody prepared to wait.",
    "genome.alleles_not_comparable": "the row at this position is {ref}>{alt} and the genotype is «{value}»: it names an allele of another length, or a deletion spanning this base, beside this locus's own. The two cannot be written as one pair of letters, so nothing is read. What closes it: the same variants normalised one per row (`bcftools norm -m-`).",
    "genome.acmg_assembly_crossed_personal": "The ACMG table on disk was matched in {table}, and the genome file connected now is in {other}. Every coordinate in it is half a million bases off for this file, so it is not read as findings — neither the ones it lists nor the silence between them. `scholion acmg-scan` writes a new table against this file.",
    "genome.acmg_assembly_crossed_clinvar": "The ACMG table on disk was matched between a genome in {table} and a ClinVar release in {other}. A table matched across builds holds a silent zero — nothing lines up, so nothing was found — and it is not read as findings. `scholion acmg-scan` refuses that pairing now and writes a new table against a ClinVar file for {table}.",
    "genome_status.file": "File: {path}",
    'genome_status.no_index_linear': 'No index beside this file, and no tool installed that builds one — so it is read from beginning to end once, and what was asked for is kept. The first question takes as long as one pass over the file; the ones after it are immediate. To make every question immediate: `bgzip` and `tabix -p vcf` the file if those tools are available.',
    'limits.no_index_what': 'any gene outside the {n}-locus catalogue, and anything else that needs a whole region',
    'limits.no_index_why': "the genome file has no index, and none of the tools that build one is installed. It is read once from beginning to end, which answers the catalogue's positions and the pharmacogenetics resting on them — a region is not a position, and there is no way to seek to one. Such a question refuses here rather than returning an empty list, because an empty list would read as «no variants in this gene».",
    'limits.no_index_closes': 'an index: `bgzip -c file.vcf > file.vcf.gz && tabix -p vcf file.vcf.gz`. Every question in the list is then answered from the same file.',
    'acmg_scan.no_genome': 'No variant file to scan. `scholion genome-status` says what is in the genome folder and what it made of it.',
    'acmg_scan.no_clinvar': 'This screen matches your file against ClinVar, and the ClinVar file is not here. It is one download, and it must be the one published for {assembly} — the build your own file is in:\n\n    curl -L -o clinvar.vcf.gz {url}\n\nThen `scholion acmg-scan --clinvar clinvar.vcf.gz`, or put the file in the genome folder and run `scholion acmg-scan`. Nothing about you is sent anywhere: the download is a public reference file, and the matching happens on this machine.',
    'acmg_scan.assembly_mismatch': 'Your file is called against {personal} and this ClinVar file is published for {clinvar}. Crossed builds do not fail — they find nothing, or they match a coordinate that in the other build belongs to a different base, and both look like an answer. Nothing was scanned. The file for your build:\n\n    curl -L -o clinvar.vcf.gz {url}',
    'acmg_scan.clinvar_assembly_unknown': "The build of this ClinVar file could not be established from it, and your own file is {assembly}. Matching by position across two builds returns silence or somebody else's variant, so nothing was scanned. The published file for your build states its assembly:\n\n    curl -L -o clinvar.vcf.gz {url}",
    'acmg_scan.clinvar_allele_ambiguous': 'The ClinVar reference contains a relevant variant whose classification cannot be assigned to one alternate allele. Use an allele-specific reference for your assembly. The previous screen has been preserved; this run does not establish a negative result.',
    'genome.clinvar_table_unverified': 'The saved ClinVar findings do not match the selected genome, reference assembly or recorded table. Previous data is preserved. Refresh the annotation with the matching reference before using these findings.',
    'acmg_scan.clinvar_empty': "This ClinVar file yielded no pathogenic or likely-pathogenic variant in the 84 genes of the list — which is not a property of anybody's genome but of the file: most often it carries no GENEINFO field, meaning it is an annotated extract rather than the published ClinVar VCF.",
    'acmg_scan.done': 'The screen has been run: {found} finding(s) in the ACMG secondary-findings genes, {yes} of them for a conversation with a clinician rather than carriership. The table is at {path}, and `scholion acmg` reads it. An empty result is a normal and rather good outcome: it means nothing of this kind was found in what was read, not that there are no genetic risks — structural variants, repeat expansions and pseudogene regions are outside this method.',
    'acmg_scan.no_sample_column': 'This file carries no sample column — positions and alleles, but nobody\'s genotype. A sites-only file cannot say what anybody carries, so nothing was scanned. `scholion genome-status` says what the file is.',
    'acmg_scan.sample_not_found': 'The sample named in `SCHOLION_GENOME_SAMPLE` — {name} — is not in this file. It holds: {names}. Nothing was scanned.',
    'acmg_scan.several_samples': 'This file holds several samples — {names} — and none was chosen. A trio or a joint call puts several people side by side, and reading the first column would screen somebody, possibly a relative, as you. Nothing was scanned. Say which sample is yours: {cmd}',
    'acmg_scan.personal_assembly_unknown': 'The build of your own file could not be established from it — no contig lengths, no provider signature, no `##reference=` line, and no index for the probe that reads the data. Matching a file of unknown build against ClinVar by position is the crossed-build run with one side left blank, so nothing was scanned. If you know the build, say so: `SCHOLION_GENOME_ASSEMBLY=GRCh38 scholion acmg-scan` (or GRCh37).',
    'acmg_scan.no_calls.one': 'At {n} position of the list the genotype was not called (`./.`) and the row was left out of the table: a no-call is neither a reference nor a finding — it is a position the file did not read, and «nothing found» there says nothing.',
    'acmg_scan.no_calls.few': 'At {n} positions of the list the genotype was not called (`./.`) and the rows were left out of the table: a no-call is neither a reference nor a finding — it is a position the file did not read, and «nothing found» there says nothing.',
    'acmg_scan.no_calls.many': 'At {n} positions of the list the genotype was not called (`./.`) and the rows were left out of the table: a no-call is neither a reference nor a finding — it is a position the file did not read, and «nothing found» there says nothing.',
    'acmg_scan.filtered.one': '{n} matching row carries a FILTER other than PASS and is written as `filtered` rather than decided: the caller itself did not stand behind that call, and looking at the position again comes before reporting it.',
    'acmg_scan.filtered.few': '{n} matching rows carry a FILTER other than PASS and are written as `filtered` rather than decided: the caller itself did not stand behind those calls, and looking at the positions again comes before reporting them.',
    'acmg_scan.filtered.many': '{n} matching rows carry a FILTER other than PASS and are written as `filtered` rather than decided: the caller itself did not stand behind those calls, and looking at the positions again comes before reporting them.',
    'paths.region': 'any gene beyond the catalogue — a query over a whole region',
    'paths.why.needs_index': "this file is being read without an index: one pass collected the catalogue's positions, and a region is not a position. `bgzip` + `tabix -p vcf` opens it.",
    'genome.refused.needs_index': "The gene was found in the annotation, and your file is connected — it is simply being read WITHOUT an index. That reader makes one pass and keeps the catalogue's positions; a gene is thousands of positions nobody named in advance, so this question is not answered here. It is not «no variants in this gene»: that would be a statement about you, and nothing measured it. What closes it: an index — `bgzip -c file.vcf > file.vcf.gz && tabix -p vcf file.vcf.gz` — after which every question in this list is answered from the same file.",
    'limits.scope.no_index': 'The genome file has no index, and none of the tools that build one is installed. It is read once from beginning to end, which answers the 54 catalogue loci and everything pharmacogenetic that rests on them. What is NOT answered that way: any gene outside the catalogue, and anything else that needs a whole region — those refuse rather than return an empty list. What closes it: `bgzip` + `tabix -p vcf`.',
    'genome_status.paths_head': 'What this file can be asked, and what it cannot:',
    'genome_status.path_open': '  · {name} — open',
    'genome_status.path_closed': '  · {name} — closed: {why}',
    'paths.loci': 'the locus catalogue (curated positions: {n})',
    'paths.pgx': 'pharmacogenetics — a drug against the genotype',
    'paths.clinvar': 'ClinVar: pathogenic and likely-pathogenic findings',
    'paths.acmg': 'the ACMG secondary-findings list (84 genes)',
    'paths.pgs': 'polygenic scores',
    'paths.why.no_genome': 'no genome is connected',
    'paths.why.input_too_narrow': 'this input cannot carry the answer — `scholion limits` says what would',
    'paths.why.scan_not_run': 'the annotation for this file has not been produced yet — this path reads a table, and the table is not there. `scholion doc preparing-the-genome` has the step that writes it.',
    'paths.why.not_sequenced': 'this input is a chip, not a sequence: it reads the positions somebody chose, and a gene is a stretch nobody chose. A sequenced genome (a VCF) opens it.',
    'genome.refused.not_sequenced': "The gene was found in the annotation, and the input connected is a genotyping chip. A chip reads the positions its maker chose — a few hundred thousand — and a gene is a stretch of thousands of positions nobody chose, so this question is not answered here. It is not «no variants in this gene»: nothing looked. What answers it: a sequenced genome (a VCF), from which every question in this list is answered.",
    "genome_status.reader": "Reader: {reader}",
    "genome_status.not_ready": "**Genome found, but not ready to read:** {reason}",
    "genome_status.no_index": "no .tbi index",
    "genome_status.assembly_unknown_actions": "Three ways to settle it, cheapest first:\n  1. **If you know who sequenced you** — the build is named in their report, and one variable is enough: `SCHOLION_GENOME_ASSEMBLY=GRCh37 scholion genome-status` (or GRCh38, or T2T-CHM13v2.0).\n  2. **Read it off the header:** `bcftools view -h {path} | grep -E '##(contig|reference)'` — a `length=` beside chr1 answers it: 249250621 is GRCh37, 248956422 is GRCh38, 248387328 is T2T.\n  3. **Write the contigs in once**, so the file answers for itself from now on: `bcftools reheader -f <reference>.fai {path}`.",
    "genome_status.assembly_mismatch": "**The genomic layer is off: this file is called against {found}, and the coordinate catalogue is in {want}.** The same variant sits at different positions in different builds — APOE rs429358, for instance, is at 19:44,908,684 in GRCh38 and at 19:45,411,941 in GRCh37. Asking one coordinate of the other file lands in a different gene, and the answer would be wrong without looking wrong.",
    "genome_status.assembly_fix": "Lift the file over to {want} (`CrossMap` or `bcftools +liftover` with the chain file), or re-call from the alignment against that build. Nothing is lifted over on the fly here on purpose: converting coordinates silently would add the kind of error this layer exists to remove. Everything outside the genome — labs, prescriptions, wearables — is unaffected.",
    "genome_status.coordinates_secondary": "read at {assembly} coordinates — the catalogue carries {have} of its {total} loci in that build, and the rest are not read out of this file rather than guessed at. Nothing is converted between builds.",
    "genome_status.assembly_ok": "Assembly: {found}",
    "genome_status.assembly_unknown": "**Assembly: not established.** The header carries no contig lengths and no `##reference` line, and no variant turned up past the end of chromosome 1 in GRCh38 — so the data did not settle it either. Answers are being computed as if the file were {want}; if it is not, every genomic answer is about the wrong position.",
    "genome_status.unusable_plain": "**A genome file is right there and cannot be read yet:** {path} — it is a plain `.vcf`. The readers seek into the file, so it has to be block-compressed and indexed first. This is one command, not a different file.",
    "genome_status.unusable_gzip_not_bgzip": "**A genome file is right there and cannot be read yet:** {path} — it was compressed with ordinary gzip rather than bgzip. It looks right and `tabix` will refuse it with a message about the format that explains nothing.",
    "genome_status.unusable_fix": "Fix it with: {cmd}",
    "genome_status.unusable_truncated": "**A genome file is right there and cannot be read yet:** {path} — it ends without the end-of-file block bgzip always writes last, so it was cut short by a copy or a download that did not finish. Nothing is read out of it: every position past the cut would have answered «reference». Get a complete copy and compare the sizes.",
    "genome_status.unusable_pass_failed": "**A genome file is right there and could not be read to the end:** {path} — the pass over it stopped part-way, most often on a damaged block. Nothing is read out of it, because a position past the failure would answer «reference».",
    "genome_status.build_index": "Build the index: tabix -p vcf <file>",
    "genome_status.no_vcf": "**The full VCF is not connected** — the genome side answers "
                            "«the database is not connected».",
    "genome_status.how_to_get": "How to obtain one: `scholion doc preparing-the-genome`.",
    "genome_status.gaps": "Gaps (target genes with no data): {genes}",

    # ── genome updates (a fresh ClinVar against the personal VCF) ────────
    "genome_updates.not_run": "No check against a fresh ClinVar has been run yet "
                              "(there is no genome/whats_new.json).",
    "genome_updates.last_checked": "**Last check:** {date}",
    "genome_updates.release": "ClinVar release: {release}",
    "genome_updates.new": "New",
    "genome_updates.changed": "Changed",

    # ── result of a writing command ──────────────────────────────────────
    "write.failed": "not done",
    "write.saved": "Saved",

    # ── plural examples, kept because the mechanism needs at least one ──
    "count.markers.one": "{n} marker",
    "count.markers.many": "{n} markers",
    "count.markers.few": "{n} markers",

    # ── 0.6.0, task 192: containers, one per person ────────────────────
    "web.patient.pick": "Patient",
    "web.mode.label": "Display mode",
    "web.mode.personal": "Personal",
    "web.mode.visit": "Visit",
    "web.mode.today": "Today",
    "web.header.container_stamp": "Container {id} · engine {version}",
    "web.patient.not_switched": "The patient was not switched.",
    "container.changed_session": "The patient changed: this conversation began with container {was}, and the active one is now {now}. Nothing was read. To work with {now}, start a new conversation.",
    "tool.container_line": "Container: {id}.",
    "rules.no_tool_persons_act": "no tool: listing, switching, exporting or erasing containers is the person's own act",
    "container.unknown": "There is no container with ID {id} on this workstation. `scholion patients` lists them.",
    "container.missing": "The folder of container {id} is no longer where the workstation recorded it. Nothing was read in its place; `scholion patients` shows where it was.",
    "container.workstation_unreadable": "The workstation file {path} cannot be read ({error}). No container is chosen from a file that does not read: fix it (it is JSON) or move it aside.",
    "container.changed": "The patient changed while this was running: it began with container {was}, and the active one is now {now}. No result is returned. Check the operation's status before running it again.",
    "container.identity_unreadable": "The container identity cannot be read ({error}). Restore its original identity file; no replacement ID was created.",
    "import_csv.personal_profile_required": "This profile holds demonstration or other-person data. Choose an empty personal profile before importing a CSV batch. Nothing was written or erased.",
    "container.env_wins": "SCHOLION_REPO_DIR or SCHOLION_PROFILE_DIR names the data directory for this shell, so containers are not used while it is set.",
    "container.no_workstation": "This machine holds one person's data. `scholion init --patient` adds a container for another person.",
    "container.bad_id": "«{id}» cannot be an ID: 3 to 32 letters, digits or hyphens.",
    "container.root_is_set": "Containers are already made under {root}. The root is changed in the workstation file, not with --root.",
    "container.id_taken": "ID {id} is already on this workstation.",
    "container.folder_taken": "{path} already holds files. A new container starts in an empty folder.",
    "cli.patient_needs_id": "--patient takes an ID, for example --patient p-7kq2mx. `scholion patients` lists them.",
    "cli.init_patient_id": "init --patient makes a new container; to give it your own ID, put it after --id.",
    "init.patient_root": "Containers are made under {root}.",
    "init.patient_adopted": "The data directory used until now is container {id}. It stays where it is and stays active.",
    "init.patient_made": "✓ new container {id}: {path}",
    "init.patient_own_id": "  Your own ID: Scholion cannot check that it names nobody. Keep the table «ID ↔ person» at the clinic.",
    "init.patient_active": "  It is the active container: every command reads it.",
    "init.patient_next": "  To work with it: scholion use {id}",
    "patients.alone": "One person's data on this machine: {path} (container {id}).",
    "patients.no_id": "no ID yet, written at the first save",
    "patients.add_hint": "`scholion init --patient` adds a container for another person.",
    "patients.h": "Containers on this workstation: {n} (made under {root})",
    "patients.active_mark": "  ← active",
    "patients.empty": "no data yet",
    "patients.gone": "folder missing",
    "use.done": "Now working with {id}{label}. Every command reads this container until the next `use`.",

    # ── the CLI: what a command prints when it is done ────────────────
    "init.dir_created": "✓ data directory: {path}",
    "init.written": "  created: {files}",
    "init.skipped": "  already there, left alone: {files} — to overwrite: --force",
    "init.demo_notice": "  This is a FICTIONAL person, not anybody's real data.",
    "init.demo_next": "  Have a look:  scholion overview   ·   scholion serve",
    "init.why_sex_asked": "Two questions now save a wrong number later: six reference intervals (testosterone, ferritin, creatinine, haematocrit, haemoglobin, uric acid) differ by sex, and lab forms print age-banded rows. Press Enter to skip either.",
    "init.ask_sex": "  sex (male / female, Enter to skip): ",
    "init.ask_birth_year": "  year of birth (Enter to skip): ",
    "init.sex_not_recorded": "Sex and year of birth are not recorded. Six markers will be shown WITHOUT a reference interval rather than against a possibly wrong one — `scholion profile --sex male|female --birth-year YYYY` when you want them back.",
    "init.next_steps": "  Next — whichever you have:\n"
                       "     lab PDFs in a folder   scholion ingest-labs \"<folder>\"\n"
                       "     a prescription list    scholion add-med \"<name>\" --dose \"...\"\n"
                       "     nothing yet            scholion demo   (a fictional person, to look around)\n"
                       "  Then:  scholion serve   opens the whole thing in a browser.",
    "tools.only_for_genome": "\nThe rest of this message is about the GENOME track only — building a VCF "
                             "from raw reads.\nLab results, prescriptions and a consumer-array file need "
                             "none of it; the application already works.",
    "skill.file_missing": "✗ the instruction file was not found: {path}\n  The package looks "
                          "incompletely built — reinstall it.",
    "assistant.context_saved": "Context saved: {path} ({chars} characters).",
    "assistant.context_personal": "⚠️ The file contains personal medical data.",
    "ingest.not_ingested_header": "Files nothing was taken from: {n} — each is named, with the reason:",
    "ingest.not_ingested_more": "… and {n} more",
    "ingest.conflict": "conflict: {marker} on {date} — kept {kept}, the other form said {other}",
    "ingest.repeat": "repeat: {marker} was measured twice on {day} ({first} and {second}) — `scholion lab-draw --day {day}` records what stood between them",
    "ingest.labs_done": "Files processed: {files}, points: {points}, skipped: {skipped}.",
    "ingest.same_day_replaced": "  · {marker}: the point of {date} stood in for {replaced} — one draw, one point; what the earlier entry recorded about it was carried over",
    "ingest.errors_footer": "⚠ {files} raised an error inside the reader and are listed above; the rest of the folder was processed. The exit status is non-zero so that a script does not take this for a clean run.",
    "count.files_errored.one": "{n} file",
    "count.files_errored.few": "{n} files",
    "count.files_errored.many": "{n} files",
    "ingest.no_folder": "no folder of PDFs was given",
    "ingest.studies_done": "Conclusions in total: {total}; {added} added, {updated} updated, "
                           "{seen} files looked through. {hint}",
    "ingest.garmin_done": "✓ Lifestyle rebuilt: {metrics} metrics, range {range}. Written to {out}",
    "ingest.garmin_backup": " (backup: {path})",
    "ingest.manifest_moved": "The list of files already read now lives beside the profile, in {new}; "
                             "what it held at {old} came along (carried over: {entries}), so nothing "
                             "is read as new because of the move.",

    # ── the assistant layer: the status board and the audit of its own code ───
    "common.yes": "yes",
    "common.no": "no",
    "assistant.scan_core": "core: {files} files, {lines} lines",
    "assistant.scan_ingest": "data preparation: {files} files, {lines} lines",
    "assistant.scan_ingest_absent": "data preparation: not in this build",
    "assistant.verdict_clean": "no calls to language models",
    "assistant.verdict_hits": "calls found — worth a look",
    "assistant.engine.parsing": "reading PDF forms and entering the markers (an ordinary "
                                "parser, not a model)",
    "assistant.engine.flags": "flags against the corridors printed on your own forms, trends, "
                              "«at the edge»",
    "assistant.engine.genome": "genome: ClinVar findings, ACMG SF, polygenic risks, the "
                               "longevity layer",
    "assistant.engine.pgx": "pharmacogenetics: CPIC phenotypes, star alleles, HLA",
    "assistant.engine.second_opinion": "a second opinion on a drug: genome × labs × "
                                       "interactions × ClinVar",
    "assistant.engine.checklist": "the checklist for the next blood draw, biological age, "
                                  "n-of-1 experiments",
    "assistant.engine.goals": "goals, the dashboard of movement towards them, lifestyle and "
                              "body composition",
    "assistant.adds.narrative": "a coherent reading instead of a table: what matters here and "
                                "what is noise",
    "assistant.adds.provenance": "an explanation of where a conclusion came from, with the "
                                 "source named",
    "assistant.adds.what_if": "answers to «what if» — from your data, not in general",
    "assistant.adds.questions": "a list of questions for the doctor before the appointment",
    "assistant.adds.curated": "updates to the profile's curated texts (the brief, the focus, "
                              "the goal)",
    "assistant.curated.brief": "Lifestyle brief",
    "assistant.curated.focus": "Focus of attention",
    "assistant.curated.goal": "Goal for the metrics",
    "assistant.curated.absent": "there is no text — the tab will show the numbers alone, with "
                                "no wording",
    "assistant.curated.unreadable": "the file does not read as JSON",
    "assistant.curated.stale": "data newer than the wording has appeared — the blocks are "
                               "marked as needing a review",
    "assistant.curated.stale_unchecked": "whether data newer than the wording has appeared could not "
                                         "be checked — review it before relying on it",
    "assistant.ep.skill.title": "Claude skill",
    "assistant.ep.skill.installed": "installed: {path}",
    "assistant.ep.skill.ready": "present in the project, but not installed",
    "assistant.ep.skill.missing": "the skill file was not found",
    "assistant.ep.skill.what": "the assistant sees the instruction and calls the project's "
                               "commands itself",
    "assistant.ep.ouroboros.title": "Ouroboros plugin",
    "assistant.ep.ouroboros.ready": "the plugin file is in the project: {path}",
    "assistant.ep.ouroboros.missing": "the plugin file was not found",
    "assistant.ep.ouroboros.how": "point the Ouroboros configuration at this file (get_tools() "
                                  "→ sch_*)",
    "assistant.ep.ouroboros.what": "the sch_* tools become available to whichever model "
                                   "Ouroboros is configured with",
    "assistant.ep.any.title": "Any other model",
    "assistant.ep.any.detail": "works through the context: a text holding a snapshot of the "
                               "state and a list of commands",
    "assistant.ep.any.what": "paste the collected text into a conversation with any model — "
                             "Claude, ChatGPT, Gemini, a local one. The model gets no access "
                             "to the machine: it asks you to run a command and reads the output",
    "assistant.planned": "connecting a third-party model by API key straight from the "
                         "application is the next stage; for now the core deliberately does "
                         "not go to the network for its conclusions",
    "assistant.disclaimer": "The assistant neither prescribes nor withdraws therapy. "
                            "Everything it puts into words is material for a conversation with "
                            "the treating doctor.",
    "assistant.works_without": "The application works without an assistant: {answer}",
    "assistant.code_check": "Code check: {scanned} — {verdict}",
    "assistant.network_lead": "Where the application may reach (only on your command, and only "
                              "the query itself leaves — not the profile and not the genome):",
    "assistant.network_detail": "    a drug name — RxNorm/RxClass, and a translator for "
                                "Russian brand names; rsID — Ensembl; pharmacogenetics — CPIC",
    "assistant.ingest_hosts": "  · data preparation, run by hand: {hosts}",
    "assistant.engine_does_h": "Computed by code:",
    "assistant.adds_h": "Added by the assistant:",
    "assistant.curated_h": "Curated texts:",
    "assistant.entrypoints_h": "Entry points:",

    # ── the assistant layer: the context you paste into any model ─────
    "assistant.ctx.rules": """RULES (mandatory):
1. You do not prescribe therapy and you do not withdraw it. A reading ends in
   questions for the doctor.
2. The numbers below have already been computed by local code from primary data.
   Do not recompute them and do not replace them with «typical» values: if
   something is missing, say so — it is missing.
3. Name the source of every conclusion: the marker and the date, or the command
   that produced it.
4. The reference corridors are taken from this person's printed forms. Do not
   substitute anybody else's.
5. A finding that is absent is not the same as a normal one: the genome has
   coverage, the labs have an age.
""",
    "assistant.ctx.title": "# Scholion context for an assistant\n",
    "assistant.ctx.collected": "Collected: {date}. Below is a snapshot of the state, computed "
                               "by local code.\n",
    "assistant.ctx.personal": "⚠️ This text contains personal medical data. Paste it only "
                              "where you are content for it to be kept.\n",
    "assistant.ctx.connected_h": "\n## What is connected\n",
    "assistant.ctx.markers": "— markers in the profile: {n}\n",
    "assistant.ctx.pgx_genes": "— genes with pharmacogenetics: {n}\n",
    "assistant.ctx.genome": "— the full genome: {state}\n",
    "assistant.ctx.meds_h": "\n## Prescriptions\n",
    "assistant.ctx.no_meds": "— there are no prescriptions in the profile\n",
    "assistant.ctx.med_since": "since {date}",
    "assistant.ctx.med_status": "[not current: {status}]",
    "assistant.ctx.ref_range": " (normal {low}–{high})",
    "assistant.ctx.ref_max": " (normal <{high})",
    "assistant.ctx.ref_min": " (normal >{low})",
    "assistant.ctx.ref_none": " (the form carries no corridor — there must be no flag)",
    "assistant.ctx.abnormal_h": "\n## Abnormalities ({abnormal} of {total} markers)\n",
    "assistant.ctx.abnormal_row": "— {name}: {value} {unit}{ref} · {date} · flag {flag}\n",
    "assistant.ctx.truncated": "— … the first {shown} of {total} are shown. The full list: "
                               "python3 -m scholion labs\n",
    "assistant.ctx.none_row": "— none\n",
    "assistant.ctx.tests_h": "\n## Test proposals and unresolved candidates ({n})\n",
    "assistant.ctx.test_row": "— {suggest} — {why} [{priority}]\n",
    "assistant.ctx.focus_h": "\n## Focus of attention\n— {title}\n",
    "assistant.ctx.commands": """
## Commands whose output you can ask the person for
python3 -m scholion overview             a summary: red flags, gaps, counters
python3 -m scholion second-opinion       a second look before a doctor's visit
python3 -m scholion radar                the health index by body system (0–100)
python3 -m scholion labs                 lab analysis: flags and trends
python3 -m scholion medications          the current treatment regimen
python3 -m scholion markers              the catalogue of markers and their corridors
python3 -m scholion genome-status        is the genome connected, what is missing
python3 -m scholion drug "<drug>"         the drug against the pharmacogenetics
python3 -m scholion prescription "<drug>"  a check of a new prescription
python3 -m scholion suggest-tests        what is worth testing
python3 -m scholion genome --gene <GENE>  a search in the full VCF
python3 -m scholion clinvar | acmg | prs | longevity
python3 -m scholion metrics | lifestyle | goal | focus | brief
python3 -m scholion phenoage --panels    the completeness of the biological-age panels
python3 src/ingest/draw_checklist.py           the form for the next blood draw (steps, tubes)

Do not invent the output of these commands — ask for them to be run and the result sent.
A reading is not a diagnosis but material for a conversation with the treating doctor.
""",

    # ── the Ouroboros tools: what a model reads before it calls one ───
    "tool.sch_check_drug_gene.description": "Check a prescribed drug against the "
                                            "pharmacogenetics in the owner's profile "
                                            "(profile/pharmacogenomics.json: genotypes[] from "
                                            "the BAM + PyPGx star-allele diplotypes in "
                                            "star_alleles, the PharmCAT CPIC report in "
                                            "profile/pharmcat/). Returns the level of "
                                            "significance, the gene involved, the computed "
                                            "phenotype and what to discuss with the doctor. "
                                            "Not a prescription.",
    "tool.sch_check_drug_gene.param.drug": "the name of the drug (Russian/English)",
    "tool.sch_analyze_labs.description": "A reading of the owner's lab results: flags for "
                                         "abnormalities, trends over time, links to the "
                                         "genome. markers is an optional comma-separated list "
                                         "of keys; catalogue=true prints those keys — every "
                                         "marker of the profile with its unit and range.",
    "tool.sch_analyze_labs.param.markers": "marker keys, comma-separated; empty means all of them",
    "tool.sch_suggest_tests.description": "Suggest further tests based on the current lab "
                                          "data, the prescriptions and the gaps in the genome. "
                                          "Material for a conversation with the doctor.",
    "tool.sch_genome_lookup.description": "Find the genotype of any locus in the owner's full "
                                          "genome database (VCF) by rsID or by gene. The "
                                          "coordinates come from a public reference/Ensembl, "
                                          "the genotype from the personal VCF. If the database "
                                          "is not connected, returns the status no_genome.",
    "tool.sch_genome_lookup.param.rsid": "rsID, e.g. rs4149056",
    "tool.sch_genome_lookup.param.gene": "the name of a gene (all of its loci)",
    "tool.sch_check_prescription.description": "A PERSONAL second opinion on a drug against "
                                               "the owner's data: 🧬 their genome (the genes "
                                               "CPIC considers important for the drug + their "
                                               "genotypes and phenotypes), 🧪 their labs (what "
                                               "to monitor and what is already out of range), "
                                               "🔗 their current prescriptions (interactions). "
                                               "Works for ANY drug (recognised through RxNorm, "
                                               "the genes through CPIC by rxcui). Russian "
                                               "names are accepted.",
    "tool.sch_check_prescription.param.drug": "the name of the drug (Russian/English)",
    'tool.sch_ingest_labs.description': 'Import dated laboratory forms and FHIR bundles (kind=labs), or conclusions, imaging and Lumiflex CGM application PDFs (kind=studies). Studies require a preview followed by its exact confirmation token. Printed sensor statistics and chart approximations remain separate from laboratory measurements.',
    "tool.sch_ingest_labs.param.folder": "the path to the folder of lab PDFs",
    "tool.sch_health_metrics.description": "The owner's personal health metrics "
                                           "(profile/metrics.json): age, BMI, sleep, weight, "
                                           "steps, activity and trends. For the «lifestyle» "
                                           "context.",
    "tool.sch_lifestyle.description": "This profile's historical lifestyle data, from "
                                      "whichever wearable and scales fed it "
                                      "(profile/wearable_trends.json): MONTHLY trends (3-month "
                                      "smoothing) of weight, BMI, body fat share, muscle mass, "
                                      "VO2max, resting heart rate, HRV, stress, Body Battery, "
                                      "steps and activity, plus a summary of workouts and a "
                                      "fitness score. Worth taking into account when reading "
                                      "metabolic risk and advising on training load.",
    "tool.sch_clinvar_findings.param.limit": 'Maximum number of findings to return. Use 0 to return all findings.',
    "tool.sch_clinvar_findings.description": "The owner's clinically significant findings from "
                                             "ClinVar × the personal VCF "
                                             "(genome/clinvar_hits.tsv, produced by "
                                             "annotate_clinvar.sh). Pathogenic and risk "
                                             "variants the patient carries. If it has never "
                                             "been run, returns not_run.",
    "tool.sch_prs.description": "Read saved polygenic scores (PGS Catalog) with evidence and limitations. A percentile is a population rank, not a probability of disease. Models often use European cohorts. Keep research findings separate from clinical decisions. Preserve model_changed_from and validity_note. Preview an optional comparison with compare, then ask for consent before confirm=true.",
    "tool.sch_longevity.description": "The owner's genetic longevity layer (LongevityMap × "
                                      "VCF, profile/longevity_findings.json): APOE ε status "
                                      "and the well-studied markers (FOXO3 and others) plus "
                                      "significant carrier states by gene. A catalogue of the "
                                      "literature, not a risk estimate.",
    "tool.sch_phenoage.description": "The owner's biological age (PhenoAge, Levine 2018) from "
                                     "9 routine markers. STRICTLY from a single panel: every "
                                     "marker from one blood draw. If a marker is missing from "
                                     "the panel the tool does NOT compute and returns the list "
                                     "of what to add to the next draw (substituting values "
                                     "from earlier panels is forbidden). panel: 'YYYY-MM', "
                                     "'latest' (the default) or 'panels' — an overview of how "
                                     "complete every panel is.",
    "tool.sch_phenoage.param.panel": "YYYY-MM | latest | panels",
    "tool.sch_provenance.description": "The reverse check of the labs: for EVERY point in "
                                       "profile/labs.json a printed source form is looked for "
                                       "(or the point is verified as a correctly computed "
                                       "derivative). Complements sch_ingest_labs/reconcile, "
                                       "which go the other way. The verdict «manual» means "
                                       "«confirmed by nothing» — such a point must not be "
                                       "presented as a fact. refresh=true re-reads every PDF "
                                       "from scratch (slow).",
    "tool.sch_provenance.param.refresh": "re-read every form instead of taking labs_coverage.json",
    "tool.sch_overview.description": "The main screen of this profile: how many markers are "
                                    "measured, how many are outside their range and in which "
                                    "direction, what tests are pending, what the genome layer "
                                    "knows. Start here when the question is broad — it names "
                                    "the parts worth asking about next.",
    "tool.sch_second_opinion.description": "One page for a conversation with a doctor: the "
                                          "health index by body system, the current lab "
                                          "abnormalities grouped by the system they belong to, "
                                          "the pharmacogenetic watch list against the "
                                          "prescriptions on file, and the tests still worth "
                                          "taking. Says of each drug whether the genotype was "
                                          "read or the general rule is being printed. Use it "
                                          "when the person is preparing for a visit to a "
                                          "physician or asks for a summary to take to one.",
    "tool.sch_limits.description": "WHAT THIS DATA CANNOT ANSWER, and what would close each "
                                  "gap. Read it before making any negative statement: «nothing "
                                  "found» is only meaningful next to what was looked at. Names "
                                  "the cell of the input × trait-architecture matrix the answer "
                                  "sits in, the measured coverage, and every claim the profile "
                                  "does not support.",
    "tool.sch_limits.param.bed": "true to get, instead of the report, the genes a «nothing found» cannot rest on — as a BED a laboratory can re-read, worst gene first",
    "limits.exact_bed.unknown_panel": "Unknown panel. Choose ACMG, ROMG, PGX or HLA.",
    "limits.exact_bed.no_bam": "No alignment is available for this profile.",
    "limits.exact_bed.no_index": "The alignment index is missing.",
    "limits.exact_bed.no_samtools": "Install samtools to measure the exact intervals.",
    "limits.exact_bed.no_reference": "The indexed CRAM reference is missing.",
    "limits.exact_bed.unreadable": "The alignment cannot be read.",
    "limits.exact_bed.build": "The alignment assembly is unsupported or differs from the selected genome.",
    "limits.exact_bed.changed": "The inputs changed during measurement. Run the export again.",
    "limits.exact_bed.no_regions": "No selected region could be measured; see the reasons.",
    "limits.exact_bed.result": "Selected genes measured: {measured}/{total}. Low-depth intervals: {n}.",
    "tool.sch_limits.param.exact": "With bed: measure exact low-depth intervals in the selected alignment; this can take time.",
    "web.genome.exact_bed_link": "Measure and export exact low-depth regions (BED)",
    "web.genome.exact_bed_note": "Primary gene intervals for ACMG, ROMG, pharmacogenetics and HLA. The calculation may take time; unavailable regions are listed in the file.",
    "tool.sch_limits.param.panel": "with bed: only genes of these panels, comma-separated (ACMG, PGX, HLA …); empty means every panel",
    "limits.bed_never_computed": "coverage has never been measured for this profile — run `scholion coverage` over your alignment first (it needs samtools and the BAM); without it there is no list of what was not read",
    "limits.exact_bed_written": "BED written: {path} (low-depth intervals: {n})",
    "limits.bed_written": "BED written: {path} (genes: {n})",
    "limits.bed_no_coordinates": "the coverage table names the weak genes but not their intervals, and coordinates are not invented from a gene name here: {genes}. Re-run `scholion coverage`, which records them",
    "limits.coverage_closes": "Run `scholion coverage` — it needs samtools and the BAM, and it writes profile/callability.tsv.",
    "web.genome.weak_bed": "Genes read below the floor: {n}. A «nothing found» over them is a statement about the file, not about you.",
    "web.genome.weak_bed_link": "Download the BED for a laboratory — these genes, worst first",
    "tool.sch_check_drug_gene.title": "Check a drug against the genome",
    "tool.sch_analyze_labs.title": "Laboratory results and trends",
    "tool.sch_suggest_tests.title": "Which tests to take next",
    "tool.sch_genome_lookup.title": "Look up a locus or gene",
    "tool.sch_check_prescription.title": "Second opinion on a prescription",
    "tool.sch_health_metrics.title": "Personal metrics",
    "tool.sch_lifestyle.title": "Lifestyle and wearables",
    "tool.sch_clinvar_findings.title": "ClinVar findings",
    "tool.sch_prs.title": "Polygenic scores",
    "tool.sch_longevity.title": "Longevity findings",
    "tool.sch_goal.title": "Movement toward the goal",
    "tool.sch_phenoage.title": "Biological age (PhenoAge)",
    "tool.sch_provenance.title": "Where each value came from",
    "tool.sch_ingest_labs.title": "Read a folder of lab forms",
    "tool.sch_overview.title": "Overview of the profile",
    "tool.sch_second_opinion.title": "Pre-visit second opinion",
    "tool.sch_limits.title": "What the data cannot support",
    "tool.sch_rules.title": "Safety rules for relaying answers",
    "tool.sch_sources.title": "Reference sources and their dates",
    "tool.sch_lab_draw.title": "Record why a day has two draws",
    "tool.sch_marker_propose.title": "Propose a name for an unknown marker",
    "tool.sch_array.title": "Genotyping array status",
    "tool.sch_flag_rate.title": "How often each flag fires",
    "tool.sch_radar.title": "Radar of body systems",
    "tool.sch_focus.title": "The current focus",
    "tool.sch_focus_log.title": "Write a journal entry",
    "tool.sch_brief.title": "Lifestyle brief",
    "tool.sch_acmg.title": "ACMG secondary findings",
    "tool.sch_goal_suggest.title": "Suggested goal targets",
    "tool.sch_lipid_genetics.title": "Lipid genetics",
    "tool.sch_screen.title": "Screen a class of disease",
    "tool.sch_system.title": "Card of one body system",
    "tool.sch_version.title": "Version and available update",
    "tool.sch_update.title": "Install a newer build",
    "tool.sch_recompute.title": "Recompute what the data needs",
    "tool.sch_medications.title": "Current prescriptions",
    "tool.sch_genome_status.title": "Genome connection status",
    "tool.sch_selfcheck.title": "Integrity check of the profile",
    "tool.sch_capabilities.title": "What this build can do",
    "tool.sch_rules.description": "The safety rules this product is operated under, in full. Read them BEFORE relaying any answer from the other tools: they say how this product's answers may be retold and what must not be said about this data, and among Scholion's own documents they come first. A model reaching Scholion through the tool interface receives no instruction with it — this is where it comes from.",
    "tool.sch_radar.description": "The health index by body system, 0–100 each, with the change "
                                 "since the previous measurement and the markers that moved. "
                                 "The denominator is the panel declared for the system, not the "
                                 "part of it that happens to be measured — a system with two "
                                 "values out of nine says so.",
    "tool.sch_focus_log.description": "Write one line into the journal of the current focus: what happened on a given day — alcohol, a dose taken as needed, a late meal, a free-text note. One of the four tools that write, and it may only record what the person just said happened. Never put an inference here: the journal is what a later analysis reads, and an entry that already holds the conclusion makes that analysis circular. An entry for a date that already exists replaces it; an entry with nothing in it deletes that date.",
    "tool.sch_focus_log.param.date": "the day the episode belongs to, YYYY-MM-DD",
    "tool.sch_focus_log.param.alcohol": "what was drunk, in the person's own words — «a glass of dry red», «two beers». Leave empty if there was none",
    "tool.sch_focus_log.param.factors": "the journal's yes/no factors that happened that day, comma-separated, by the names profile/focus.json gives them",
    "tool.sch_focus_log.param.atenolol": "kept for older callers: the same as factors=atenolol",
    "tool.sch_focus_log.param.late_meal": "true if the last meal was late",
    "tool.sch_focus_log.param.note": "anything else the person said about that day, verbatim",
    "tool.sch_focus_log.done": "Written into the journal: {date} ({action}).",
    "tool.sch_focus.description": "The one task this profile is concentrating on right now: the "
                                 "live metric, the path baseline → now → target, the levers "
                                 "drawn from the person's own data, and the episode log. Empty "
                                 "when nothing is set, which is a legitimate answer.",
    "tool.sch_brief.description": "The lifestyle brief: live numbers from the wearable and the "
                                 "scales together with the curated wordings from the profile, "
                                 "each marked as fresh or stale against its own watch interval.",
    "tool.sch_acmg.description": "ACMG SF v3.3 secondary findings — the actionable minimum "
                                "across 84 genes, with the reporting rules applied (recessive "
                                "genes only when biallelic, and so on). Says plainly when the "
                                "scan has not been run, which is not the same as a clean result "
                                "— and sch_recompute then offers the scan as a step.",
    "tool.sch_goal_suggest.description": "Proposes a target for each marker there is enough "
                                        "evidence to propose one for, and says where each number "
                                        "came from: a clinical association with its citation, "
                                        "the person's own best with the date and the count behind "
                                        "it, or the laboratory corridor. Lists what it declined "
                                        "to propose for, and why. READ-ONLY — it writes nothing.",
    "tool.sch_lipid_genetics.description": "The inherited side of the lipid profile: carriage of "
                                          "a PCSK9 loss-of-function variant and the Lp(a) value, "
                                          "in one answer because each is misread alone. Carries "
                                          "the population caveat where carriage means little, and "
                                          "the reason a polygenic estimate of Lp(a) cannot stand "
                                          "in for measuring it.",
    "tool.sch_goal.description": "The goal set in this profile (profile/health_goals.json): "
                                 "the now→goal table and the reference points. The CURRENT "
                                 "values are LIVE, from the single model (labs.json + "
                                 "wearable_trends.json). Use it to judge how close the profile "
                                 "is to its own goal and what is holding it back. The goal and "
                                 "the measure of progress are whatever that file says they are; "
                                 "if it is absent, no goal has been set.",

    # ── the Ouroboros tools: what a call reports back ─────────────────
    "tool.ingest_labs.done": "Files processed: {files}, points added: {points}, skipped: "
                             "{skipped}.",

    # ── verdicts and status lines computed by the engine ──────────────
    "disclaimer.general": "Not a diagnosis and not a prescription. Material for a conversation "
                          "with the treating doctor. The assistant does not change therapy "
                          "(see ASSISTANT-RULES.md).",
    "disclaimer.short": "Not a diagnosis. Material for a conversation with the treating doctor.",
    "disclaimer.prs": "A polygenic score is a statistical proxy, not a diagnosis. The models "
                      "are trained mostly on European cohorts; a percentile is a position in "
                      "the population, NOT a probability of disease. To be discussed with a "
                      "doctor.",
    "common.na": "n/a",
    "phenotype.not_covered": "the gene is not covered by the patient's data (a further test is "
                             "needed)",
    "phenotype.no_model": "there is no phenotype model for the gene — see the markers found",
    "phenotype.no_markers": "the gene's markers are absent from the patient's data",
    "phenotype.normal_default": "normal (by default)",
    "drug.no_name": "No drug was named.",
    "drug.nothing_notable": "Nothing notable in the markers available.",
    "drug.nothing_notable_ask": "Nothing notable in the markers available; check with the doctor.",
    "drug.not_found": "The drug «{drug}» was found neither in the project database nor in the "
                      "international RxNorm database (there may be no network, a typo, or a "
                      "narrow brand name). Enter the international name (INN) or discuss it "
                      "with the doctor / the package leaflet.",
    "drug.class_unknown": "class not determined",
    "drug.online_headline": "«{drug}» was found in the international RxNorm "
                            "database{class_note}. There is no direct pharmacogenetic marker "
                            "for it in the project database{tail}",
    "drug.online_class_note": " (class: {classes})",
    "drug.online_check_interactions": ". Interactions by class are checked below.",
    "drug.online_ask_doctor": "; to be assessed with the doctor.",
    "interactions.no_rules": "The drug was recognised (class: {atc}), but the database holds "
                             "no interaction rules for that class yet. Assess it with the "
                             "doctor.",
    "interactions.unknown_drug": "The drug was recognised neither locally nor in the "
                                 "international database. Check the spelling or discuss it "
                                 "with the doctor.",
    "prescription.class_undefined": "not determined",
    "gene.covered_by_vcf": "the full genome database covers the gene; the phenotype by star "
                           "alleles comes through PyPGx",
    "gene.needs_diplotype": "this gene is decided by the full diplotype — copy number and phase — and a single tag SNP cannot establish it",
    "gene.diplotype_closes": "what closes it: a star-allele call over your reads (PyPGx or PharmCAT, which read copy number), or a laboratory pharmacogenetic report that states the diplotype. A variant file on its own does not close it, however complete it is",
    "gene.vcf_pending": "the full genome database is being prepared (Track 2) — your variants "
                        "for this gene will be pulled in then",
    "near.no_history": "no history",
    "near.moved_from_baseline": "{delta} % against the personal baseline {baseline}",
    "bmi.under": "underweight",
    "bmi.normal": "normal",
    "bmi.over": "overweight",
    "bmi.obese": "obesity",
    "prs.from_a_genome_not_attached": "Computed on {date} from a genome file that is not "
                                      "attached right now. The numbers are stored results, not "
                                      "a live reading — which is why they can sit beside a "
                                      "«no data» mark for the VCF without either being wrong. "
                                      "Reconnect the file to recompute them.",
    "prs.not_computed": "The polygenic scores have not been computed yet (there is no "
                        "profile/prs_results.json).",
    "prs.weight_mass_low": "the model's variants were mostly found, but they carry only {pct} % of its WEIGHT — the percentile would be computed from a different model than the one published",
    "prevalence.flag.abnormal": "outside the reference interval",
    "prevalence.flag.near_limit": "inside the interval but pressed against its edge",
    "prevalence.flag.norange": "no corridor to compare against",
    "prevalence.flag.threshold": "a clinical action threshold crossed",
    "prevalence.title": "**How often each flag fires** — the check this project asks for before any interpretation",
    "prevalence.how_to_read": "A flag that marks nearly every object carries no information, however plausible its formula. This is arithmetic, not a verdict: a person whose panel really is all abnormal should see every marker flagged, and a rule that hid those flags because there were many would be worse than the defect it fixed.",
    "prevalence.row": "{what} — {hit} of {looked_at} ({pct} %)",
    "prevalence.notable": "⚠ fires on {pct} % of what it looked at — worth asking whether the rule is describing the person or the ruler",
    "prevalence.none": "nothing to measure yet: no laboratory markers are loaded",
    "prs.integrity_double": "coverage >1 — positions in the target VCF were counted twice (a "
                            "SNP and an indel at one coordinate); rebuild the input with "
                            "prs_genotype_sites.sh and recompute",
    "prs.category_other": "Other",
    "longevity.not_built": "The longevity layer has not been built yet (there is no "
                           "profile/longevity_findings.json).",
    "sources.chosen_folder": "chosen folder · {path}",
    "sources.data_h": "**Where the profile's data comes from** — one line per domain, as the page shows it",
    "sources.local_folder": "local folder · {path}",
    "sources.labs": "Laboratory studies",
    "sources.medications": "Doctor's prescriptions",
    "sources.metrics": "Personal health metrics",
    "sources.lifestyle": "Lifestyle (wearable devices)",
    "sources.genome_vcf": "Full genome (VCF)",
    "sources.clinvar": "Clinically significant variants",
    "sources.clinvar_origin": "the international ClinVar database (NCBI)",
    "sources.ensembl": "rsID coordinates and annotations",
    "sources.ensembl_origin": "the international Ensembl REST database (GRCh38)",
    "sources.pgx": "Pharmacogenetics gene↔drug",
    "sources.pgx_origin": "the international CPIC / PharmGKB guidelines (a curated copy)",
    "sources.interactions": "Drug interactions",
    "sources.interactions_origin": "a curated database by class (CPIC / package leaflets)",
    "sources.catalog": "Catalogue of loci (coordinates)",
    "sources.catalog_origin": "the international Ensembl GRCh38 database",
    "sources.test_rules": "Rules for suggesting tests",
    "sources.correction_routes": "Correction routes, if a decision to correct has been made",
    "sources.correction_routes_origin": "Written by hand from named studies, each rule at evidence level A or B with a recheck; never derived from the other bases.",
    "sources.test_rules_origin": "the project's rules (curated)",
    "radar.domain.lipids": "Lipids",
    "radar.domain.cardio": "Heart and vessels",
    "radar.domain.glucose": "Carbohydrate metabolism",
    "radar.domain.inflammation": "Inflammation",
    "radar.domain.thyroid": "Thyroid",
    "radar.domain.adrenals": "Adrenal glands",
    "radar.domain.gonads": "Gonads",
    "radar.domain.growth": "Growth axis",
    "radar.domain.pancreas": "Pancreas",
    "radar.domain.liver": "Liver",
    "radar.domain.micronutrients": "Vitamins",
    "radar.domain.renal": "Kidneys",
    "radar.domain.immune": "Immunity",
    "radar.domain.musculoskeletal": "Musculoskeletal system",
    "radar.domain.amino_acids": "Amino acids and protein",
    "system.panel_group.bcaa": "Branched-chain amino acids",
    "system.panel_group.urea_cycle": "Urea cycle",
    "system.panel_group.methionine_cycle": "Methionine metabolism",
    "system.panel_group.phe_tyr": "Phenylalanine → tyrosine",
    "system.panel_group.sulfur": "Sulphur amino acids",
    "system.panel_labs.groups_head": "The panel by pathway — how the panel author reads it; a marker may stand in two groups",
    "system.panel_labs.group": "{label}: measured {measured} of {total}",
    "system.panel_labs.not_measured": "not measured",
    "system.panel_labs.display_only": "a value only: not scored, and nothing is read from it",
    "system.panel_labs.companions": "read beside: {list}",
    "system.panel_labs.possible_causes": "Reference contexts, not established causes: {list}",
    "system.panel_labs.causes_head": "Shared reference contexts — no cause is established by these values; not scored or ranked.",
    "system.panel_labs.companion_missing": "{name} — not measured",
    "system.panel_labs.head": "the system's long laboratory panel — shown, not scored marker by marker; the share of it outside its corridor enters the score as one term. Measured: {measured} of {total}",
    "system.panel_labs.ratio_printed": "{name}: {value} as printed ({date})",
    "system.panel_labs.ratio_computed": "{name}: {value}, computed from its components of {date}",
    "system.panel_labs.ratio_missing": "{name}: not computed — not measured: {missing}",
    "system.panel_labs.ratio_not_same_day": "{name}: not computed — its components were not measured on the same day",
    "system.panel_labs.ratio_not_computable": "{name}: not computed — a component is zero",
    "system.panel_labs.no_range": "no published range; a value, not a deviation",
    "system.panel_labs.term": "the panel counts as one term of the score: outside the corridor {outside} of {judged}, term {score}/100",
    "radar.domain.fitness": "Fitness",
    # ---- a body system as one subject (task 168): questions, baskets, reasons ----
    "system.q.pending": "{gene} {rsid} is named in the panel of this system, and the phrase for the state found ({state}) has not been written — is there anything in it to discuss?",
    "system.q.risk_allele": "{gene} {rsid} is named in the panel, and the author has not named the risk allele — which allele is the one to read?",
    "system.q.expect": "the author expects {marker} to be {direction} with this genotype at {gene} {rsid}; the last value is {value} {unit} ({date}), {position} the corridor {corridor}, movement {from_value} → {to_value} — does the picture agree?",
    "system.q.expect_gap": "the panel's positions {positions} expect a direction on {marker}, and {marker} has never been taken — is it worth taking to answer them?",
    "system.q.moi": "{gene} is recessive ({moi}): one copy of the named allele at {rsid} is carriership, not risk — is the second allele worth looking at?",
    "system.q.gap": "markers of this system's panel never taken: {markers} — whether they are worth taking is a clinical decision",
    "system.gap_waiting": '; positions of the panel waiting on them: {waiting}',
    "system.direction.lower": "lower",
    "system.direction.higher": "higher",
    "system.direction.None": "in a direction the author did not name",
    "system.position.below": "below",
    "system.position.within": "within",
    "system.position.above": "above",
    "system.position.unknown": "with no corridor beside",
    "system.corridor.up_to": "up to {high}",
    "system.corridor.from": "from {low}",
    "system.state.het": "one copy of the named allele",
    "system.state.hom": "two copies of the named allele",
    "system.state.absent": "the named allele not found",
    "system.state.unread": "not read",
    "system.state.risk_allele_not_declared": "read, risk allele not named by the author",
    "system.state.None": "not determined",
    "system.why.no_current_prescriptions": "no current prescription is recorded in the profile",
    "system.why.none_acts_here": "Current prescriptions have no recorded catalogue link to this system.",
    "system.why.no_target_set": "no clinician's target is recorded on a marker of this system",
    "system.q.target": "{marker}: the last value {value} {unit} ({date}) is within the corridor {low}–{high} and {side} the target {spec} set by {set_by} on {set_on} — is that worth discussing?",
    "system.why.no_lab_half": "this system has no laboratory panel: it is built from wearable metrics",
    "system.why.all_measured_no_rule": "every marker of the panel was measured recently, and no rule fired",
    "system.why.gaps_are_questions": "no rule fired; the markers of the panel never taken stand among the questions, because whether to take them is a clinical decision and not a rule",
    "system.why.no_genetic_panel": "no genetic list for this system is in this build — nothing can be unread where nothing is listed, and that is a statement about the build, not about the person",
    "system.why.no_genetic_half": "this system has no genetic half by design",
    "system.why.all_read": "every row of the genetic half was read",
    "system.why.scan_not_run": "the genome is not readable on this profile, so nothing of the genetic half could be read",
    "system.why.no_rule_fired": "no rule of the test list touches a marker of this system on this profile",
    "system.why.nothing_open": "No additional questions for this system from the available data.",
    "system.next.stale": "{marker}: last measured {date}, more than {months} months ago",
    'system.next.coverage_context': 'These are coverage limits of the measured intervals, not unread genotypes at every position. The flag uses a comparison with the file and an internal coverage floor; it is not a clinical requirement. Check the particular variant and its reading quality when it matters to the clinical question. This list alone does not call for repeat sequencing.',
    'system.read_why.unknown': 'the reading could not be confirmed; inspect the position details',
    'system.read_why.other_variant_at_position': 'a row is present, but its alleles differ from the catalogue entry; check the catalogue and the variant representation',
    "system.next.unread": "{gene} {rsid}: not read in this file ({why})",
    "system.next.unread_gene": "{gene}: not read for this purpose ({why})",
    "system.kind.guideline": 'a guideline weighs it when a drug is chosen',
    "system.kind.pair": 'a drug–gene pair with evidence',
    "system.kind.mechanism": 'explains a marker — a measured effect, no rule follows',
    "system.kind.asked_about": "no clinical guideline, nothing follows",
    "system.kind.no_variant": 'named, and no variant of note',
    "system.kind.unassigned": 'named, kind not yet written',
    "system.read_why.assumed_ref": 'no row at the position — the reference is assumed, not read; a full genome with reference calls, or a coverage table, settles it',
    "system.read_why.presumed_ref": "no row at the position in a whole-genome file, and no alignment here to read it from: taken by the reference",
    "system.closes.presumed_ref": "closes it: an alignment (BAM) beside the profile — `scholion choose-genome --bam /path/to/sample.bam`, then `scholion recompute` reads the position",
    "system.row.depth_unverified": "read from the file; the depth of reading is not verified — the row states none, and no alignment is here to measure it",
    "system.row.presumed_absent": "{gene} {rsid}: the risk allele is absent — taken by the reference: the file has no row here, and no alignment was checked.",
    "system.row.presumed_hom": "{gene} {rsid}: two copies of the named allele — taken by the reference, which carries it: the file has no row here, and no alignment was checked.",
    "system.gen.state.presumed": "taken by the reference",
    "screen.and_presumed": "{rows} of the unread taken by the reference without confirmation — an alignment beside the profile closes that",
    "system.genetics.unreadable": '{gene}: not readable by short-read sequencing — requires a separate method. {reason}',
    "system.read_why.separate_method": 'short-read sequencing cannot read this gene; it requires a separate method',
    "system.closes.separate_method": 'closes it: the method the note names — MLPA, long-read sequencing or a fragment-length assay',
    "system.panel.h": "The segment's panel — the positions a clinician acts on",
    "panel.title": "Panel of the system «{label}» — as the catalogue describes it",
    "panel.list_h": "Panels of the body systems",
    "thematic.title": "Gene panels",
    "genome.literal_passport_incomplete": "The source passport for this literal SNP reading is incomplete or inconsistent. No genotype is reported.",
    "reference.intergenic": "An intergenic position: this source does not assign a gene to it. A nearby gene is not evidence that the variant changes that gene's function.",
    "insight.basis.title": "Sources and refresh",
    "insight.basis.fact": "Observation",
    "insight.basis.knowledge": "Knowledge",
    "insight.basis.date": "Date / version",
    "insight.basis.source": "Source",
    "insight.basis.source_unknown": "Source not recorded",
    "insight.basis.unavailable": "Source file unavailable; recorded data retained",
    "insight.basis.recorded": "Source identities and hashes are recorded witnesses; opening this view does not verify the current contents of the original files.",
    "insight.basis.refresh": "This insight is recalculated when opened. No genome preparation or PGS calculation is started.",
    "thematic.reference_note": "Gene functions and existing variant knowledge, grouped by biological pathway. Membership does not change a system score.",
    "thematic.reading_note": "Readings refer to the listed catalogue positions. They do not establish coverage of the whole gene or exclude other variants.",
    "thematic.reference": "Reference without personal data",
    "thematic.readings": "My catalogue readings",
    "thematic.genes": "Genes: {n}",
    "thematic.regions": "Gene regions: {n}",
    "thematic.positions": "{read} of {total} catalogue positions read",
    "thematic.no_positions": "No individual catalogue position is included for this gene. Its function is reference knowledge; this is not a negative genetic result.",
    "thematic.read_gene": "Read the gene region and coverage",
    "thematic.gene_reading_note": "Catalogue positions and a gene-region search are different checks. Each gene card can read the available variants and coverage in its region on request, including genes without a selected catalogue position.",
    "thematic.read_gene_command": "Gene-region reading: scholion genome --gene {gene}",
    "gene.protein_annotation": "Protein change from the reference",
    "gene.noncoding_rows": "Other variants in the region · {n}",
    "gene.annotation_scope": "These are observed sequence differences and technical protein annotations, not a pathogenicity assessment. Curated variant interpretations and ClinVar classifications are separate. Coverage refers to the shown transcript; an empty variant list does not exclude disease.",
    "thematic.support": "Gene reference and GenCC validity",
    "thematic.list_row": "{label} ({key}) — reference genes: {n}",
    "panel.list_row": "{label} ({key}): {positions}, genes a short read cannot read: {unreadable}",
    "panel.counts": "{positions} in {genes}; with a named study: {with_study}; with an expectation of a marker: {with_expectation}; signed by a clinician: {signed}",
    "panel.source": "catalogue dated {updated}; every row names its own source and study",
    "panel.locus": "locus {hgvs}, named allele {allele}",
    "panel.state.het": "one copy",
    "panel.state.hemi": "one copy, a man's X",
    "panel.state.hom": "two copies",
    "panel.classification": "gene–disease: {classification}, inheritance {moi} — {disease}",
    "panel.expect": "expects the marker {marker} to be {direction} — {note}",
    "panel.effect": "effect size: {effect}",
    "panel.source_row": "source: {source}; study: {study}",
    "panel.signed.clinician": "sentence checked against its source by a clinician on {on}; curated {curated}",
    "panel.signed.author": "sentence checked against its source by the panel's author on {on}, not by a clinician; curated {curated}",
    "panel.signed.open": "Clinical review not recorded; curated {curated}",
    "panel.unreadable": "a short read cannot read it — {reason} (source: {source})",
    "panel.for_clinician_note": "This page describes the panel itself — the knowledge, not the person: no genome or laboratory result is read here. The reading of this panel against the genome is on the radar and on the system's card.",
    "web.panel.open": "Panel reference — without personal readings",
    "web.panel.open_hint": "What each position of this panel is, the guideline or study it rests on, and who signed it — the knowledge, not your genome",
    "web.second.open_card": "System card",
    "web.second.open_card_hint": "All seven layers of this system on one page: laboratory, movement, genetics, prescriptions, target, what to test, questions",
    "system.panel.summary": "panel as a whole: {positions} — named allele found in {found} ({found_genes}); not found in {absent} ({absent_genes}); not read: {unread} ({unread_genes})",
    "system.panel.kind.guideline": "to weigh when choosing a drug",
    "system.panel.conclusion_h": "Genotype of the system",
    "system.panel.conclusion_note": "Catalogue interpretation for the recorded genotype",
    "system.panel.conclusion_found": "{positions} in the panel; the named allele was found in {found}: {genes}",
    "system.panel.conclusion_none_found": "none of the named alleles of the panel was found ({positions} checked)",
    "system.panel.conclusion_absent": "not carried: {genes}",
    "system.panel.conclusion_unread": "not read, {positions}: {genes}",
    "system.panel.polygenic_fold": "polygenic scores of this system ({scored} scored) — open",
    "system.panel.compare_h": "Genetic variants and laboratory measurements",
    "system.panel.compare_none": "this panel has no available position-to-marker interpretation for these measurements; their cause is not determined here",
    "system.panel.compare_absent": "expectation for {name} does not apply — the allele is not carried: {positions}",
    "system.panel.prescribing_h": "To weigh when choosing a drug",
    "system.panel.prescribing_note": "a guideline names these positions when a drug is chosen; none of this is a prescription, and nothing here says a drug is being taken",
    "system.panel.kind.pair": "drug–gene pair, to weigh when choosing",
    "system.panel.kind.mechanism": "explains a marker",
    "system.panel.kind.asked_about": "no clinical guideline",
    "system.panel.kind.no_variant": "no variants",
    "system.panel.kind.unassigned": "link not recorded",
    "system.panel.state.het": "1 copy",
    "system.panel.state.hemi": "one copy (X, man)",
    "system.panel.state.hom": "2 copies",
    "system.panel.state.absent": "not found",
    "system.panel.state.unread": "not read",
    "system.panel.state.risk_allele_not_declared": "read, allele not named",
    "system.panel.state.None": "not determined",
    "system.panel.expect": "expected {name} {direction} · now {value} {unit} ({date}), {position}{movement}",
    "system.panel.expect_gap": "expected {name} {direction} · never taken",
    "system.panel.dir.lower": "↓ lower",
    "system.panel.dir.higher": "↑ higher",
    "system.panel.pos.above": "above the corridor",
    "system.panel.pos.below": "below the corridor",
    "system.panel.pos.within": "within the corridor",
    "system.panel.pos.unknown": "no corridor",
    "system.panel.movement": "; {from} → {to}",
    "system.panel.question_ref": "→ question for the clinician: {n}",
    "system.panel.absent_h": "named allele not found ({n})",
    "system.panel.unread_h": "not read ({n})",
    "system.panel.checked": "{positions} checked",
    "system.panel.link": "link: {link}",
    "system.panel.under_load": "under a load ({test}): {reveals}",
    "system.routes.head": "If a decision to correct has been made, what the genotype says about the route",
    "system.routes.layer": "The route of a correction",
    "system.on_demand.head": "About this panel",
    "system.on_demand.why": "{why}",
    "system.layer.on_demand_genetics": "The positions of the panel",
    "labs.genetics_of": "the genetics of this marker — {n}",
    "system.row.local_note": "a local opinion, not an evidence upgrade ({by}, {on})",
    "system.row.local_note_by.clinician": "the clinician",
    "system.row.local_note_by.owner": "the owner",
    "system.genetics.groups": "groups: {n}, each printed as one row that opens into its positions",
    "labs.genetics_line": "the genetics of this marker: {positions}",
    "web.gen.col_row": "Gene / position",
    "web.panel.gene_hint": 'Open the reading and reference for {gene}',
    "web.gen.col_level": "Evidence A–E",
    "web.gen.col_state": "State",
    "web.gen.col_link": "Link",
    "web.gen.col_what": "What it means",
    "web.gen.group_base": "From the gene–disease base: {n}",
    "web.gen.table_hint": "A row opens into its card.",
    "system.gen.state.finding": "a finding",
    "system.gen.state.carrier": "carrier",
    "system.gen.state.unread": "not read",
    "system.gen.state.clear": "nothing found",
    "system.routes.caveat": "The clinician decides whether correction is needed. Routes are not ranked. Each supported route carries a result check; evidence and reading gaps are shown separately.",
    "system.routes.no_rule": "If a decision to correct has been made: this build has no supported applicable interpretation for the choice of route. This does not establish absence of a genetic effect.",
    "system.routes.withheld_count": "Route interpretations withheld: {n}",
    "system.routes.unobserved_count": "Route rules not assessed because a genetic dependency was not observed here: {n}",
    "system.routes.unobserved_reason": "This panel cannot assess the required genetic reading. It may be unread or held in another panel; this is not a negative genotype result.",
    "system.routes.unavailable": "No supported interpretation available",
    "system.routes.withheld.level_below_b": "No route interpretation: the evidence level is below B.",
    "system.routes.withheld.route_basis": "No route interpretation: its own primary reference or mechanism is missing.",
    "system.routes.withheld.recheck_basis": "No route interpretation: the recheck timing and change criterion lack their own primary reference or mechanism.",
    "system.routes.recheck": "recheck: {marker} after {weeks} — {change}",
    "system.routes.on": "on: {markers}",
    "system.routes.positions": "the positions behind it: {positions}",
    "system.routes.source": "source: {source}",
    "system.panel.route_head": "intake route: {list}",
    "system.panel.route.matters": "matters",
    "system.panel.route.bypassed": "does not matter",
    "system.panel.route.sharper": "matters more",
    "system.panel.route_basis.source": "from a source",
    "system.panel.route_basis.mechanism": "a mechanistic reading, not a measured comparison",
    "system.row.not_finding_kind": 'printed, not a finding — the kind of link: {kind}',
    "system.row.needs_confirmation": 'a signal to confirm, not a finding',
    "system.row.needs_confirmation_text": 'Your file ({input}) shows a rare variant in {gene} at {rsid}. Chips often show rare variants that are not there: for BRCA1/2, only about 4 in 100 such results were confirmed. Before this means anything, the variant needs confirming by sequencing in a clinical laboratory.',
    "system.hyp.count": "Research hypotheses (C–D): {hyp}; positions with unknown variant influence (E): {values}. Reference biology remains visible; hypotheses are separate from findings.",
    "system.hyp.head": "C–E interpretations: hypotheses and evidence limitations",
    "system.hyp.row": "{gene} {rsid} — level {level} ({short}), a hypothesis: {said}",
    "system.hyp.no_sentence": "no sentence for this genotype (not read, or not written)",
    "system.hyp.value_e": "{gene} {rsid} — level E: {genotype}; no variant effect is established; sourced gene biology is separate",
    "system.hyp.part.why_this_level": "why this level: {value}",
    "system.hyp.part.mechanism": "mechanism: {value}",
    "system.hyp.part.effect": "effect: {value}",
    "system.hyp.part.population": "population: {value}",
    "system.hyp.part.study": "study: {value}",
    "system.hyp.part.replication": "replication: {value}",
    "system.hyp.part.would_confirm": "would confirm it: {value}",
    "system.hyp.part.would_refute": "would refute it: {value}",
    "system.hyp.part.source": "source: {value}",
    "system.hyp.missing": "not written yet: {parts}",
    "system.hyp.name.reported": "what is reported for this genotype",
    "system.hyp.name.mechanism": "mechanism",
    "system.row.mechanism": "Mechanism: {text}",
    "system.hyp.name.effect": "effect",
    "system.hyp.name.population": "population",
    "system.hyp.name.replication": "replication",
    "system.hyp.name.would_confirm": "what would confirm it",
    "system.hyp.name.would_refute": "what would refute it",
    "system.hyp.rule": "C/D interpretations carry their confidence, source and evidence gaps. At E no variant effect is established. Gene function alone does not establish a personal variant effect.",
    "web.hyp.short": "interpretation at confidence {level}; explanation and sources in the details",
    "web.hyp.value_e": "level E: variant influence unknown; gene function is separate",
    "web.hyp.head": "Hypothesis, level {level}:",
    "system.row.level": "level {level} ({short})",
    "system.row.level_none": "confidence has not yet been assigned",
    "system.row.not_finding_level": "automatic clinical finding not established at this confidence level",
    "system.row.ladder": "genotypes, base to top: {rungs}",
    "system.genetics.levels": "evidence levels of the positions: {levels}; with no level yet: {none}",
    "evidence.title": "Evidence levels A–E",
    "evidence.row": "**{level}** — {short}. {full} {says}",
    "evidence.boundary": "Available interpretations are shown at every level A–E with confidence, sources and limitations. Automatic clinical findings require levels {levels} and complete support. The clinician assesses conclusions in their clinical context.",
    "evidence.more": "The full page: `scholion doc evidence-levels`.",
    "evidence.unavailable": "The legend of evidence levels is missing from this build.",
    "evidence.level_chip": "level {level}: {short}",
    "system.next.unread_group": "not read for this purpose: {genes} — {why}: {names}",
    "system.read_why.clinvar_not_run": "the file's variants were not put through ClinVar for this gene",
    "system.read_why.clinvar_unavailable": 'the ClinVar annotation could not be opened',
    "system.read_why.clinvar_not_ready": 'the ClinVar annotation is not ready',
    "system.read_why.coverage_gene_not_in_table": 'the coverage table beside this profile does not hold this gene — how well its bases were read was never measured for it',
    "system.read_why.coverage_low": 'its bases were read, but too thinly for «nothing found» here to mean anything',
    "system.read_why.clinvar_input_too_narrow": "the file put through ClinVar holds only a narrow slice of the genome, so this gene was not read out of it",
    "system.closes.clinvar_input_too_narrow": "closes it: the ClinVar annotation of the full file — the step in `scholion doc preparing-the-genome`",
    "system.row.file_says_clear": "the file read this gene and holds no pathogenic variant in it; how deeply its bases were read is unmeasured — an alignment (BAM) is what measures that",
    "system.row.file_says_found": "the file read this gene and holds {variants} in it; how deeply its bases were read is unmeasured — an alignment (BAM) is what measures that",
    "system.row.file_says_carrier": "the file read this gene and holds one copy of a recessive variant in it; how deeply its bases were read is unmeasured — an alignment (BAM) is what measures that",
    "system.read_why.coverage_unavailable": 'the coverage table could not be read',
    "system.read_why.coverage_not_measured": 'how well its bases were read was never measured',
    "system.read_why.coverage_weak": 'its bases were read too shallowly to decide',
    "system.read_why.coverage_unmeasured": 'its coverage is not in the table',
    "system.read_why.coverage_absent": 'the gene is not in the coverage table',
    "system.read_why.position_not_resolved": 'the position could not be resolved in this build',
    "system.read_why.genotype_not_comparable": "the alleles in the file cannot be compared with the catalogue's",
    "system.read_why.no_row": 'no row at the position, and whether that is the reference or a gap is not known',
    "system.closes.clinvar_not_run": 'closes it: the ClinVar annotation of the file — the step in `scholion doc preparing-the-genome`',
    "system.closes.coverage_gene_not_in_table": 'closes it: a coverage table computed over this list of genes — the table this profile has was computed for a different, shorter list',
    'system.closes.coverage_low': 'Review the relevant positions and their read quality in the existing data; discuss further testing only if an unresolved clinical question requires it.',
    "system.closes.coverage_not_measured": 'closes it: the coverage table computed from the BAM — `scholion limits` names the step',
    "system.closes.coverage_weak": 'closes it: deeper reads over these genes — a targeted panel, or resequencing',
    "system.closes.coverage_unmeasured": 'closes it: the coverage table computed from the BAM — `scholion limits` names the step',
    'system.next.coverage': '{gene}: measured interval — {pct}% of bases at ≥{depth}×; median of comparable intervals in the file: {median}%',
    # the polygenic layer of a system (task 178): scores beside the list, never in the verdict
    "system.polygenic.title": "Common variation (polygenic scores)",
    "system.polygenic.line": "models the map places on this system: {mapped}; scored on this profile: {scored}; reliable and at or above the 80th percentile: {high}",
    "system.polygenic.row": "{label}: percentile {percentile} — {reliable}",
    "system.polygenic.reliable": "reliable",
    "system.polygenic.unreliable": "not reliable enough to read — the note says why",
    "system.polygenic.detail": "{pgs_id}; evidence: {evidence}",
    "system.polygenic.model_changed": "the pinned model changed from {previous}: earlier percentiles are not on this scale",
    "system.polygenic.unscored": "models mapped to this system and not scored on this profile: {traits}",
    "system.polygenic.caveat": "a percentile is a place inside a reference panel that is mostly European, and it is not a probability; a score stands beside the verdict and never inside it, and never inside the 0–100 score",
    "system.polygenic.no_scores": "no polygenic scores are computed on this profile — they are computed from a full genome (`scholion doc preparing-the-genome`), never from the positions of an array",
    "system.polygenic.no_map": "no pinned polygenic model bears on this system",
    "system.q.polygenic": "the polygenic score for {label} ({pgs_id}) sits at percentile {percentile} of a reference panel that is mostly European, and a percentile is not a probability — is a screening worth discussing?",
    "system.next.full_genome": "{input} — a full genome would close for this system: {what} (how to prepare one: `scholion doc preparing-the-genome`)",
    "system.next.full_genome_genes": "{genes} of the list not read here",
    "system.next.full_genome_scores": "the polygenic scores mapped to it ({n}), which are computed from a full genome and never from an array's positions",
    "system.input.none": "no genome is attached",
    "system.input.array": "the file attached is a genotyping array",
    "system.input.exome": "the file attached is an exome",
    "system.input.narrow": "the file attached is not a full genome ({profile})",
    # the card of a system — seven layers, one block
    "system.title": "System: {label}",
    "system.unknown": "no such system: «{key}» — the systems are: {systems}",
    "system.register.patient": "patient's register",
    "system.register.clinician": "clinician's register",
    "system.register.toggle": "register",
    "system.layer.labs": "Laboratory now",
    "system.layer.dynamics": "Movement",
    "system.layer.genetics": "Genetics of the system",
    "system.layer.medications": "Prescriptions related to this system",
    "system.layer.target": "Target set by the clinician",
    "system.layer.tests": "What to test",
    "system.layer.questions": "Questions for the clinician",
    "system.layer.next": "Next step, in three baskets",
    "system.level.good": "within range",
    "system.level.warning": "attention",
    "system.level.critical": "outside range",
    "system.level.nodata": "no data",
    "system.labs.line": "{score}/100 ({level}) — markers measured: {measured} of {total}",
    "system.labs.nodata": "none of the panel's markers has been measured — markers in the panel: {total}",
    "system.labs.absent": "no laboratory panel: the system is built from wearable metrics",
    "system.labs.missing": "not recorded in this profile: {markers}",
    "system.labs.stale": "older data, not repeated since: {markers}",
    "system.dynamics.line": "{prev} → {score} ({delta}) against {date}, over the markers with an earlier point: {compared}",
    "system.dynamics.moved": "{name}: {from_value} → {to_value} {unit}",
    "system.dynamics.no_previous": "no earlier measurement to compare with",
    "system.dynamics.absent": "no laboratory panel to compare",
    "system.genetics.composed": "base {source} {version} — genes: {base_genes}, of them read: {read_genes}; positions of the curated panel: {positions}, of them read: {read_positions}; findings: {findings}, carriers: {carriers}, waiting for a phrase: {pending}",
    "system.genetics.not_composed": "no genetic list for this system is in this build — {why}",
    "system.genetics.signature_author": "positions whose sentence the panel's author checked against its source, and no clinician: {n} (checked {date})",
    "system.genetics.signature_open": "rows without a recorded clinical review: {n}",
    "system.genetics.withheld": "hits withheld because the assertion is Limited, Disputed or Refuted: {n}",
    "system.genetics.excluded": "struck from the base by the clinician, with a source: {genes}",
    "system.genetics.refused": "rows the gate dropped, counted: {n}",
    "system.mode.monogenic": "monogenic",
    "system.mode.common_variant": "common variant",
    "system.mode.pgx": "pharmacogenetic",
    "system.mode.unknown": "mode not stated",
    "system.row.gene": "{gene} — {mode}; {classifications}; inheritance {moi}",
    "system.row.position": "{gene} {rsid} — {mode}; {state}",
    "system.row.finding": "findings: {n}",
    "system.row.carrier": "carrier — one copy in a recessive gene, not a finding about the person's own risk",
    "system.row.pending": "waiting for the author's phrase",
    "system.row.signature_author": "checked against its source by the panel's author on {date} — not by a clinician",
    "system.row.signature_clinician": "checked against its source by a clinician on {date}",
    "system.row.signature_open": "Clinical review not recorded",
    "system.row.unread": "not read ({why})",
    "system.row.genotype": "genotype {genotype} ({confidence}, depth {depth})",
    "system.row.assertion": "{disease} — {classification}, {moi}; {submitter}, {date}",
    "system.row.patient_withheld": "rows read with nothing to say, shown in the clinician's register only: {n}",
    "system.meds.row": "{name} {dose} — via the class: {classes}",
    "system.meds.unmapped": "System assignment not established (class recognised): {names}",
    "system.meds.unclassified": "Prescription class not recognised: {names}",
    "system.target.row": "{name}: {spec} {unit} — set by {set_by} on {set_on}; now {value} ({date}), {side} the target",
    "system.target.no_value": "{name}: {spec} {unit} — set by {set_by} on {set_on}; not measured yet",
    "system.target.within": "within",
    "system.target.unassessed": "insufficient data to compare with",
    "system.next.lab": "to test",
    "system.next.genome": "to read in the genome",
    "system.next.ask": "to ask the clinician",
    "system.ring.genetics": "genes read: {read} of {total}",
    "system.ring.genetics_none": "genetic half: {status}",
    "system.ring.labs": "markers measured: {measured} of {total}",
    "system.open": "open the card of the system",
    "system.of_marker": "system: {label}",
    "system.of_gene": "named in systems: {systems}",
    "system.of_gene_none": "named in no system's genetic half",
    "system.acts_on": "Related systems: {systems}",
    "system.acts_on_none": "System links have not been assigned ({status})",
    "system.print": "print this system",
    "systems.title": "Body systems",
    "systems.labs": "{score}/100, measured {measured} of {total}",
    "systems.genetics.composed": "genetic half from the base ({version}): genes {n}, authored positions {positions}, read {read}, unread {unread}",
    "systems.genetics.not_composed": "no genetic list in this build",
    "systems.genetics.no_half": "no genetic half by design",
    "systems.acting": "prescriptions acting here: {n}",
    "systems.polygenic": "polygenic: scored {scored} of {mapped}",
    "systems.hint": "one system as a card: `scholion system KEY`, with `--register clinician` for the dense version",
    "lifestyle.metric.Weight": "Weight",
    "lifestyle.metric.BodyFat": "Fat",
    "lifestyle.metric.MuscleMass": "Muscle",
    "lifestyle.metric.VO2Max": "Fitness (VO₂max)",
    "lifestyle.metric.IntensityMinutesDaily": "Activity",
    "lifestyle.metric.StepsDaily": "Steps",
    "lifestyle.metric.HRV": "Recovery (HRV)",
    "lifestyle.metric.BodyBatteryHigh": "Body Battery",
    "lifestyle.metric.RestingHeartRate": "Resting heart rate",
    "brief.no_marker": "[no marker {key}]",
    "brief.no_metric": "[no metric {key}]",
    "brief.no_data": "no data",
    "brief.ref_range": " (ref {low}–{high})",
    "brief.ref_max": " (ref up to {high})",
    "brief.ref_min": " (ref from {low})",
    "brief.goal_now": "{now} → goal {target}",
    "brief.section_other": "Other",
    "brief.not_available": "the profile holds no profile/lifestyle_brief.json — the brief has "
                           "not been compiled yet",
    "focus.direction.up": "up",
    "focus.direction.down": "down",
    "focus.direction.flat": "unchanged",
    "focus.bedtime_share": "over {nights} of the export the threshold was met {share} % of the time, average lights-out {clock}",
    "focus.awake_mean": "over {nights} of the export, time awake in bed averaged {mean} min",
    "focus.journal_not_ready": "the log has been kept for {nights}; to tell alcohol and "
                               "«{factor}» apart at least {need} episodes of each kind are "
                               "needed (now {a} and {b})",
    "focus.journal_split": "alcohol without «{factor}» {a} min, alcohol with «{factor}» {b} min "
                           "(difference {delta})",
    "focus.not_set_reason": "the profile holds no profile/focus.json — no focus has been set",

    # ── the reverse check: a profile point against its source form ────
    "provenance.expr.homa_ir": "insulin × glucose / 22.5",
    "provenance.expr.atherogenic_index": "(TC − HDL) / HDL",
    "provenance.expr.free_androgen_index": "testosterone / SHBG × 100",
    "provenance.expr.ag_ratio": "albumin / (total protein − albumin)",
    "provenance.expr.non_hdl": "TC − HDL",
    "provenance.expr.ldl": "Friedewald: TC − HDL − TG/2.2",
    "provenance.expr.omega6_omega3_ratio": "omega-6 / omega-3",
    "provenance.expr.aa_ratio_phe_tyr": "Phe / Tyr",
    "provenance.expr.aa_ratio_hyp_pro": "Hyp / Pro",
    "provenance.expr.aa_ratio_gly_ser": "Gly / Ser",
    "provenance.expr.aa_ratio_gln_glu": "Gln / Glu",
    "provenance.expr.aa_ratio_glu_gln": "Glu / Gln",
    "provenance.expr.aa_ratio_met_hcy": "Met / homocysteine",
    "provenance.expr.aa_ratio_aaba_leu": "α-ABA / Leu",
    "provenance.expr.aa_ratio_kyn_trp": "kynurenine / Trp",
    "provenance.expr.aa_ratio_trp_lnaa": "tryptophan / (leucine + isoleucine + valine + phenylalanine + tyrosine)",
    "system.state.hemi": "one copy of the named allele (a man's single X)",
    "system.row.presumed_hemi": "{gene} {rsid}: the named allele on a man's single X — taken by the reference, which carries it: the file has no row here, and no alignment was checked.",
    "system.read_why.sex_unknown_on_x": "the position is on the X chromosome, where a man has one copy and a woman two; the profile does not record the sex, so the reading cannot be told",
    "system.read_why.het_on_male_x": "two different alleles called on a man's single X — a calling artefact, not a reading",
    "system.row.ladder_refused": "no ladder of genotypes is established for this position (the panel author) — the value is shown without a verdict",
    "system.row.two_variants": "{gene}: more than one different pathogenic variant in a gene whose disease needs two copies — a clinically significant result if they lie on different copies; short reads do not tell which, and phasing (or testing the parents) settles it.",
    "system.carrier_class.silent": "{gene}: carriership of one copy — not a sign of disease; shown apart, with no red flag (the panel author).",
    "system.carrier_class.possible_effect": "{gene}: carriership with a possible clinical effect of its own — in cystinuria carriers cystine excretion runs higher (the panel author).",
    "system.carrier_class.word.pathogenic": "pathogenic",
    "system.carrier_class.word.likely_pathogenic": "likely pathogenic",
    "provenance.expr.aa_fischer_ratio": "(Leu + Ile + Val) / (Phe + Tyr)",
    "provenance.expr.urea_creatinine_ratio": "urea / creatinine (both in mmol/L)",
    "provenance.expr.urine_cystine_creatinine_ratio": "urine cystine / urine creatinine × 1000",
    "provenance.expr.urine_plasma_cystine_ratio": "urine cystine / plasma cystine",
    "provenance.expr.urine_plasma_lysine_ratio": "urine lysine / plasma lysine",
    "provenance.no_labs": "labs.json is empty or was not found",
    "provenance.no_coverage": "there is no profile/labs_coverage.json — run reconcile (or "
                              "provenance --refresh)",
    "provenance.alt_form": "this month's forms give {values}; the marker has a preferred "
                           "method ({prefer}) — the value comes from it",
    "provenance.conflict": "the form(s) give {values}, the profile holds {value}",
    "labs.review_refresh": "Refresh the source check against the original reports. Comparison is paused until then.",
    "labs.review_unit": "Units differ. Check the reading and units on the report before comparing.",
    "labs.proof_bound": "The reported limit allows more than one assessment.",
    "labs.proof_comment_only": "Lab comment retained separately. No numeric assessment.",
    "labs.proof_separate_scale": "Reading verified on a separate scale. Shared limits do not apply.",
    "labs.proof_unverified": "The cited file or its page could not be verified.",
    "labs.proof_row": "Report found. No unique row matched this test and collection date.",
    "labs.proof_conflict": "Conflicting readings or uncertain page ownership. Check the original.",
    "labs.proof_missing_unit": "The report does not specify the measurement unit. Comparison paused.",
    "labs.proof_contradictory_unit": "The two languages give different units. Comparison paused.",
    "labs.proof_unit": "The unit or scale could not be confirmed.",
    "labs.proof_result": "The number or its inequality sign differs from the saved result.",
    "labs.proof_method": "The assay or specimen does not match.",
    "labs.proof_pages": "The result is on different pages.",
    "labs.proof_different_reference": "Reading verified. The saved limits or category differ from the report.",
    "labs.proof_posture": "Reading verified. The collection conditions are needed to select the interval.",
    "labs.proof_time": "Reading verified. Collection time is needed to select a range.",
    "labs.proof_ratio": "The lab gives no separate range for free PSA and refers to the free-to-total ratio.",
    "labs.proof_ratio_value": "The same report gives a ratio of {value}%.",
    "labs.proof_note": "The row refers to a comment. No comparison rule could be linked to this result.",
    "labs.proof_chart": "The report refers to a chart. No limits could be verified for this reading.",
    "labs.proof_qualitative": "The lab expects absence and reports a count. No numerical scoring scale is given.",
    "labs.proof_recommended": "The report gives a recommended range separately from reference limits.",
    "labs.proof_unsigned": "The borderline level lacks a comparison sign.",
    "labs.proof_threshold": "The lab gives one condition only. It does not define a full range.",
    "labs.proof_morning": "Morning",
    "labs.proof_evening": "Evening",
    "labs.proof_walking": "Walking",
    "labs.proof_adult": "Adults",
    "labs.proof_companion": "The scale appears in a separate comment sheet for this sample.",
    "labs.proof_possible_categories": "The reported bound is consistent with the following categories",
    "labs.proof_number_matches": "The date, row and number match.",
    "labs.proof_competing_reports": "Reports for one draw disagree. The saved value remains in history. Comparison is paused.",
    "labs.review_conflict": "Reports for one draw disagree. The saved value remains in history. Comparison is paused.",
    "labs.table.title": "Separate results from reports",
    "labs.table.flow": "Lymphocyte immunophenotyping",
    "labs.table.micro": "Microbial marker study",
    "labs.table.lactate": "Lactate",
    "labs.table.mchc": "Mean corpuscular hemoglobin concentration (MCHC)",
    "labs.table.unit": "No unit was printed. The value and interval are shown as printed and excluded from trends and calculations.",
    "labs.table.scale": "Please verify the unit with the laboratory. The scale of the result and interval disagrees with the printed unit. Conversion and comparison are paused.",
    "labs.table.draw": "The collection date is unconfirmed. These report rows are excluded from trends and calculations.",
    "labs.table.discrepancy": "Possible report error. {column} · printed total {printed}, sum of rows {sum}.",
    "labs.table.reference_text": "Printed comparator",
    "labs.table.result_text": "Result",
    "labs.table.balance": "Balance",
    "labs.table.label": "Test",
    "labs.table.phenotype": "Phenotypes from the report conclusion",
    "labs.table.added": "Rows saved separately from reports — {n}",
    "labs.table.preview": "Report rows to save separately — {n}",
    "labs.table.restricted": "For review only. A matching transcription does not establish that the result can be used in calculations.",
    "labs.first_result_review": "Possible report error. The first printed result was selected. Check the conflicting rows in the local import preview.",
    "labs.first_result": "Possible laboratory error. This report lists conflicting results. The first printed result was selected for import — {first}. Other results — {others}. Comparison is paused. Please confirm the result with the laboratory.",
    "labs.proof_multiple_results": "The same page gives different results for this draw. Please verify which one applies.",
    "labs.proof_rest": "At rest",
    "labs.proof_up_to": "up to {high}",
    "labs.proof_compare_norange": "indeterminate given the reported bound",
    "labs.proof_compare_low": "below",
    "labs.proof_compare_ok": "within limits",
    "labs.proof_compare_high": "above",
    "labs.proof_group": "Reading verified. The applicable group on the report is unknown.",
    "labs.proof_no_interval": "Reading verified. No single applicable interval was established.",
    "labs.proof_category": "Category on the report scale",
    "labs.proof_comment": "Lab comment",
    "labs.review_file_only": "Report found. The reading could not be verified on the cited pages. Comparison paused.",
    "labs.review_unverified": "The report link could not be verified. Comparison paused.",
    "labs.review_reference": "No applicable reference interval could be verified. Range comparison withheld.",
    "labs.review_bound": "The report gives only a limit. It does not establish whether the result falls inside the interval.",
    "labs.review_methods": "Calculation methods differ or are missing. No shared trend is shown.",
    "labs.renal_creatinine": "eGFR by creatinine (CKD-EPI)",
    "labs.renal_cystatin": "eGFR by cystatin C (CKD-EPI)",
    "labs.renal_combined": "eGFR by creatinine and cystatin C (CKD-EPI)",
    "labs.renal_unspecified": "eGFR (CKD-EPI). Equation variant unspecified.",
    "provenance.file_only": "file matched, measurement could not be verified on the cited pages",
    "provenance.no_form": "no matching report linked by this check",
    "provenance.derived_skipped": "not applicable (the formula's precondition)",
    "provenance.derived_mismatch": "the profile holds {value}, compatible components give {expected} ({expr})",
    "provenance.derived_nothing": "no unique compatible measurements for {missing}",
    "provenance.derived_orphan": "index not linked to a report and missing compatible measurements for {missing}",
    "provenance.derived_orphan_partial": " (only {present} is present)",
    "provenance.title": "# Reverse check: a profile point → the source form",
    "provenance.total": "Points in total: **{n}**",
    "provenance.count_form": "- ✅ confirmed by a form: {n}",
    "provenance.count_alt_form": "- ✅ a second method from the same draw (the preferred form): {n}",
    "provenance.count_derived_ok": "- ✅ a derived index that agrees with its components: {n}",
    "provenance.count_manual": "- ⚪ report link unresolved: {n}",
    "provenance.count_conflict": "- 🔴 conflict with the form: {n}",
    "provenance.count_derived_bad": "- 🔴 a derived index that does not follow: {n}",
    "provenance.count_derived_orphan": "- 🔴 index with unresolved report and incomplete component check: {n}",
    "provenance.defects_header": "## 🔴 Defects (need a decision)",
    "provenance.unverified_header": "## ⚪ Results awaiting a report link ({n})",

    # ── writing commands and the notes left in the data directory ─────
    "store.brief_absent": "this profile carries no lifestyle brief",
    "store.brief_no_block": "the brief has no block «{id}»",
    "store.genome_file_not_found": "no such file: {path}",
    "recompute.why.no_cram_decoder": "CRAM decoding requires samtools or pysam",
    "genome.bam_check.no_cram_decoder": "CRAM decoding requires samtools or pysam",
    "prs.population.reason.no_cram_decoder": "CRAM decoding requires samtools or pysam",
    "alignment.cram_tools": "Reading CRAM requires samtools or pysam.",
    "alignment.cram_unreadable": "Could not decode the CRAM. Check its index and matching local reference FASTA.",
    "store.genome_not_a_bam": "«{path}» is not an alignment: an alignment is a .bam or a .cram. Nothing was recorded.",
    "store.reference_not_indexed": "«{path}» has no .fai beside it, and every reader of this path skips a FASTA without one — so recording it would be a setting the program then ignores. `samtools faidx <path>` makes the index; nothing was recorded.",
    "store.genome_not_a_vcf": "not a .vcf.gz: {path}",
    "store.unknown_source": "unknown source",
    "store.folder_not_found": "folder not found: {path}",
    "store.sources_purpose": "Where each source of raw data lives: the folders the person chose (`scholion set-folder`) and, at the top level, the genome files they named (`scholion choose-genome`) — the reads, the alignment they were called from, the reference they were called against. Personal: paths on this machine.",
    "store.need_day_and_context": "a day and at least one of --reason / --between are needed",
    "store.no_repeat_that_day": "no marker on {day} has two measurements, so there is nothing to explain",
    "store.unknown_ancestry": "«{value}» is not a reference population this build knows. Accepted: {accepted}. A percentile is a position within a population, so a name nobody recognises is not a smaller error than none at all.",
    "store.unknown_sex": "«{value}» was not recognised as a sex. A dozen reference intervals differ by it, so an unrecognised value is refused rather than stored and read back later as «not set».",
    "store.no_labs": "there is no laboratory history in the profile yet",
    "store.date_not_a_date": "«{date}» is not a date. A point is dated in one of these shapes: {accepted} — the last one when two draws fall on one day and the form printed the time.",
    "store.resolution_mixed": "  · {marker}: this period is already in the series at another resolution — {dates}. One measurement standing twice; decide which of them is the point.",
    "store.need_marker_date": "marker and date are required",
    "redact.no_file": "no file at {path}",
    "redact.no_patterns": "There is no .personal_patterns file, so only the structural classes were removed — your name and your sample number were not, because nothing here knows them. Create the file (it is outside git): printf '%s\n' 'Surname' 'SAMPLE-ID' 'mail@example.com' > .personal_patterns",
    "redact.title": "**Redacted text**",
    "redact.replaced": "Replaced: {what}.",
    "redact.replaced_none": "Nothing matched a rule. That is not a clean bill of health — see below.",
    "redact.notices_head": "**What this tool did NOT touch, because it cannot decide for you:**",
    "redact.notice_genotype": "genotype-shaped tokens — {n}. rsIDs, alleles and star alleles are your genome, and they are also what a bug report is usually about: decide each one.",
    "redact.notice_measurement": "numbers with a unit beside them — {n}. Those are your results.",
    "redact.footer": "Read the text below before you post it. A tool cannot tell a lab value from a version number, and an issue is public from the second it is filed.",
    "limits.prs_both_closes": "Two things withdrew this score and only one is yours to fix: re-genotyping the scoring sites from the BAM (src/ingest/prs_genotype_sites.sh) closes the coverage part, and leaves the rest exactly as it is — the reason above is about the model, not about the reading.",
    "limits.prs_model_why": "The score is withdrawn from trust by the model's own validity, not by the reading.",
    "limits.prs_measured_closes": "Nothing needs closing here: the quantity this model "
                                  "estimates has been measured in you directly — {name} {value} "
                                  "{unit} ({date}). A measurement outranks a percentile computed "
                                  "from variants; the score adds nothing to it.",
    "limits.prs_model_closes": "Nothing in your own data closes this — the limitation is in the model, not in what was read. Only a different model would, and where the trait is measured directly, the measurement answers the question outright.",
    "limits.interval_basis_locus": "measured over gene loci with a margin, not over the coding sequence: a small dropout inside a large gene barely moves this number, and a small dropout inside a large gene is the case it is usually consulted about",
    "limits.bed_nothing_weak": "every gene of the panel is read above the floor — there is nothing to re-read",
    "limits.bed_track": "genes read below {pct}% of bases at 10x — intervals are {basis}, not coding sequence",
    "limits.interval_basis_unknown": "what these percentages were measured over is not recorded — over the coding sequence and over a whole locus they mean different things, and the difference is not small",
    "limits.coverage_unknown": "The coverage of your genome has never been measured, so «nothing found» in a gene cannot be told apart from «not read».",
    "limits.coverage_what": "No negative genomic conclusion can be relied on.",
    "limits.no_genome_what": "Nothing can be said about the genome at all.",
    "limits.assembly_what": "Nothing can be said about the genome: the file is in {found}.",
    "limits.assembly_why": "The coordinate catalogue is written in {want}, and this file was called against {found}. Every locus would be looked up at the wrong position, so the genomic layer is switched off rather than allowed to answer.",
    "limits.assembly_closes": "Lift the file over to {want} (CrossMap, or bcftools +liftover with a chain file), or re-call the variants from the alignment against that build.",
    "limits.assembly_unknown_what": "The build of the genomic file has not been established.",
    "limits.assembly_unknown_why": "Neither the header nor the data settled it: no contig lengths, no `##reference`, and no variant past the end of chromosome 1 in GRCh38. Answers are computed as if the file were {want}; if it is not, every one of them is about the wrong position — and it will not look wrong.",
    "limits.assembly_unknown_closes": "Set `SCHOLION_GENOME_ASSEMBLY` to the build named in the sequencing report (GRCh37 · GRCh38 · T2T-CHM13v2.0) — that is the whole fix, and it takes one line. If nobody remembers, read it off the file: `bcftools view -h <file> | grep '##contig' | head -1`, where chr1 at 249250621 is GRCh37 and 248956422 is GRCh38. To settle it permanently: `bcftools reheader -f <reference>.fai <file>`.",
    "limits.no_genome_why": "No VCF is connected: every genomic answer would be about the absence of a file rather than about you.",
    "limits.no_genome_closes": "What closes it: a VCF built from your own reads, or an export from a laboratory. The route is described in `scholion doc preparing-the-genome`.",
    "limits.weak_gene_what": "A negative result in {gene} is not a statement.",
    "limits.weak_gene_why": "Only {pct} % of the gene's bases were read deeply enough to decide a heterozygote (>=10x); the rest was not read, and an unread base yields the same «no findings» as a clean one.",
    "limits.weak_gene_closes": "Deeper sequencing, or a targeted test of {gene} — the under-covered regions can be exported as a BED for it.",
    "limits.gene_not_read_what": "The pharmacogenetic phenotype of {gene} is not determined.",
    "limits.gene_not_read_why": "The gene's markers were not read.",
    "limits.gene_not_read_closes": "See the basis above: it names the positions and the way to genotype them.",
    "limits.no_corridor_what.one": "{n} marker is printed without a reference range and therefore without a flag.",
    "limits.no_corridor_what.few": "{n} markers are printed without a reference range and therefore without a flag.",
    "limits.no_corridor_what.many": "{n} markers are printed without a reference range and therefore without a flag.",
    "limits.no_corridor_why": "Neither your form nor the dictionary gives bounds for: {markers}. Showing them against somebody else's range would be worse than showing no flag.",
    "limits.no_corridor_closes": "Enter the range printed on your own form: `add-lab <marker> <date> <value> --unit ... --ref-low ... --ref-high ...`.",
    "limits.no_labs_what": "Nothing can be said about the laboratory layer.",
    "limits.no_labs_why": "There is not a single marker in the profile.",
    "limits.no_labs_closes": "`import-labs panel.csv` for a whole panel, or `add-lab` for one value; a folder of PDFs goes through `ingest-labs`.",
    "limits.prs_what": "The percentile for «{trait}» is withdrawn from trust.",
    "limits.prs_why": "Only {pct} % of the model's variants were called — a percentile computed on that is a number without a population behind it.",
    "limits.prs_closes": "Re-genotype the scoring sites from the BAM (src/ingest/prs_genotype_sites.sh), or pick a model with better coverage.",
    "limits.no_sex_what": "Reference intervals that differ by sex are not shown.",
    "limits.no_sex_why": "A dozen markers — haemoglobin, ferritin, creatinine, testosterone and others — have a different corridor for a man and for a woman. Applying one of them to the wrong person prints false anaemia and a false-normal testosterone, so with the sex unknown the corridor is withheld rather than guessed.",
    "limits.no_sex_closes": "Say which: `scholion profile --sex male|female`, or the Profile tab.",
    "limits.no_birth_what": "Age-banded rows on a laboratory form cannot be read, and no age is shown.",
    "limits.no_birth_why": "Many forms give the corridor by age band. With no year of birth on file such a row can be neither confirmed nor excluded, so the marker arrives without a corridor at all — and nothing without a corridor is ever called a deviation here.",
    "limits.no_birth_closes": "`scholion profile --birth-year 1985`, or the Profile tab.",
    "limits.no_height_what": "There is no body-mass index.",
    "limits.no_height_why": "It is computed from a height and a weight, and the height is not recorded.",
    "limits.no_height_closes": "`scholion profile --height-cm 178`, or the Profile tab.",
    "limits.no_weight_what": "There is still no body-mass index: the height is on file and a weight is not.",
    "limits.no_weight_why": "A weight is a series rather than a fixed fact, so it is not part of the profile — it is a measurement, and the index is computed from the latest one.",
    "limits.no_weight_closes": "`scholion add-metric weight 2026-08-24 78.4`, or the Profile tab.",
    "limits.no_ancestry_what": "Polygenic percentiles are computed against a DEFAULT reference panel.",
    "limits.no_ancestry_why": "A percentile is a position within a population, and which population applies has not been determined for this genome yet. Against the wrong panel the number is not your position — so every percentile printed meanwhile says which panel it used.",
    "limits.no_ancestry_closes": "A step of preparing the genome, not a question for you: `python3 src/ingest/ancestry_check.py` compares a few hundred of your own genotypes against the five 1000 Genomes panels and writes the answer beside your profile. It is used from there — nobody is asked to name a superpopulation, because nobody knows their own in those terms.",
    "limits.no_wearable_answer_what": "Where two devices measured the same thing, neither answer enters a conclusion.",
    "limits.no_wearable_answer_why": "A watch and a strap do not measure sleep or resting heart rate the same way. With nobody named, the application shows both and concludes from neither, because averaging them would report a change of device as a change in you.",
    "limits.no_wearable_answer_closes": "Name one: `scholion profile --wearable garmin|whoop`. If you wear none, say so — `--wearable {none}` — and nothing asks again.",
    "limits.no_meds_what": "Nothing can be said about drug interactions or monitoring.",
    "limits.no_meds_why": "The list of prescriptions is empty, so «no interactions found» would mean «nothing was compared».",
    "limits.no_meds_closes": "`add-med` for each drug you take, with its dose.",
    "limits.no_wearables_what": "Nothing can be said about sleep, load or the trend of resting pulse.",
    "limits.no_wearables_why": "No wearable export has been loaded.",
    "limits.no_wearables_closes": "`ingest-garmin <export folder>`; Apple Health goes through the same layer.",
    "limits.title": "**What cannot be said from this data**",
    "limits.scope.title": "**What class of question this data can answer**",
    "limits.scope.input_wgs": "Input: a whole genome — every base the sequencing reached, so both single variants and polygenic scores are computable.",
    "limits.scope.input_array": "the input is a {vendor} genotyping array — {markers} chosen positions, not a genome",
    "limits.scope.array_monogenic": "NOT supported. A chip carries a probe for a handful of known variants per gene and nothing else, so «no pathogenic variant found» says only that these few probes were negative. A positive is a reason to order a confirmatory test, not a finding: measured predictive value for rare pathogenic variants on consumer arrays is low (BMJ 2021: 4.2 % for BRCA1/2; Moscarello 2019: 40 % of submitted variants false).",
    "limits.scope.array_oligogenic": "partly. Common pharmacogenetic tag SNPs are on most chips and are called reliably; star alleles that need copy number or phase (CYP2D6) are not resolvable from an array at all.",
    "limits.scope.array_polygenic": "partly. Polygenic scores were largely built on array data, so this is the architecture a chip suits best — with the ancestry caveat that applies to every score.",
    "limits.scope.input_none": "Input: no genomic file. Nothing below applies to the genome — only to labs, prescriptions and wearables.",
    "limits.scope.input_wrong_build": "Input: a genomic file in {found}, and the catalogue is in another build — the genomic layer is off. Everything below about the genome is unavailable until the file is lifted over; labs, prescriptions and wearables are unaffected.",
    "limits.scope.monogenic": "Monogenic traits (one variant decides): ClinVar and the ACMG secondary-findings layer. A positive finding is a reason for a clinical test, not a substitute for one; large deletions are not called by short reads at all.",
    "limits.scope.oligogenic": "Oligogenic traits (a handful of variants carry most of the effect): partially — the catalogued loci are read, the interaction between them is not modelled.",
    "limits.scope.polygenic": "Polygenic traits (many variants, each weak): a score plus what is actually measured in your labs. Where a direct measurement exists it outweighs the score, and the score is withdrawn from trust rather than argued with.",
    "limits.scope.heritability": "A percentile is not a probability, and inheritance explains only part of the variance of any of these traits — the rest is environment, behaviour and chance. The share differs by trait and is rarely the larger half.",
    "limits.none": "Every layer the system knows about is present and readable. That is not a promise that the answers are complete — it is a statement that nothing is missing that this check knows how to look for.",
    "limits.coverage_line": "Coverage: {genes} genes measured, on average {mean} % of bases at >=10x; {standard} panel {acmg_genes} genes at {acmg_pct} %.",
    "limits.coverage_weak_line": "Below 90 %: {genes}.",
    "limits.considered_closes": "integrating {tool} ({license}) — {url}; named in this "
                                "build's own notes as considered and not taken",
    "limits.considered_no_reason": "no reason was written down for not taking it",
    "limits.closes_label": "closes it",
    "limits.summary": "{count} limitations, {closable} of them with a stated way to close.",
    "import.row": "row {row}",
    "import.dry_ok": "the file is clean: {rows} would be imported. Nothing was written — this was a dry run.",
    "import.written": "imported: {rows}",
    "import.markers": "Markers: {markers}",
    "import_csv.empty": "the file has no header row",
    "import_csv.missing_columns": "required columns are missing: {columns}. The header found: {seen}. Expected: marker, date, value, and optionally unit, ref_low, ref_high, note.",
    "import_csv.need_marker_date": "no marker or no date",
    "import_csv.value_not_number": "the value «{value}» is not a number",
    "import_csv.unknown_marker": "no such marker. Did you mean: {did_you_mean}",
    "import_csv.bad_unit": "the unit «{unit}» is not one this marker takes; accepted: {accepted}",
    "import_csv.file_not_found": "no file at {path}",
    "import_csv.unreadable": "{path} does not open as UTF-8 text: {error}",
    "import_csv.nothing_written.one": "{n} row did not pass — NOTHING was written. A file is imported whole or not at all: half a panel in the profile looks like a whole one.",
    "import_csv.nothing_written.few": "{n} rows did not pass — NOTHING was written. A file is imported whole or not at all: half a panel in the profile looks like a whole one.",
    "import_csv.nothing_written.many": "{n} rows did not pass — NOTHING was written. A file is imported whole or not at all: half a panel in the profile looks like a whole one.",
    "import_csv.write_failed": "row {row} passed the check and failed on the write: {detail}. Nothing further was imported.",
    "store.marker_unknown": "no marker «{marker}» is known, and creating one silently is how a single test ends up as two series under two spellings — nothing was written. Did you mean: {did_you_mean}. To create it deliberately, pass --new together with a unit.",
    "store.no_candidates": "nothing close enough to suggest",
    "store.need_metric_date": "metric and date are required",
    "store.lab_bound": "Saved result {sign}{value} is a limit. Use --confirm-exact to replace it with an exact result.",
    "web.labs.confirm_exact": "Replace the saved less-than or greater-than limit with the exact value {value}?",
    "ingest.outcomes": "Numeric results: {points_added} new, {points_updated} updated, {points_unchanged} unchanged. Other observations: {observations_added} new, {observations_updated} updated, {observations_unchanged} unchanged. Metadata-only updates: {metadata_updated}.",
    "store.value_not_number": "value must be a number",
    "store.unit_not_accepted": "the unit «{unit}» is not one this marker takes, and a value stored in the wrong unit is compared against thresholds that belong to another scale — nothing was written. Marker {marker} accepts: {accepted}.",
    "store.unit_required": "a new series needs its unit: without one the number cannot be compared with anything, and assuming the usual unit is what this check exists to prevent. Marker {marker} accepts: {accepted}.",
    "store.need_name": "name is required",
    "store.no_medications_file": "medications.json was not found",
    "store.need_date": "a date is required",
    "store.focus_unknown_factor": "the journal declares no factor {factors}; it declares: {known} (profile/focus.json → focus.journal.fields)",
    "store.focus_log_what": "A log of episodes for the focus of attention. PERSONAL.",
    "store.demo_occupied": "the directory holds data with no synthetic mark — it looks like a "
                           "real profile; the demo will not be written there (--force is "
                           "needed)",
    "subject.unknown": "«{value}» is not a subject this project knows, and a datum whose person is undeclared reads as the reader\u2019s own \u2014 which is what this field exists to prevent. Nothing was written. Accepted: {accepted}.",
    "subject.owner": "you",
    "subject.demo": "the fictional person of the demonstration",
    "subject.reference": "a published reference sample \u2014 somebody else",
    "subject.unattributed": "unstated",
    "subject.demo_erased": "The demonstration profile has been erased \u2014 it described a fictional person, and this is a measurement of yours: two people in one profile give conclusions about nobody. Removed: {files}. The demonstration is generated, so `scholion init --demo --dir <folder>` builds it again exactly as it was.",
    "subject.genome_not_ours": "the genome in {path} belongs to {who}, while this profile holds the data of {whose}. Nothing is read from it: a genotype of one person beside the laboratory history of another produces conclusions about neither.",
    "subject.genome_fix": "keep it in a profile of its own: `scholion init --dir <folder>`, then `SCHOLION_PROFILE_DIR=<folder> SCHOLION_GENOME_DIR=<genome folder> scholion genome-status`",
    "subject.genome_note_unreadable": "the genome in {path} lies beside {note}, and that file cannot be read. It is the file that says whose the genome is, and it is written only beside a genome that is not this profile\u2019s, so nothing is read from the genome until it reads again.",
    "subject.genome_note_unreadable_fix": "repair or restore {note} \u2014 `src/tools/fetch_demo_genome.py` writes it beside a reference genome it fetches; a genome of your own has no such file beside it",
    "subject.profile_holds": "whose data: {who}",
    "genome_status.engine_unknown": "SCHOLION_GENOME_ENGINE is set to «{value}», and the readers this project has are: {accepted}. Nothing was read: a pin that is ignored gives a run through a reader nobody asked for, which is what the pin exists to prevent.",
    "genome_status.engine_missing": "SCHOLION_GENOME_ENGINE names «{value}», which is not installed here. Nothing was read — silently moving to another reader would answer a different question from the one asked.",
    "genome_status.assembly_from_signature": "the build was established from the provider's own signature ({provider}), not measured from the file: {why}.",
    "genome_status.assembly_from_reference_line": "the build was taken from the `##reference=` line, which is a path somebody wrote and may no longer have: {detail}",
    "genome_status.engine_pinned": "reader: {engine} (pinned by SCHOLION_GENOME_ENGINE)",
    "store.templates_missing": "the templates were not found: {path} (the package is "
                               "incompletely built)",
    "store.slot_external": "{slot}/ (external storage)",
    "layout.readme.raw": """# raw — what came from outside

Lab forms, device exports, raw reads, reference databases.
**Nothing here is rewritten, only added to.** A source that gets edited
stops being a source: there is then no way to learn that a reading
was wrong.

The application does not write here, and reads only on an explicit command.

- `lab/` — the laboratory's forms and reports (PDF, DOCX)
- `sequencing/` — FASTQ, BAM and indices
- `wearables/` — Garmin, Apple Health and CGM exports
- `reference/` — the reference genome, ClinVar snapshots

The directory may live on another disk: `profile/sources.json`, key `raw`.
""",
    "layout.readme.raw_lab": """# The laboratory's forms and reports

PDF and DOCX exactly as they arrived. The parsed values go into `profile/`, the original stays here.
""",
    "layout.readme.raw_sequencing": """# Raw sequencing data

FASTQ, BAM and indices. Tens of gigabytes is normal here; the directory is meant
for an external disk.
""",
    "layout.readme.raw_wearables": """# Wearable device exports

Garmin archives, the Apple Health export, CGM screenshots — as the device handed them over.
""",
    "layout.readme.raw_reference": """# Reference databases

The comparison genome, ClinVar snapshots and everything else downloaded from public sources.
""",
    "layout.readme.work": """# work — the intermediate

**This directory can be deleted whole.** That is a definition, not a wish:
everything here is obliged to be recomputable by a command. A file that cannot
be restored does not belong here — its place is in `raw/` or `profile/`.

`cache/` lives here too — the answers of public reference books.

The directory may live on another disk: `profile/sources.json`, key `work`.
""",
    "layout.readme.archive": """# archive — what used to be

Retired versions of the profile's files. Code is under version control in git anyway;
the point of the archive is only `profile/`, which will never get into git.

Put one snapshot per meaningful change here, not one snapshot per save:
eleven versions of one file in a row are impossible to read, and nobody
will go through them later.
""",

    # ── why a gene matters for a drug class ───────────────────────────
    "gene_why.statin": "the risk of myopathy depends on the SLCO1B1 transporter",
    "gene_why.anticoagulant_vka": "sensitivity to warfarin (VKORC1/CYP2C9)",
    "gene_why.antiplatelet_p2y12": "the activation of clopidogrel depends on CYP2C19",
    "gene_why.ppi": "the metabolism of PPIs depends on CYP2C19",
    "gene_why.thiopurine": "the toxicity of thiopurines depends on TPMT/NUDT15",
    "gene_why.opioid_codeine": "the activation of codeine and tramadol depends on CYP2D6",

    # ── biological age (PhenoAge) ─────────────────────────────────────
    "phenoage.marker.albumin": "albumin",
    "phenoage.marker.creatinine": "creatinine",
    "phenoage.marker.glucose": "glucose",
    "phenoage.marker.crp": "hs-CRP",
    "phenoage.marker.lymph": "lymphocytes, %",
    "phenoage.marker.mcv": "MCV (CBC)",
    "phenoage.marker.rdw": "RDW (CBC)",
    "phenoage.marker.alp": "alkaline phosphatase",
    "phenoage.marker.wbc": "leukocytes (CBC)",
    "phenoage.unit.albumin": "g/L",
    "phenoage.unit.creatinine": "µmol/L",
    "phenoage.unit.glucose": "mmol/L",
    "phenoage.unit.crp": "mg/L",
    "phenoage.unit.lymph": "%",
    "phenoage.unit.mcv": "fL",
    "phenoage.unit.rdw": "%",
    "phenoage.unit.alp": "U/L",
    "phenoage.unit.wbc": "10⁹/L",
    "phenoage.draw_unknown": "The draw date is unknown: a month alone cannot establish that the nine inputs came from one draw. Recover their collection dates before computing PhenoAge; no stored values were changed.",
    "phenoage.rule": "PhenoAge is computed only from a complete panel of a single draw; "
                     "substituting values from other months is forbidden.",
    "phenoage.no_data": "There is no data in profile/labs.json.",
    "phenoage.incomplete": "Panel {panel}: PhenoAge cannot be computed — {n} of the 9 markers "
                           "are missing. Substituting them from earlier panels is forbidden; "
                           "order them with the next draw.",
    "phenoage.implausible": "PhenoAge not computed: {markers} look like a different unit than the formula expects — check the unit on the form. A wrong unit gives a confidently wrong age.",
    "phenoage.compute_failed": "PhenoAge not computed: the inputs did not yield a valid result (most likely a value in an unexpected unit).",
    "phenoage.no_age": "The age is unknown: add birth_date to profile/metrics.json.",
    "phenoage.history_header": """# History of the biological age (PhenoAge)

> Complete panels only: all 9 markers from one draw.

| Date | Chrono | PhenoAge | Δ | 10-yr risk |
|---|---|---|---|---|
""",
    "phenoage.panels_title": "## PhenoAge — completeness of the panels",
    "phenoage.panels_lead": "Only panels where all 9 markers come from one draw are counted.",
    "phenoage.panel_complete": "- **{panel}** [9/9] ✅ complete",
    "phenoage.panel_incomplete": "- {panel} [{have}/9] ❌ missing: {missing}",
    "phenoage.cannot_title": "## ❌ PhenoAge for panel {panel}: cannot be computed",
    "phenoage.cannot_missing": "{n} of the 9 markers are missing: {missing}.",
    "phenoage.have_in_panel": "Present in the panel: {items}.",
    "phenoage.request_next": "**Add to the next panel** (in the same draw as everything else):",
    "phenoage.no_substitution": "These values must not be substituted from earlier panels — "
                                "the result would be untrustworthy (the formula is sensitive "
                                "to albumin and creatinine).",
    "phenoage.title": "## PhenoAge — panel {panel}",
    "phenoage.chrono_age": "- Chronological age: **{value}**",
    "phenoage.value": "- PhenoAge: **{value}**  (Δ {delta} years)",
    "phenoage.mortality": "- Modelled 10-year mortality risk: **{value}%**",
    "phenoage.source": "Source — this panel alone: {items}.",
    "phenoage.caveat": "Not a diagnosis: PhenoAge is a population model over 9 routine markers "
                       "(Levine 2018) and is sensitive to one-off swings (glucose, CRP, "
                       "creatinine).",
    "phenoage.tracked": "→ written to profile/biological_age_history.md",

    # ── reconciliation of the lab forms: reasons, assay methods, the self-check banner ───
    "reconcile.candidate_hint": "A folder that looks like forms lies next to the data directory: {path}. It is NOT read on a guess — name it once: SCHOLION_LABS_DIR='{path}', or pass --lab-dir, or move the forms into raw/lab/.",
    "reconcile.no_folder": "The folder of forms was not found: {path}. Give --lab-dir PATH or "
                           "set SCHOLION_LABS_DIR.",
    "reconcile.autodetect_failed": "(the automatic search found nothing)",
    "reconcile.no_text_layer": "no text layer (a scan?)",
    "reconcile.empty_file": "an empty or unreadable file",
    "reconcile.marker_absent": "the marker is absent from the profile",
    "reconcile.point_absent": "there is no point for this date",
    "reconcile.coverage_note": "Provenance: marker → month → source file and the exact draw "
                               "date. Regenerated.",
    "reconcile.coverage_not_written": "(not written: {error})",
    "form.lcms": "LC-MS/MS",
    "form.clia": "CLIA",
    "form.elisa": "ELISA",
    "form.icpms": "ICP-MS",
    "form.biochemistry": "biochemistry",
    "form.cbc": "CBC",
    "form.urine": "urine",
    "selfcheck.failed": "⚠️ The lab self-check did not run: {error}",
    "selfcheck.unreadable": "⚠️ Lab integrity: {n} UNREADABLE form(s) — data may be lost.",
    "selfcheck.unreadable_hint": "   → open these files on the Mac (iCloud will materialise "
                                 "them), then run the check again.",
    "selfcheck.ok": "✅ Lab integrity: OK — there are no unreadable forms.",
    "skill.install.installed": 'installed {path} for this build ({version})',
    "skill.install.replaced": 'replaced {path}: it was {previous}, it is now {version}',
    "skill.install.unchanged": '{path} already matches this build ({version}); the version beside it is recorded',
    "skill.install.failed": 'could not write to {path} — choose another folder with `scholion skill --install <folder>`',
    "selfcheck.skill_copy_older": 'the skill copy at {path} was installed from {version} and differs from this build — `scholion skill --install` replaces it',
    "selfcheck.skill_copy_unmarked": 'the skill copy at {path} differs from this build and says nothing about which build it came from — `scholion skill --install` replaces it and records the version',
    "selfcheck.counters": "   forms: {files} · points matched: {covered} · for a manual check: "
                          "{missing} omission(s) / {mismatch} discrepanc(ies) (in detail: "
                          "scholion reconcile)",

    # ── the Garmin export ─────────────────────────────────────────────
    "wearables.unknown_device": "«{name}» is not a device this build can read.",
    "web.life.device.garmin": "Garmin",
    "web.life.device.whoop": "WHOOP",
    "web.life.device.apple_health": "Apple Health",
    "web.life.device.unspecified": "device not recorded",
    "web.life.device.": "—",
    "web.life.measured_by": "measured by {device}",
    "web.life.also_answers": "{other} also measures this; the answer above is the device you named",
    "web.life.also_unresolved": "{other} also measures this, and no device has been named — "
                                "this number is shown and enters no conclusion",
    "web.life.two_devices_h": "Two devices measure some of the same things",
    "web.life.two_devices_body": "{devices} both report: {metrics}. They are not the same "
                                 "measurement — different window, different algorithm, different "
                                 "place on the body — so neither series is averaged into the other "
                                 "and neither is used for a conclusion until you say which device "
                                 "answers. Both are shown either way.",
    "web.life.two_devices_settled": "Two devices in this profile ({devices}); where both measure "
                                    "the same thing, {primary} answers.",
    "web.life.pick_device": "{device} answers",
    "web.life.primary_set": "{device} now answers where two devices measure the same thing",
    "web.life.wearable_btn": "Re-read a wearable export",
    "web.life.wearable_note": "Garmin or WHOOP — the export is recognised by what is inside it.",
    "web.life.wearable_done": "{device}: {metrics} metric series, {range}",
    "web.life.unreadable_files": "Export files that could not be read: {n} — their days are missing from the monthly means: {files}",
    "web.life.unknown_columns": "Columns this does not know, and from which nothing was read: {columns}",
    "wearables.builder_missing": "{path} was not found",
    "wearables.not_an_export": "{path} is not an export this can read. It was opened and looked "
                               "at: neither a Garmin export (a DI_CONNECT folder) nor a WHOOP "
                               "export (the CSV files physiological_cycles, sleeps, workouts, as "
                               "a folder or as the zip that arrives by email).",
    "wearables.wrong_device": "{path} is a {found} export, and this command was asked for {asked}. "
                              "Nothing was read: filing one device's numbers under another's name "
                              "is the one thing this layer exists to prevent. Run "
                              "`scholion ingest-wearable '{path}'` to read it as {found}.",
    "wearables.no_export": "No wearable export was found. Garmin: download a fresh copy from "
                           "Account → Export Your Data. WHOOP: More → App Settings → Data Export, "
                           "which arrives as a link by email. Put the folder or the zip into "
                           "raw/wearables/, or pass it as an argument.",
    "wearables.candidate_hint": "A {device} export lies next to the data directory: {path}. It is "
                                "NOT read on a guess — pass it as an argument, name it once with "
                                "`scholion set-folder {device} '{path}'`, or move it into "
                                "raw/wearables/.",
    "wearables.parse_failed": "The export could not be read: {error}",
    "wearables.corrections_unreadable": "{path} \u2014 your own corrections to these series \u2014 cannot be read ({error}). Nothing was rebuilt: a rebuild without them would bring back the points you removed or replaced. Repair the file, or move it aside to rebuild with no corrections at all.",
    "wearables.nothing_recognised": "{path} was opened as a {device} export and carried no "
                                    "measurement this knows how to name.",
    "wearables.nightly_note": "Night-by-night values as {device} reported them. Kept apart from the "
                              "monthly trends because they answer a different question: what "
                              "changed after one particular evening.",
    "wearables.done": "{device}: {metrics} metric series, {nights} nights, {preserved} earlier "
                      "points kept.",
    "wearables.files_unreadable": "⚠ export files that could NOT be read: {n} — their days are missing from the monthly means, not measured as absent: {files}",
    "wearables.columns_unknown": "Columns this does not know, and from which nothing was read: "
                                 "{columns}. If one of them is a measurement you want, name it in "
                                 "profile/wearable_metrics.local.json and read the export again.",
    "wearables.correction_applied": "  ✓ your correction applied: {metric} {month} — {action} ({why})",
    "wearables.correction_stale": "  · your correction no longer matches anything: {metric} {month} — the series does not carry that month any more",
    "wearables.correction_refused": "  ⚠️ your correction was NOT applied: {metric} {month} — {refused}",
    "wearables.shared": "Both devices report {metrics}. They are kept apart and are NOT averaged: "
                        "the same name does not make it the same measurement. Name the one that "
                        "should answer with `scholion profile --wearable <device>`.",
    "wearables.unspecified": "the device that recorded this was not written down",
    "garmin.builder_missing": "{path} was not found",
    "garmin.candidate_hint": "A wearable export lies next to the data directory: {path}. It is NOT read on a guess — name it once with `scholion set-folder garmin '{path}'`, pass the folder as an argument, or move it into raw/wearables/.",
    "garmin.no_export": "No garmin_export folder (holding DI_CONNECT) was found. Download a "
                        "fresh Garmin GDPR export (Connect → Account settings → Export data), "
                        "unpack it into garmin_export next to the project — or give the path "
                        "explicitly.",
    "garmin.parse_failed": "Garmin parsing failed: {error}",
    "garmin.nothing_recognised": "No recognisable Garmin data was found in {path}.",
    "garmin.nightly_source": "Garmin Connect (GDPR export), sleepData.json",
    "garmin.nightly_note": "Sleep phases before 2022 are not comparable with the current ones: "
                           "the old device marked up to 81 % of the night as «deep sleep». "
                           "bedtime_min_from_20 is minutes from 20:00 local time (MSK).",

    # ── the full genome: calls, coordinates, ClinVar tiers ────────────
    "genome.confirmed_ref_short": "Reference confirmed by the reading",
    "genome.no_coordinates_for_assembly": "the catalogue has no {assembly} coordinate for {rsid}, and this file is called against {assembly}. Nothing is converted between builds here: the offset is not constant even within one chromosome, so a converted position would point at a real base that is the wrong one. This locus stays unread until its {assembly} coordinate is added from a primary source.",
    "genome.confirmed_ref": "the reference was confirmed by a call at the site (0/0), not "
                            "inferred from a missing row",
    "genome.low_depth_suffix": "; depth is low ({depth} reads) — the call is unreliable",
    "genome.needs_confirmation": "this call would be worth confirming by another method — {what} ({value})",
    "genome.confirm_low_qual": "the caller's own quality score is low",
    "genome.confirm_allele_fraction_off_half": "the reads do not split near half for a heterozygote",
    "genome.confirm_allele_fraction_low_for_homozygote": "a fifth of the reads or more still carry the reference",
    "genome.confirm_low_depth": "too few reads",
    "genome.confirm_filtered": "the caller marked the row with a filter",
    "genome.confirm_imputed": "the genotype was inferred, not observed",
    "genome.low_depth": "depth is low ({depth} reads) — the call is unreliable",
    "array.not_on_chip": "this position is not on the {vendor} array at all — it was never interrogated, so nothing about it has been ruled in or out",
    "array.no_call": "the array carries this position but the call failed — no genotype, and that is not the same as no variant",
    "array.strand_ambiguous": "⚠ this locus ({gene}) has alleles {ref}/{alt} — its own complement. If the export reported the other strand the call would look correct and be wrong, and an array gives no way to tell. Treat it as needing confirmation, not as a result.",
    "array.path_closed": "This path is closed for a genotyping array. A chip carries a probe for a handful of known variants per gene and no depth at all, so «nothing found» would mean only that those few probes were negative — and a positive would more often be wrong than right (BMJ 2021: 4.2 % predictive value for BRCA1/2 on consumer arrays; Moscarello 2019: 40 % of submitted variants false). It stays closed until a frequency floor and an input-quality label exist.",
    "array.open_instead": "What an array DOES answer: the locus catalogue — common pharmacogenetic and trait variants, the register a chip is built for. `scholion genome --gene CYP2C19`, `scholion drug <name>`, `scholion array` for the coverage of this chip against the catalogue.",
    "array.coverage_title": "**This array against the locus catalogue**",
    "array.coverage_line": "{called} of {total} catalogue loci called ({pct} %) · {no_call} failed to call · {absent} not on the chip",
    "array.absent_header": "Not carried by this chip — nothing is ruled in or out for these:",
    "array.ambiguous_header": "Called, but ambiguous by strand — treat as needing confirmation:",
    "array.unreadable": "a {vendor} export is here and not one row could be read from it — that is a failure to read the file, NOT a statement about the chip. Nothing is ruled in or out until it parses: check that the file is complete, and if it was opened and re-saved in a spreadsheet, keep the original download.",
    "array.no_array": "no genotyping array found (set SCHOLION_ARRAY_FILE, or put the export in the genome folder)",
    "array.assembly_declared": "the export states its build in its own header: {assembly} — loci are matched by rsID, which does not depend on it",
    "array.called": "called from a {vendor} genotyping array",
    "array.what_it_cannot_do": "A genotyping array reads a few hundred thousand chosen positions, not a genome. It cannot find a variant it does not carry a probe for, its rare-variant calls are unreliable enough that a positive needs confirmation by another method, and it says nothing about the positions it lacks. Anything this build reports from an array carries that ceiling.",
    "array.summary": "Genotyping array: {vendor}, {markers} positions. Not a sequenced genome — see the ceiling below.",
    "genome.assumed_ref_note": "the site is not in the variant VCF: this is either the "
                               "reference or a lack of coverage — where an alignment (BAM) is "
                               "at hand, `scholion recompute` tells them apart by reading the "
                               "catalogue positions from it",
    "genome.rsid_unknown": "rsID {rsid} was found neither in the catalogue nor in Ensembl (or "
                           "there is no network).",
    "genome.coordinate_only": "The coordinate was found, but the full genome database is not "
                              "connected yet (genome/*.vcf.gz + .tbi are needed).",
    "genome.need_rsid_or_gene": "an rsid or a gene is required",
    "genome.clinvar_not_run": "Your VCF has not been annotated against ClinVar yet. This "
                              "wide screen reads the whole file against the whole of ClinVar, "
                              "and that pass needs bcftools and htslib installed — "
                              "`scholion tools` says whether they are, and "
                              "`scholion doc preparing-the-genome` has the step. The narrower "
                              "screen for findings worth acting on needs none of them: "
                              "`scholion acmg-scan` runs the 84 ACMG genes here.",
    "genome.conflict": "The laboratory report and your own reads disagree here: the report says "
                       "{reported}, the reads say {called}. Shown above is what the reads say — "
                       "they carry a depth and can be re-examined, and the report was made from "
                       "them. A disagreement of this kind is worth taking to whoever issued the "
                       "report.",
    "genome.confirmed_by_report": "Your own reads and a laboratory report agree at this position.",
    "genome.acmg_not_run": "Your VCF has not been checked against the ACMG SF list yet. "
                           "`scholion acmg-scan` runs that check here: it needs the published "
                           "ClinVar file for your build and nothing else — no bcftools, no "
                           "index — and the command prints the one download when it is missing.",
    "genome.apoe_ambiguous": "Both SNPs are heterozygous, and that genotype is {a} or {b} depending on which allele sits on which chromosome — a fact this file does not carry. {a} is far more common in every studied population, which is a reason to say which is likely, not a reason to print it as the answer. Phasing, or a parent's genotype, settles it.",
    "genome.apoe_unexpected": "rs429358 {a} with rs7412 {b} is not a combination the epsilon haplotypes produce — check the calls before reading anything into them",
    "genome.indels_not_left_aligned": "⚠ Insertions and deletions in this list were matched WITHOUT left-alignment: the annotation ran with no reference FASTA, so an indel spelled differently from ClinVar's copy was not found rather than found and dismissed. Substitutions are unaffected. Set SCHOLION_REFERENCE_FASTA and re-run `annotate_clinvar.sh` to close this.",
    "genome.apoe_note": "the ε status is approximate without phasing; confirm it for clinical use.",
    "genome.apoe_unconfirmed": "The APOE pair contains an assumed or unconfirmed call. No epsilon status is assigned; confirm both positions first.",
    "genome.indel_not_read": "No confirmed repeat-length call is available. Use an indexed VCF containing the matching anchored insertion and an explicit genotype; absence of a row or a lone reference anchor does not establish repeat length.",
    "genome.indel_called": "Repeat length was read from an explicit anchored VCF genotype against a curated reference window. This is a genotype, not a clinical conclusion.",
    "coverage.why.assembly_mismatch": "The alignment and ClinVar coordinate assemblies differ or could not both be established. No coverage was measured. Supply matching files.",
    "genome.refused.host_linear": "This host has a hard tool time limit. An uncached whole-file VCF pass is not started here: run `scholion genome-status` in a local terminal first, or build its index, then retry. This is not a negative genetic result.",
    "tool.host_ingest_timeout": "The import reached this host's time budget. Completed files are checkpointed; the unfinished file remains retryable. Continue in a local terminal: {command}",
    "web.meds.replaced": "Updated the existing entry for {name}. Retained fields: {kept}.",
    "gene.uncalled_rows": "{count} region rows have no complete valid call for the selected sample. They are not counted as variants; the protein-changing total is not computed.",
    "clinvar.tier.pathogenic": "Pathogenic / likely pathogenic",
    "clinvar.tier.pathogenic.hint": "worth knowing: a link to a disease, or carrier status",
    "clinvar.tier.drug": "Pharmacogenetics",
    "clinvar.tier.drug.hint": "affects the choice or the dose of medicines — to be discussed with the doctor (see «Medicines»)",
    "clinvar.tier.risk": "Risk factors",
    "clinvar.tier.risk.hint": "raise the risk moderately — context for screening, not a diagnosis",
    "clinvar.tier.protective": "Protective",
    "clinvar.tier.protective.hint": "a variant with a protective effect",
    "clinvar.tier.association": "Weak associations (GWAS)",
    "clinvar.tier.association.hint": "a statistical link of little strength; not something to "
                                     "act on",
    "clinvar.tier.uncertain": "Ambiguous / uncertain",
    "clinvar.tier.uncertain.hint": "the experts did not agree — as a rule, not a risk",

    # ── instrumental studies and doctors' conclusions ─────────────────
    "studies.reason_several_documents_in_one_file": "several studies in one file: {n} — this loader cannot split them yet, and none of them reached the profile",
    "studies.reason_part_not_read": "read in pieces: {kept} taken, and this many gave up no conclusion: {n} — they are named below",
    "studies.part_before_the_first_heading": "the part before the first heading",
    "studies.reason_no_text": "the PDF gave up no text at all — a scan without OCR",
    "studies.reason_looks_like_a_lab_form": "a laboratory form: the numbers are taken by `ingest-labs`, not here",
    "studies.reason_conclusion_not_extracted": "reads like a study, but no conclusion could be lifted out of it",
    "studies.reason_unreadable": "the PDF could not be read — every reader present failed on it ({error}); nothing is known about what it holds, and it will be tried again on the next run",
    "studies.reason_unclassified": "neither a conclusion nor a laboratory form by any sign this loader knows",
    "studies.kind_default": "a study",
    "studies.from_conclusion": "from the conclusion",
    "studies.no_pdf_reader": "No PDF reader was found: pip3 install pdfplumber",
    "studies.folder_not_found": "Folder not found: {path}",
    "studies.meta_what": "PERSONAL instrumental studies and doctors' conclusions.",
    "studies.hint": "The loader does NOT fill in the answers/does_not_answer fields — that is "
                    "a judgement. Go through the new entries and write down which questions "
                    "the study answers and which it does not.",

    # ── ingest of lab PDFs ────────────────────────────────────────────
    "ingest_labs.reason_several_dates": "the document carries {n} different draw dates ({first} … {last}); split it into single-draw forms before importing; choosing one date would misdate results",
    "ingest_labs.reason_ambiguous_date": "the form carries «{raw}», which is either {first} or {second} — nothing on the page says which order this laboratory prints, and a point filed under the wrong month joins a series and moves a trend. Enter the draw date yourself with `scholion add-lab`, or use an export that states it in full",
    "ingest_labs.date_from_filename": "the date {date} was taken from the FILE NAME, not from the form — the page itself states none. A file is named by whoever saved it, often on the day they downloaded it",
    "ingest_labs.reason_no_date": "no draw date could be found on the form",
    "ingest_labs.reason_no_text": "the file carries no extractable text (a scan without OCR)",
    "ingest_labs.reason_table_labels": "{n} row labels in this table match no marker in the dictionary — they are listed rather than stored under an approximate name",
    "ingest_labs.reason_no_marker": "the date was read, but not one row matched a known marker",
    "ingest_labs.reason_error": "reading this file raised {type}: {text} — the rest of the folder was still processed; this file was not, and will be tried again on the next run",
    "fhir.title": "**FHIR bundle:** {path} — {observations} observations",
    "fhir.dry_run": "would take {results} (nothing written)",
    "fhir.added": "taken into the profile: {n}",
    "fhir.refused": "{label} — not written: {reason}",
    "fhir.not_taken": "**Not taken, by reason:**",
    "labs.date_source_issued": "· report issue date; collection date not recorded",
    "fhir.reason.invalid_quantity": "the quantity is not a finite number",
    "fhir.reason.ambiguous_loinc": "the supplied codes identify different measurements; a series was not chosen",
    "fhir.reason.invalid_date": "the measurement date is invalid",
    "fhir.reason.reference_unit_mismatch": "the reference interval uses a different unit from the result",
    "fhir.reason.external_score_not_supported": "an externally reported score whose scale and method are not supported; it was not treated as a Scholion calculation",
    "fhir.reason.no_quantity": "no numeric value in the resource (a coded result, a panel that only groups its members, an attachment)",
    "fhir.reason.metric_unit_not_ours": "a body measurement in a unit this metric does not hold — nothing here converts, and a weight in pounds joining a series in kilograms is exactly the silence this gate exists for",
    "fhir.metrics_taken": "body measurements written into the metrics layer: {n}",
    "fhir.metrics_dry": "would take into the metrics layer, body measurements: {n} (nothing written)",
    "fhir.reason.loinc_is_a_body_metric": "Body measurement, not a laboratory analyte. A corresponding body metric is listed beside the code when available.",
    "fhir.reason.loinc_not_in_catalogue": "the LOINC code is not in this build's dictionary — matching by display name instead would be a guess about which analyte it is",
    "fhir.reason.no_loinc": "the observation carries no LOINC code at all",
    "fhir.reason.no_date": "no effective date, and a result without a date has no place in a series",
    "fhir.reason.not_final": "the source itself has not finalised this result (status other than final/amended/corrected)",
    "fhir.profile_facts": "the bundle also states {facts} about its patient. NOT applied: a file may hold a relative, a sample or two people, and taking an identity from a file is the error that then contaminates everything downstream. Set them yourself if they are yours: `scholion init --sex … --birth-year …`",
    "fhir.unreadable": "{path} could not be read as JSON: {error}",
    "fhir.not_a_bundle": "this is a FHIR resource of type «{kind}», not a Bundle. Export the whole bundle — a single resource carries no history",
    "ingest_labs.folder_empty": "there is no result file in {path} — neither a PDF nor a CSV/TSV/TXT export",
    "ingest_labs.source_outside_folder": "A file link points outside the selected laboratory folder. Select its actual folder to import it.",
    "ingest_labs.no_pdf_reader": "No PDF reader was found. Install one from the terminal: pip3 "
                                 "install pdfplumber",
    "ingest_labs.folder_not_found": "Folder not found: {path}",

    # ── network access from this Python ───────────────────────────────
    "net.offline": "SCHOLION_OFFLINE=1 — network requests are switched off",
    "server.remote_bind_refused": "refusing to bind {host}: only loopback is allowed, because the profile would otherwise be exposed to the network. Set SCHOLION_ALLOW_REMOTE=1 to override deliberately.",
    "prs.offline": "SCHOLION_OFFLINE=1 — the polygenic-score server is not started (uvx would fetch it from PyPI)",
    "sources.kind.mirror": "Carried in this build, and updated upstream — {n}",
    "sources.kind.pipeline": "Downloaded by the genome pipeline — {n}",
    "sources.kind.live": "Asked at query time, nothing stored — {n}",
    "sources.license_line": "licence: {license}",
    "sources.line_bundled_stamped": "the copy that shipped with the package ({date})",
    "sources.manual.reference": "the reference genome and its annotation are tens of gigabytes; the genome pipeline fetches them once",
    "sources.manual.live": "nothing is stored, so there is nothing to import: the address is asked only when a drug or a locus is missing from the local base, and only that name is sent",
    "sources.title": "**Reference sources** — what this build mirrors, and when it was last brought in",
    "sources.how_to_read": "A source that updates upstream needs an import path, or the mirror drifts away from what it claims. `scholion sources --refresh` brings in the ones that can be automated; the rest name what has to be done by hand and why.",
    "sources.auto_header": "Imported automatically — {n}",
    "sources.manual_header": "By hand — {n}",
    "sources.line_local": "refreshed on this machine ({date})",
    "sources.line_bundled_newer": 'your refresh ({local}) is older than the copy this build carries ({bundled}), so the bundled copy answers',
    "sources.line_local_undated": 'a local copy with no date — it answers, and it cannot be compared with the copy this build carries',
    "sources.line_bundled": "the copy that shipped with the package",
    "sources.cadence": "changes upstream: {text}",
    "sources.offline": "SCHOLION_OFFLINE=1 — an import would have to reach the network, so it is not started",
    "sources.fetch_failed": "could not read {url}",
    "sources.refreshed": "{source}: {n} allele definitions checked, {changed} changed",
    "sources.no_changes": "{source}: checked, nothing had drifted",
    "sources.manual.generic": "this source cannot be imported automatically",
    "sources.manual.mane": "Not imported automatically because it changes the SHAPE of a measurement rather than a value in the base: callability is currently computed over the gene locus with a 10 kb margin, and MANE Select would move it onto the coding sequence of one agreed transcript plus the splice sites. That is a pipeline change with its own reference files, and it has to be a deliberate step with the old and new numbers compared side by side — not a background refresh that quietly changes what a percentage means.",
    "sources.manual.clinvar": "ClinVar is annotated against your own genome, which needs bcftools and the genome pipeline rather than a catalogue download",
    "sources.manual.pgs": "a PGS model is pinned deliberately: adopting a new one breaks the series, so it is a decision, not a refresh",
    "sources.manual.eflm": "this would replace the flat 10 % «at the edge» zone with a per-analyte reference change value — the numbers are within-person biological variation coefficients, which come from this database and from nobody's memory. Registration and a per-analyte review are what stand between here and there.",
    "sources.manual.loinc": "LOINC requires a registered account and accepting its terms, and the mapping of a code to a marker needs medical verification",
    "sources.manual.acmg": "the ACMG secondary-findings list is published in a paper; a person reads it and records the version",
    "sources.manual.longevitymap": "the licence forbids bundling, so the build script fetches it into your own copy",
    "sources.init_hint": "Reference sources: `scholion sources` shows what this build mirrors; `scholion sources --refresh` brings in what can be imported automatically (CPIC today). Nothing is fetched without that command.",
    "net.diag_target_unknown": "«{value}» is not a probe this check knows. The connectivity check chooses from a fixed list of addresses rather than accepting one, because this route is reachable from any page in the browser. Known probes: {accepted}.",
    "net.diag_host_refused": "the connectivity check only probes the reference hosts this tool uses, over https — an arbitrary address is not fetched",
    "net.offline_deliberate": "SCHOLION_OFFLINE=1 — network requests are switched off deliberately",
    "net.offline_hint": "unset the SCHOLION_OFFLINE environment variable if the network is wanted",
    "net.certificates_hint": "This looks like Python on a Mac having no root certificates. Run "
                             "once in the terminal: /Applications/Python\\ 3.13/Install\\ "
                             "Certificates.command (or: pip3 install --upgrade certifi).",
    "net.tls_verify_failed": "Certificate verification failed — the request was cancelled. An "
                             "answer over an unverified channel can be substituted, and the drug "
                             "class and the gene↔drug pair are taken from it. To skip the check "
                             "deliberately: SCHOLION_TLS_INSECURE=1.",
    "net.tls_insecure_warning": "⚠ SCHOLION_TLS_INSECURE=1 — the certificate is NOT verified, "
                                "the answer can be substituted.",

    # ── computing polygenic scores against the PGS Catalog ────────────
    "prs.no_uvx": "uvx was not found — install uv (https://docs.astral.sh/uv)",
    "prs.server_silent": "the just-prs server exited without an answer",
    "prs.server_silent_why": "the just-prs server exited without an answer (exit code {code}). What it said is printed above this line. One known cause: a dependency of the sidecar resolved to a version it was not written for — this run constrains the resolution with «{constraint}» through UV_CONSTRAINT; if the lines above name fastmcp or a tasks extension, the constraint was not applied",
    "prs.search_empty": "search_scores: an empty answer",
    "prs.no_coverable_models": "no coverable models (all of them genome-wide or without metadata)",
    "prs.fallback_chosen": "    fallback search_scores → {pgs_id} ({variants} variants), "
                           "match_rate={rate}",
    "prs.no_traits": "no traits (prs_traits.json is empty, or the --only filter matched nothing)",
    "prs.vcf_not_found": "VCF not found: {path}",
    "prs.normalising": "→ normalising the genome into genotypes (a full VCF takes minutes; the "
                       "result is cached)…",
    "prs.scoring_progress": "→ PGS calculation in progress…",
    "prs.normalised": "  ✓ normalised: {path}",
    "prs.normalise_failed": "  ⚠ normalisation failed ({error}) — computing from the raw VCF "
                            "(slower)",
    "prs.args_rejected": "    ⚠ the server did not accept {args} — retrying without them",

    # ── reading the tabix index ───────────────────────────────────────
    "genome.bad_tabix": "{path}: this does not look like a tabix index",

    # ── the language switcher: every language is named in itself ─────────
    "web.lang.en": "English",
    "web.lang.ru": "Русский",

    # ── web: the page frame ──────────────────────────────────────────────
    "web.header.subtitle": "genome · labs · prescriptions",
    "web.header.local_badge": "runs locally · the assistant is optional",
    "web.header.local_badge_hint": "Why this matters and how to connect a model — «Assistant» in the ☰ menu",
    "web.header.disclaimer": "Not a diagnosis and not a prescription. Material for a conversation "
                             "with your doctor. The assistant does not change therapy.",
    "web.header.build": "build {version}",
    "web.header.language": "Interface language",

    # ── web: the tabs ────────────────────────────────────────────────────
    "web.tab.overview": "Overview",
    "web.tab.labs": "Labs",
    "web.tab.genome": "Genome",
    "web.tab.lifestyle": "Lifestyle",
    "web.tab.second_opinion": 'Radar',
    "web.tab.assistant": "Assistant",

    # ── web: words shared by every screen ────────────────────────────────
    "web.common.loading": "loading…",
    "web.common.loading_parts": "loading… received so far: {done}",
    "web.common.error": "error",
    "web.common.error_prefix": "Error: ",
    "web.common.failed": "did not work out",
    "web.common.failed_prefix": "Did not work out: ",
    "web.common.canceled": "Cancelled",
    "web.common.folder_chosen": "Folder chosen ✓",
    "web.common.folder_reset": "Folder reset",
    "web.common.opening_picker": "Opening the folder picker…",
    "web.common.added": "Added ✓",
    "web.common.saved": "Saved ✓",

    # ── web: the source chips ────────────────────────────────────────────
    "web.source.release": "version {release}",
    "web.source.updated": "updated {date}",
    "web.source.synced": "synced {date}",
    "web.source.absent": "no data",
    "web.source.pick_btn": "folder",
    "web.source.pick_title": "Choose the folder with the data on disk",
    "web.source.reset_title": "Return to the default folder (profile)",
    "web.source.local_label": "Local profile",
    "web.source.local_kinds": "labs, prescriptions, metrics, genome",
    "web.source.profile_updated": "updated {date}",
    "web.source.public_label": "International databases",

    # ── web: the status vocabulary of the badges ─────────────────────────
    "web.flag.high": "above range",
    "web.flag.low": "below range",
    "web.flag.ok": "within range",
    "web.flag.near": "at the edge",
    "web.flag.unknown": "no data",
    "web.flag.unconfirmed": "rule not confirmed",
    "web.flag.unassessed": "not assessed",
    "web.level.high": "important",
    "web.level.moderate": "attention",
    "web.level.low": "ok",
    "web.level.unknown": "no data",
    "web.severity.high": "high risk",
    "web.severity.moderate": "attention",
    "web.severity.low": "low",
    "web.severity.unassessed": "interpretation withheld",
    "interactions.scope_unheld": "Matching medication classes do not establish the specific-drug interaction claimed by this row. No clinical interaction judgement is available for these inputs.",
    "interactions.management_withheld": "Management statement withheld: {reason}",
    "web.near.margin": "{pct}% to the {side} bound {bound}",
    "web.near.corridor": "{pct}% of the corridor width",
    "web.decision.crossed": "action threshold crossed: {label} ({sign} {value})",
    "web.decision.not_reached": "action threshold {value} ({label}) — not reached",

    # ── web: the goal dashboard ──────────────────────────────────────────
    "web.goal.not_set": "No goal has been set yet. The shape of one, filled in, is in "
                        "profile/health_goals.json under `_meta._example`.",
    "web.goal.title": "Your goal for the indicators",
    "web.goal.as_of": "data as of {date}",
    "web.goal.in_one_phrase": "In one phrase:",
    "web.goal.targets_h": "Target values",
    "web.goal.col_marker": "Marker",
    "web.goal.col_now": "Now",
    "web.goal.col_best": "Your best (year)",
    "web.goal.col_target": "Goal",
    "web.goal.lg_now": "now",
    "web.goal.lg_series": "your observations",
    "web.goal.lg_best": "historical best",
    "web.goal.lg_target": "goal",
    "web.goal.lg_window": "your reference window",
    "web.goal.body_h": "Weight and body composition",
    "web.goal.weight": "Weight",
    "web.goal.bodycomp": "Body composition",
    "web.goal.metabolism_h": "Metabolism and hormones",
    "web.goal.fitness_h": "Aerobic fitness and the liver",
    "web.goal.aerobic": "Aerobic fitness",
    "web.goal.ldl_alt": "LDL/ALT",
    "web.goal.ds_fat": "Fat %",
    "web.goal.ds_muscle": "Muscle",
    "web.goal.note": "The data is live, from the same model the rest of the application reads "
                     "(labs + wearable + scales). After a new lab panel or a weigh-in the points "
                     "appear on their own; read them against the yellow target lines and the green "
                     "reference window, both of which come from the goal you set. "
                     "Where body composition is the goal, the key metric is "
                     "{key_metric}, not the number on the scales alone.",
    "web.goal.note_key": "fat down with muscle held",
    "web.goal.chart_nodata": "No series here yet — the chart appears once there are "
                             "measurements to draw.",
    "web.goal.charts_unavailable": "Charts are unavailable (chart.min.js did not load). Restart "
                                   "the application and refresh the page.",

    # ── web: overview ────────────────────────────────────────────────────
    "web.header.subject": "subject {subject}",
    "web.header.genome_gaps": "{n} target genes not read from a genome",
    "web.header.demo_banner": "DEMO — a fictional person. Nothing on these screens is about "
                              "you: the numbers, the prescriptions and the genotypes are "
                              "generated. Run «scholion init» for your own profile.",
    "count.prescriptions.one": "{n} prescription",
    "count.prescriptions.few": "{n} prescriptions",
    "count.prescriptions.many": "{n} prescriptions",
    "web.doc.list_title": "Documents in this build",
    "web.doc.back": "back to the application",
    "web.doc.foot": "A document shipped inside the package. The same text is printed by "
                    "`scholion doc <name>` at the command line.",
    "web.second.for_clinician": "A page for the clinician",
    "web.second.for_clinician_note": "what this program is, in one page — opens in a new tab, "
                                     "prints on one side",
    "web.overview.person_h": "You",
    "web.overview.metrics_h": "Your indicators",
    "web.overview.focus_h": "Focus of attention",
    "web.overview.watched_h": "Markers under control",
    "web.overview.stat_above": "of them above the ceiling",
    "web.overview.stat_below": "of them below the floor",
    "web.overview.stat_abnormal": "out of range, of markers measured",
    "web.overview.stat_suggested": "test candidates",
    "web.overview.red_h": "Out of range now",
    "web.overview.red_window": "over the last 12 months",
    "web.overview.stale_hidden": "Another {count} older than 12 months is hidden — see the «Labs» "
                                 "tab.",
    "web.overview.tests_h": "Test proposals",
    # Two different facts, and the old sentence covered both with the reassuring
    # one: nothing is flagged because nothing is out of range, or because nothing
    # has been measured. The count is what tells them apart.
    "web.overview.no_red": "Nothing outside its range. Markers measured: {n}.",
    "web.overview.no_red_nodata": "Nothing has been measured yet, so there is nothing to "
                                  "flag. Load lab results and this line will mean something.",
    # Same defect as `web.tests.none_pending`, and on the FIRST screen.
    "web.overview.no_priority_tests": "No supported test proposals from the available data.",

    # ── web: focus of attention ──────────────────────────────────────────
    "web.focus.track_tip": "baseline {base} · now {now} · target {target}",
    "web.focus.baseline": "baseline {value}",
    "web.focus.target": "target {value} {unit}",
    "web.focus.since": "since {date}",
    "web.focus.vs_baseline": "{delta} vs baseline",
    "web.focus.mean_over": "mean over {nights} {from} → {to}",
    "web.focus.levers_h": "Levers — what your own data shows",
    "web.focus.expected_prefix": "expected ",
    "web.focus.now": "now: {text}",
    "web.focus.journal_h": "Episode log",
    "web.focus.journal_count": "· {entries}",
    "web.focus.journal_empty": "· still empty",
    "web.focus.alcohol_none": "no alcohol",
    "web.focus.alcohol_light": "1–2 drinks",
    "web.focus.alcohol_heavy": "more",
    "web.focus.late_meal": "late heavy dinner",
    "web.focus.note_placeholder": "note",
    "web.focus.save": "Log it",
    "web.focus.questions_h": "The questions that follow from this",
    "web.focus.entry_removed": "Entry removed ✓",
    "web.focus.entry_saved": "Logged ✓ · {n} in total",
    "web.focus.save_failed": "Could not log it",

    # ── web: labs ────────────────────────────────────────────────────────
    "web.labs.within_h": "Inside their range ({n})",
    "web.labs.other_h": "Other recorded readings ({n})",
    "web.labs.none_out_unassessed": "No assessed reading is flagged out of range. Some readings have no assessment; this is not an all-clear.",
    "web.labs.title": "Labs: {abnormal} out of range of {total}",
    "web.labs.pick_docs": "Folder of studies (PDF)",
    "web.labs.reingest": "Refresh from the folder",
    "web.labs.add_manually": "Add by hand",
    "web.labs.docs_folder_set": "Folder of studies: {path}. The «Refresh» button makes the "
                                "application parse the PDFs and rebuild the lab summary itself — "
                                "labs.json is created automatically, there is nothing to pick.",
    "web.labs.docs_folder_unset": "Point at ONE folder with the source PDFs (e.g. «Laboratory "
                                  "studies»). The application will extract the markers with their "
                                  "dates and build the lab summary itself — there is no separate "
                                  "labs.json to pick.",
    "web.labs.reading_pdf": "Reading the PDFs from the folder…",
    "web.labs.ingest_files": "Files processed: {n}",
    "web.labs.ingest_points": ", points added: {points}, skipped (unchanged / not lab reports): "
                              "{skipped}.",
    "web.labs.ingest_nothing_new": "No new markers found (it may all be loaded already).",
    "web.labs.points_added": "points added: {n} ✓",
    "web.labs.no_new_data": "There is no new data",
    "web.labs.add_note": "The new point goes into your laboratory history. The tools and the trends update immediately.",
    "web.labs.genome_link": "genome: {text}",
    "web.labs.owner_note": "owner's note",

    # ── web: the add forms ───────────────────────────────────────────────
    "web.form.marker": "Marker",
    "web.form.new_option": "— new —",
    "web.form.date_month": "Date (YYYY-MM)",
    "web.form.date_day": "Date (YYYY-MM-DD)",
    "web.form.value": "Value",
    "web.form.save": "Save",
    "web.form.key": "Key",
    "web.form.name": "Name",
    "web.form.name_placeholder": "My marker",
    "web.form.unit": "Unit",
    "web.form.ref_from": "Normal from",
    "web.form.ref_to": "Normal to",
    "web.form.fill_required": "Fill in the marker, the date and the value",

    # ── web: the drug check ──────────────────────────────────────────────
    "web.drug.title": "Check a drug",
    "web.drug.intro": "«Full check» = pharmacogenetics + interactions with your current "
                      "prescriptions + monitoring. It prepares a second opinion for the "
                      "conversation with the doctor.",
    "web.drug.placeholder": "drug name, e.g. metformin or aspirin",
    "web.drug.full_check": "Full check",
    "web.drug.pgx_only": "Pharmacogenetics only",
    "web.drug.names_note": "Local names are resolved automatically: the local database first, "
                           "then the international RxNorm (translation / active substance). Only "
                           "that second step goes to the network, and the only thing sent is the "
                           "drug name you typed — never your profile, your labs or your genome. "
                           "Without a connection the local database answers alone.",
    "web.drug.checking_full": "checking (including the international database)…",
    "web.drug.checking": "checking…",
    "web.drug.found_online": "found online",
    "web.drug.gene": "gene",
    "web.drug.resolved_online": "resolved online",
    "web.drug.phenotype_label": "Patient phenotype:",
    "web.drug.discuss": "What to discuss with the doctor:",
    "web.drug.rxnorm_source": "source: RxNorm/RxClass (the international NLM database)",
    "web.diag.no_internet": "The application has no internet access",
    "web.diag.online_search_off": "Online lookup of drugs and genes is unavailable right now:",

    # ── web: dose and critical context ───────────────────────────────────
    "web.dose.title": "Dose and critical context",
    "web.dose.subtitle": "numbers and references, not «the right direction»",
    "web.dose.doses": "Doses: nutritional {nutritional} · pharmacological {pharmacologic}",
    "web.dose.effect": "effect: {text}",
    "web.dose.by_dose": "on the dose: {text}",
    "web.dose.your_numbers": "your numbers:",
    "web.dose.not_measured": "not taken",
    "web.dose.forms": "Forms: {text}",
    "web.dose.alternatives_h": "What is discussed as an alternative",
    "web.dose.melatonin": "melatonin/sleep: {text}",
    "web.dose.metabolic": "metabolic: {text}",
    "web.dose.caveat": "caveat: {text}",

    # ── web: the second opinion on one prescription ──────────────────────
    "web.rx.title": "Second opinion: {drug}",
    "web.rx.overall": "verdict: {level}",
    "web.rx.class": "class: {name}",
    "web.rx.not_identified": "not recognised in the databases",
    "web.rx.local_db": "local database",
    "web.rx.pgx_unchecked": "Pharmacogenetics was NOT checked against CPIC — {why}. That is not "
                            "the same as «this drug has none».",
    "web.rx.labs_no_rule": "The catalogue holds no lab-monitoring rule for this class ({classes}) — "
                           "which is not the same as «no monitoring is needed».",
    "web.rx.labs_class_unknown": "The class of this drug was not determined, so nothing can be said "
                                 "about lab monitoring.",
    "web.rx.no_pgx": "No gene-based dosing or effect guidance for this drug was found in the CPIC catalogue dated {date}.",
    "web.rx.curated_value": "куратор",
    "web.rx.actionable": "matters",
    "web.rx.your_phenotype": "your phenotype:",
    "web.rx.your_variants": "your variants:",
    "web.rx.no_lab_control": "No specific laboratory monitoring is required for this class.",
    "web.rx.not_taken_yet": "not recorded in this profile",
    "web.rx.monitor_while": "Monitor while taking it: {text}",
    "web.rx.near_note": "Within range, but at the wall of the corridor: {names} — worth watching "
                        "especially closely on this drug.",
    "web.rx.watch_note": "You already have these out of range: {names} — that matters for this "
                         "drug.",
    "web.rx.with_yours": "with yours:",
    "web.rx.mechanism": "mechanism: {text}",
    "web.rx.what_to_do": "what to do: {text}",
    "web.rx.no_interactions_partial": "No explicit interactions were found with the part of your "
                                      "current list that was recognised. NOT compared, because the "
                                      "class could not be determined: {names}.",
    "web.rx.no_interactions": "No explicit interactions with your current prescriptions were "
                              "found.",
    "web.rx.via_gene": "gene {gene}",
    "web.rx.via_drug_name": "by the drug name",
    "web.rx.genotype": "genotype {genotype}",
    "web.rx.clinvar_h": "ClinVar for this drug",
    "web.rx.clinvar_note": "your variants from a fresh ClinVar that relate to this medicine",
    "web.rx.h_genome": "Your genome",
    "web.rx.h_labs": "Your labs",
    "web.rx.h_meds": "Your prescriptions",

    # ── web: what to test ────────────────────────────────────────────────
    "web.tests.title": "Test proposals ({n})",
    "web.tests.done": "taken",
    "web.tests.done_why": "already measured ({date}) — routine control, not a new order; a repeat "
                          "in roughly ~{months} months.",
    "web.tests.specialist": "who to see: {name}",
    "web.tests.why": "what for: {text}",
    # An empty list of suggestions means the rules produced nothing from what is in
    # the profile. It does NOT mean anything about what was ordered or taken —
    # a profile with no labs at all yields exactly the same empty list, and the
    # previous wording told that person their results were on the way.
    "web.tests.none_pending": "No new order comes out of what is in the profile right now. "
                              "That is a statement about these rules and this data — not "
                              "about what you have or have not had taken.",
    "web.tests.routine_h": "Routine control — already taken, watched by interval",

    # ── web: the health radar and the second look ────────────────────────
    "web.delta.unchanged": "unchanged",
    "web.delta.better": "better by {n}",
    "web.delta.worse": "worse by {n}",
    "web.body.title": "Body systems",
    "web.body.figure_h": "Figure",
    "web.body.radar_h": "Radar",
    "web.body.hint": "The glow is the system's score; the ring around an organ is how much "
                     "of that system was measured. Pick a system on either picture.",
    "web.body.of": "{measured} of {total}",
    "web.body.picked": "{label}: {score}/100, measured {measured} of {total}. {where}",
    "web.body.where_organ": "Shown on the body.",
    "web.body.where_blood": "No place on the body — measured in blood.",
    "web.body.where_whole": "No place on the body — it describes the whole of it.",
    "web.body.no_sex": "The profile does not say which sex. The figure is drawn male or "
                       "female, there is no third, and guessing is not on: the radar "
                       "beside it does not depend on sex.",
    "web.body.credit": "Silhouette: Servier Medical Art, CC BY 4.0",
    "web.body.place.pituitary": "pituitary",
    "web.body.place.thyroid": "thyroid",
    "web.body.place.heart": "heart",
    "web.body.place.adrenals": "adrenal glands",
    "web.body.place.liver": "liver",
    "web.body.place.pancreas": "pancreas",
    "web.body.place.kidneys": "kidneys",
    "web.body.place.gonads": "gonads",
    "web.body.where_organs": "Shown on the body: {places}.",
    "web.body.tip_part": "{dom} · {label}: {score}/100, measured {measured} of {total}.\n"
                         "Produced in the {place}.",
    "web.radar.not_enough": "Not enough data for the diagram (at least 3 systems with labs are "
                            "needed). Load the labs from the folder on the «Labs» tab.",
    "web.radar.tip": "{label}: {score}/100 ({ok}/{total} within range)",
    "web.radar.tip_partial": "{label}: {score}/100 ({ok} of the {measured} measured within "
                             "range; the domain declares {total})",
    "web.radar.was": "was {score}/100 over the {compared} markers that have an earlier "
                     "point ({date}) — {word}",
    "web.radar.prev_measurement": "previous measurement",
    "web.radar.no_previous": "there is no previous measurement to compare with",
    "web.radar.now": "now",
    "web.radar.previous": "previous measurement",
    "web.second.title": "Radar — every body system, before the doctor's visit",
    "web.second.print": "Print / PDF",
    "web.second.overall": "Overall health index:",
    "web.second.was": "was {score} ({date})",
    "web.second.stale_lead": "old (not re-measured for ≥1.5 years) — not the current status:",
    "web.second.vs_prev": "against the previous measurement ({date}: {score}/100)",
    "web.second.no_current": "there are no current abnormalities",
    "web.second.factors_h": "The important factors — what to discuss with the doctor",
    "web.second.no_domain_issues": "No clear abnormalities among the {n} body systems "
                                   "there was enough data to judge.",
    "web.second.no_domain_data": "No body system has enough measured to be judged yet. "
                                 "The radar shows the shape; the verdicts wait for data.",
    "web.second.print_title": "Scholion — material for a conversation, prepared at home",
    "web.second.print_name": "Name",
    "web.second.print_dob": "Date of birth",
    "web.second.print_date": "Date",
    "web.second.print_foot": "This sheet is generated on the patient's own computer from files "
                             "the patient maintains. It is not a laboratory report and carries no "
                             "accession number: every value on it should be checked against the "
                             "original before it is acted on. It is not a diagnosis, not a "
                             "prescription, and asks for nothing except that the questions on it "
                             "be considered.",
    "web.second.pgx_h": "Pharmacogenetics — for the future",
    "web.second.no_drug_flags": "None of the {n} watch-list drugs there was a genotype for "
                                "raised a flag.",
    "web.second.pgx_basis": "{k} of {n} could be judged from the genotypes on file. The rest "
                            "print the general rule for the drug — not a statement about you.",
    "web.second.pgx_basis_none": "None of the {n} could be judged from the genotypes on file: "
                                 "what follows is the general rule for each drug, not a "
                                 "statement about you.",
    "web.second.no_drug_data": "None of the {n} watch-list drugs could be judged — the profile "
                               "carries no genotype for the genes they depend on. This is a "
                               "statement about the data, not about the drugs.",
    "web.second.tests_h": "Tests to discuss",
    "web.panels.genetic": "Genetic panel",
    "web.tests.none_supported": "No supported test proposals from the available data.",
    "web.second.by_system_h": "By body system — what is outside the corridor, what acts on it, what to ask",
    "web.second.genetics_lead": "Each block also carries the system's genetic half: the gene list composed from the Gene Curation Coalition's export (who asserted each link, how strongly, under which inheritance), and how much of it was read in this genome — never inside the 0–100 index or the verdict. Polygenic scores stay on the Genome tab. Where the genome is not a full one, the block says what a full genome would add.",
    "web.second.systems_silent": "nothing open on: {systems}",
    "web.second.tests_all_placed": "every pending suggestion stands in a system's block above",
    "web.second.routine_elsewhere": "Another {n} are routine control — already taken, watched "
                                    "by interval. They are on the tab",

    # ── proposing a goal ─────────────────────────────────────────────────
    # Three sources, and the wording of each says what kind of claim it is. The
    # personal best is deliberately «where you have been», not «where you should
    # be»: nobody recommended that number, the person's own body produced it.
    "goalgen.why.guideline": "{body} publishes this target ({year}).",
    "goalgen.why.guideline_conditional": "{body} publishes this target ({year}) for people "
                                         "with {condition}. Whether that is you is not "
                                         "something this profile can confirm.",
    "goalgen.why.no_target": "{body} looked at this marker and declined to set a target. "
                             "That is the finding, not a gap — no number is proposed here.",
    "goalgen.why.personal_best": "An observed historical value — {date}, out of {readings} over {months} months. An extreme in the recorded series is not a health optimum or a treatment target.",
    "goalgen.why.reference": "The wall of the laboratory corridor. Weaker than the other two: "
                             "«inside the range» is where most people already are, and is "
                             "not an aim.",
    "goalgen.how_to_read": "A proposed clinical target requires its own support and known applicability. Recorded values and reference bounds remain observations, not automatic treatment goals. Existing goals entered by you or your clinician are kept.",
    "goalgen.basis": "Target support: {detail}",
    "goalgen.observation_only": "Observation only; this number is not a proposed treatment target.",
    "goalgen.observed_value": "Recorded comparison value: {value} {unit}; observation date: {date}.",
    "goalgen.skip.censored": "the latest result is a bound, not an exact value; goal comparison is withheld",
    "goalgen.skip.target_basis": "the clinical target or its applicability is not independently supported",
    "goalgen.skip.observation_only": "observations are available, but do not establish a clinical target",
    "goalgen.skip.no_series": "nothing measured",
    "goalgen.skip.no_direction": "the catalogue does not record which direction is better "
                                 "for this marker, so no goal is proposed rather than one "
                                 "pointing the wrong way",
    "goalgen.skip.too_few_points": "fewer than three readings — that is not a trend",
    "goalgen.skip.too_short_a_window": "every reading falls inside six months",
    "goalgen.skip.dates_unreadable": "the dates of the readings do not read as dates, so the span they cover is unknown",
    "goalgen.skip.already_there": "your best is where you are now",
    "goalgen.skip.society_withdrew_the_target": "the society that set the target withdrew it",
    "goalgen.skip.nothing_to_go_on": "no published target, no usable series, no corridor",
    "goalgen.title": "Proposed goals",
    "goalgen.none": "No supported applicable clinical target was proposed. This does not establish that a goal is unnecessary; more measurements alone do not supply the missing clinical grounds.",
    "goalgen.skipped_h": "Not proposed for, and why",
    "goalgen.src.guideline": "clinical guideline",
    "goalgen.src.personal_best": "your own best",
    "goalgen.src.reference": "laboratory corridor",
    "web.goalgen.h": "Let the application propose a goal",
    "web.goalgen.intro": "It reads what you have measured and what the clinical associations "
                         "publish, and proposes a target for each marker there is enough to "
                         "propose one for. Every line says where its number came from. "
                         "Nothing is written until you press «Save».",
    "web.goalgen.btn": "Propose a goal",
    "web.goalgen.save": "Save the ones ticked",
    "web.goalgen.saved": "Saved to your goal — {n} target(s).",
    "web.goalgen.now": "now",
    "web.goalgen.reached": "you have been here before",
    "web.goalgen.pick": "source",

    # ── the genetic side of the lipid profile (PCSK9 + Lp(a)) ────────────
    "lipidgen.title": "The genetic side of the lipid profile",
    "lipidgen.headline.carrier": "A protective loss-of-function variant of PCSK9 is carried. "
                                 "Part of the LDL-C picture is inheritance rather than habit — "
                                 "which explains a low value, and does not replace measuring one.",
    "lipidgen.headline.not_carrier": "No protective PCSK9 variant among those read. That is the "
                                     "common answer, not a finding: it means the LDL-C measurement "
                                     "stands on its own.",
    "lipidgen.headline.unread": "The PCSK9 positions have not been read, so nothing can be said "
                                "about them yet — which is different from saying there is nothing "
                                "there.",
    "lipidgen.headline.no_genome": "No genome is being read at the moment, so nothing is said about PCSK9 — neither present nor absent. The reason, and what to do about it, is in the genome status at the top of the tab.",
    "lipidgen.how_to_read": "Two facts that are misread apart. Carrying a PCSK9 loss-of-function "
                            "variant says how much of the LDL-C picture is fixed at birth. Lp(a) "
                            "is invisible to the rest of a lipid panel — it is set at birth too, "
                            "it does not move with the things LDL-C moves with, and a normal panel "
                            "with a high Lp(a) is a normal panel that has missed the finding. "
                            "Neither is a risk calculation and neither is a reason to start or "
                            "stop a therapy.",
    "lipidgen.copies.0": "not a carrier — no buffer from this variant; the LDL-C measurement stands on its own",
    "lipidgen.copies.1": "one copy — lower LDL-C through life, and a materially lower risk of coronary heart disease",
    "lipidgen.copies.2": "two copies — the same effect, stronger; very rare, and worth confirming by another method",
    "lipidgen.lpa.h": "Lipoprotein(a)",
    "lipidgen.lpa.order_it": "Not measured. Lp(a) is worth measuring ONCE in a lifetime — the "
                             "level is largely fixed at birth and barely moves afterwards — and "
                             "the moment for it is BEFORE a decision about lipid therapy, not "
                             "after. Ask for it in nmol/L: the mg/dL conversion is not exact, "
                             "because the apo(a) isoform differs in size from person to person.",
    "lipidgen.lpa.estimate_limit": "A polygenic score for Lp(a) is a genetic ESTIMATE and cannot "
                                   "stand in for the measurement. The level is driven mostly by "
                                   "the number of KIV-2 repeats inside LPA — a copy-number "
                                   "variant that short-read sequencing and SNP arrays see poorly. "
                                   "The catalogue's own «Moderate» mark on this model is that "
                                   "limit, not a gap in the catalogue.",
    "lipidgen.lpa.measured": "measured {value} {unit} · {date}",
    "lipidgen.lpa.above": "above the reference bound of {ref}",
    "lipidgen.waiting_h": "Read, but not interpreted here",
    "lipidgen.unread": "not read",
    "lipidgen.carrier": "carrier",
    "lipidgen.not_carrier": "not a carrier",
    "web.genome.lipidgen_h": "Lipids — the part that is inherited",
    "web.genome.nav_lipids": "Lipids",

    # ── web: prescriptions ───────────────────────────────────────────────
    "web.meds.title": "Prescriptions (editable)",
    "web.meds.note": "Prescriptions added here join your regimen and take part in the checks and the test suggestions.",
    "web.meds.drug": "Drug",
    "web.meds.drug_placeholder": "e.g. Atorvastatin",
    "web.meds.dose": "Dose",
    "web.meds.dose_placeholder": "20 mg",
    "web.meds.comment": "Note",
    "web.meds.comment_placeholder": "indication/comment",
    "web.meds.status": "Status",
    "web.meds.status_active": "active",
    "web.meds.status_paused": "paused",
    "web.meds.status_stopped": "stopped",
    "web.meds.not_current": "not current: {status}",
    "web.meds.add": "Add",
    "web.meds.remove": "remove",
    "web.meds.empty": "Nothing here yet.",
    "web.meds.enter_name": "Enter a drug",
    "web.meds.added_attention": "Added — there is something to pay attention to",
    "web.meds.removed": "Removed",

    # ── web: personal metrics ────────────────────────────────────────────
    "web.metrics.device_label": "Main wearable",
    "web.metrics.device_none": "No wearable device",
    "web.metrics.profile_note2": "These are preconditions the application cannot derive and will not invent. Without sex, a dozen reference intervals are withheld rather than guessed; without a year of birth, the age-banded rows of a lab form cannot be read; without a height there is no body-mass index; and where two devices measured the same thing, the one named here answers. Saying there is no wearable is an answer too — nothing asks again.",
    "web.metrics.panel_label": "Reference panel for percentiles",
    "web.metrics.panel_from_genome": "{value} — determined from your own genome ({date})",
    "web.metrics.panel_stated": "{value} — set by hand, overriding what the genome says",
    "web.metrics.panel_unknown": "not determined — percentiles use a default panel and say so. It is settled while a genome is prepared, not by answering a question here.",
    "web.metrics.missing_head": "Not recorded yet — and what each absence costs",
    "web.metrics.title": "Personal health metrics",
    "web.metrics.sex": "sex",
    "web.metrics.sex_label": "Sex",
    "web.metrics.male": "male",
    "web.metrics.female": "female",
    "web.metrics.age": "age",
    "web.metrics.height": "height, cm",
    "web.metrics.height_label": "Height, cm",
    "web.metrics.bmi": "BMI",
    "web.metrics.profile_btn": "Profile fields",
    "web.metrics.add_btn": "Add a measurement",
    "web.metrics.birth_year": "Year of birth",
    "web.metrics.profile_note": "Saved to your measurements. The BMI is computed from the height and the latest weight.",
    "web.metrics.profile_saved": "Profile saved ✓",
    "web.metrics.name_placeholder": "HRV",
    "web.metrics.add_note": "Saved to your measurements. The trends and the BMI update immediately.",

    # ── web: the bullet board "now → goal" ───────────────────────────────
    "web.bullet.title": "Now → goal",
    "web.bullet.good": "the goal is reached or the value is within range",
    "web.bullet.warn": "within the corridor, but the goal is not reached",
    "web.bullet.crit": "outside the reference corridor",
    "web.bullet.none": "no data",
    "web.bullet.no_target": "no goal",
    "web.bullet.target": "goal {value}",
    "web.bullet.src_goal": "the goal you set",
    "web.bullet.src_ref": "the wall of the laboratory corridor",
    "web.bullet.src_norm": "general advice",
    "web.bullet.src_own": "derived from your own data",
    "web.bullet.legend_notch": "the notch is the goal",
    "web.bullet.legend_zone": "the goal zone",
    "web.bullet.group.body": "Body composition",
    "web.bullet.group.metabolism": "Metabolism",
    "web.bullet.group.bones": "Bones",
    "web.bullet.group.fitness": "Fitness and recovery",
    "web.bullet.group.other": "Other",
    # The `match` lists below are NOT text: they are the labels as they arrive from
    # `profile/lifestyle_brief.json`, and the page groups the rows by matching them exactly.
    # Nothing here is printed — an entry that matches no label simply groups nothing.
    # The label's language is the language of the person's own forms, not of the interface,
    # so both spellings are listed: with the Russian ones alone every row of the English demo
    # profile («VO2max», «Resting pulse», «Steps», «Sleep») fell into «Other» and the groups
    # stood empty, while dropping them would do the same to a Russian profile read in English.
    "web.bullet.match.body": "Weight|Body fat|Muscle mass|BMI|"
                             "Вес|Доля жира|Мышечная масса|ИМТ",
    "web.bullet.match.metabolism": "HOMA-IR|Fasting insulin|Triglycerides|LDL|Apolipoprotein B|"
                                   "Uric acid|"
                                   "Инсулин натощак|Триглицериды|ЛПНП|Аполипопротеин "
                                   "B|Мочевая кислота",
    "web.bullet.match.bones": "Ionised calcium|Osteocalcin|Parathyroid hormone|25-OH vitamin D3|"
                              "Ионизир. кальций|Остеокальцин|Паратгормон|25-OH витамин D3",
    "web.bullet.match.fitness": "VO2max|VO₂max|Resting pulse|HRV|HRV (rMSSD)|Steps|Sleep|"
                                "Deep sleep|Time to fall asleep|"
                                "Пульс покоя|ВСР (rMSSD)|Шаги в день|Сон|Глубокий сон|Время "
                                "засыпания",
    "web.bullet.match.hero": "Body fat|Muscle mass|HOMA-IR|Доля жира|Мышечная масса",

    # ── web: lifestyle ───────────────────────────────────────────────────
    "web.life.title": "Lifestyle",
    "web.life.ok": "within range",
    "web.life.warn": "attention",
    "web.life.bad": "below the goal",
    "web.life.none": "—",
    "web.life.stable": "steady",
    "web.life.trend_3m": "{delta} over 3 months",
    "web.life.card_meta": "latest {date} · smoothed {smooth} · since {since}",
    "web.life.rebuilding": "rebuilding…",
    "web.life.garmin_done": "Garmin refreshed: {metrics} metrics ({range})",
    "web.life.garmin_nights": "nights of sleep {n}",
    "web.life.garmin_preserved": "kept from the previous file: {n}",
    "web.life.fitness_score": "display index /100",
    "web.life.hero": "{label} · goal {target}",
    "web.life.no_wearable": "There is no wearable data yet.",
    "web.life.shifted_h": "What moved over 3 months",
    "web.life.right_way": "In the right direction:",
    "web.life.needs_attention": "Needs attention:",
    "web.life.no_trends": "There is not enough data for trends yet.",
    "web.life.waist": "Waist, cm",
    "web.life.waist_placeholder": "e.g. 104",
    "web.life.date": "Date",
    "web.life.date_placeholder": "YYYY-MM-DD",
    "web.life.waist_save": "Log it",
    "web.life.waist_note": "the only metric entered by hand",
    "web.life.waist_metric": "Waist",
    "web.life.waist_unit": "cm",
    "web.life.enter_waist": "Enter the waist circumference, cm",
    "web.life.group_anthro": "Anthropometry and body composition",
    "web.life.group_activity": "Activity",
    "web.life.group_recovery": "Recovery and the autonomic system",
    "web.life.workouts_h": "Workouts, all time",
    "web.life.wk_last_year": "last year: {year}",
    "web.life.wk_hours_total": "{hours} h in total",
    "web.life.wk_hours": "{hours} h",

    # ── web: the lifestyle brief ─────────────────────────────────────────
    "web.brief.sections_h": "Assessment details",
    "web.brief.review_badge": "review",
    "web.brief.actions_h": "Saved plan and notes",
    "web.brief.needs_review": "the brief needs a review",
    "brief.review.status.ok": "in range",
    "brief.review.status.low": "below range",
    "brief.review.status.high": "above range",
    "brief.review.status.unknown": "no range",
    "brief.review.value": "{value}{unit} on {date}, {status}",
    "brief.review.no_before": "no measurement before",
    "brief.review.row": "{name}: {before} → {after}",
    "brief.review.no_brief": "There is no lifestyle brief in this profile.",
    "brief.review.no_block": "The brief has no block «{block}».",
    "brief.review.nothing": "No block of the brief needs a review.",
    "brief.review.no_changes": "none of the markers this block watches has a measurement after that date",
    "brief.review.title": "Review of «{title}» (block {block})",
    "brief.review.reviewed": "Wording read on {reviewed}; the newest watched measurement is from {newest}.",
    "brief.review.request_h": "Request for the assistant:",
    "brief.review.request": "Please review one block of my lifestyle brief (profile/lifestyle_brief.json): block «{block}», «{title}».\n\nIts wording was last checked on {reviewed}. These watched measurements arrived since:\n{changes}\n\nWhat to watch for, in the author's words: {hint}\n\nThe current wording, with its live tokens:\n{body}\n\nDecide whether its conclusion still follows from these measurements. If it does, say so and set «reviewed» of this block to today. If it does not, rewrite this block only: keep every {{{{lab:…}}}} token so the numbers stay live, write no number by hand, keep the caveats, and set «reviewed» to today.",
    "web.brief.review_btn": "Review",
    "web.brief.review_all": "Review what changed",
    "web.brief.review_h": "What arrived after the wording was read on {reviewed}",
    "web.brief.review_moved": "moved from «{from}» to «{to}»",
    "web.brief.review_explain": "The numbers inside the block update by themselves; a review decides whether its conclusion still follows from these measurements. If it does, press «The wording still holds». If it does not, hand the block to the assistant with the request below.",
    "web.brief.review_copy": "Copy the request for the assistant",
    "web.brief.review_copied": "The request is in the clipboard. It holds your data — paste it only where you are content for it to be kept.",
    "web.brief.review_copy_failed": "The clipboard is closed to this page; the request is shown below — select it and copy it.",
    "web.brief.new_data": "New data has arrived since the wording was last edited:",
    "web.brief.block_dates": "text from {reviewed}, data from {newest}",
    "web.brief.still_true": "The wording still holds",
    "web.brief.numbers_note": "The numbers are recomputed automatically — it is the conclusions "
                              "that need a review. Ask the assistant to update the brief.",
    "web.brief.dropped_h": "Alarms called off — what not to do",
    "web.brief.compiled": "Wording from {date}; the numbers are substituted from the profile every "
                          "time it is opened.",

    # ── web: genome ──────────────────────────────────────────────────────
    "web.genome.title": "Genome — the full picture",
    "web.genome.sections": "Genome sections",
    "web.genome.nav_findings": "Findings",
    "web.genome.nav_sources": "Sources",
    "web.genome.findings_none": "Nothing found: either no genome is being read, or no source has marked anything. Which of the two is said in the genome status above.",
    "web.genome.findings_note": "ClinVar classifications come first, ordered by category and review status. This is not a ranking of personal risk. Open a variant to review its reading and context.",
    "web.common.close": "close",
    "web.genome.nav_summary": "Summary",
    "web.genome.nav_updates": "Updates",
    "web.genome.nav_risks": "Risks (PGS)",
    "web.genome.nav_longevity": "Longevity",
    "web.genome.nav_clinvar": "ClinVar",
    "web.genome.nav_locus": "Locus lookup",
    "web.genome.pick_h": "The folder holds several files — which one is your genome?",
    "web.genome.pick_why": "While the choice is open no locus is read at all: the sections below are empty for that reason and not because the genome holds nothing. The choice is kept and will not be asked again.",
    "web.genome.pick_btn": "This one is mine",
    "web.genome.chosen_gone": "The file that was chosen is no longer there: {path}",
    "web.genome.set_aside": "Set aside as extractions from a genome:",
    "web.genome.why.sites_only": "called at a list of positions",
    "web.genome.why.annotated_copy": "an annotated copy",
    "web.genome.why.declared": "declares itself derived",
    "web.genome.assembly": "assembly {name}",
    "web.genome.sample": "sample {name}",
    "web.genome.db_connected": "database connected",
    "web.genome.db_not_connected": "database not connected",
    "web.genome.db_after_script": "the genome side answers once a full VCF is connected — "
                                 "`scholion doc preparing-the-genome` describes how",
    "web.genome.path_open": "{name} — open",
    "web.genome.path_closed": "{name} — closed: {why}",
    "web.genome.intro": "Genome findings and their sources are available here. Your data stays on this device.",
    "web.gene_card.diagnosis_caution": "This is not a diagnosis.",
    "web.gene_card.gout_caution": "This is not a gout diagnosis.",
    "web.gene_card.literature_caution": "This is not a complete literature search.",
    "web.gene_card.finding_reading_limit": "The list does not exclude a second variant, deletions/duplications or unread regions.",
    "web.genome.interpretation_note": "Use genetic findings as context when talking to your clinician. A study association is not a diagnosis or a measurement of your body, and it does not by itself predict behaviour, response to stress or the right drug dose.",
    "web.genome.updates_h": "Database updates",
    "web.genome.updates_note": "check the genome against a fresh ClinVar and show what is new",
    "web.genome.prs_h": "Polygenic risks (PGS)",
    "web.genome.longevity_h": "Longevity",
    "web.genome.clinvar_h": "Clinically significant findings (ClinVar)",
    "web.genome.locus_h": "Look up any locus",
    "web.genome.locus_placeholder": "rsID or gene, e.g. rs4149056 or CFTR",
    "web.genome.find": "Find",
    "web.genome.unknown_gene": "The gene is not in the coordinate reference.",
    "web.genome.loci": "loci:",
    "web.genome.genotype": "genotype",
    "web.genome.coverage": "coverage {value}",
    # Not «reference»: there is no row at this position, and a file of variants
    # cannot tell a reference base from a base nobody read. The CLI renders this
    # state as a refusal; the card has one line and says the same thing in it.
    "web.genome.assumed_ref": "no row at this position — reference or not read",

    # ── web: polygenic scores ────────────────────────────────────────────
    "web.prs.not_ready": "The polygenic scores have not been computed yet.",
    "web.prs.above_average": "above the population average ({pop})",
    "web.prs.low_coverage": "coverage below 90% — approximate",
    "web.prs.stat_traits": "traits",
    "web.prs.stat_reliable": "reliable",
    "web.prs.stat_high": "above average (≥80)",
    "web.prs.scale_note": "The scale is a position in the population (0–100 percentile), NOT a "
                          "probability of disease.",
    "web.prs.high_h": "Noticeably above average (screening)",
    "web.prs.all_h": "All traits by category",
    "web.prs.evidence_unknown": 'Evidence level not specified',
    "web.prs.evidence_default": 'Models without a separate label have research-grade evidence. Each model’s evidence level is stated in the details.',
    "web.prs.legend": "Green ≤20 · blue in the middle · orange ≥80.",
    "web.prs.no_model": "no model",

    # ── web: longevity ───────────────────────────────────────────────────
    "web.longevity.not_ready": "The longevity layer has not been built yet.",
    "web.longevity.apoe_status": "APOE — status",
    "web.longevity.apoe_favourable": "A favourable genotype: a lower risk of Alzheimer's, "
                                     "associated with longevity, usually lowers LDL.",
    "web.longevity.apoe_e4": "There is an ε4 component — a raised risk of Alzheimer's and "
                             "cardiovascular disease; discuss it with the doctor.",
    "web.longevity.apoe_generic": "ε2/ε3/ε4 are determined from these two SNPs.",
    "web.longevity.what_is_apoe": "APOE is the most studied gene of this layer: the same pair of positions decides both the variant linked to Alzheimer\u2019s risk and the one seen more often in people who live long. It is a factor, not a diagnosis, and it says nothing about what has already happened.",
    "web.longevity.technical": "How this is computed",
    "web.longevity.stored_note": "The note written when this layer was built",
    "web.longevity.action_h": "What to do about it",
    "web.longevity.no_action": "nothing to do — this is knowledge, not a prescription",
    "web.longevity.found_h": "What was found",
    "web.longevity.quiet_h": "Checked, and no effect in this direction",
    "web.longevity.nothing_found": "None of the markers checked carries an allele in the longevity direction. That is the ordinary answer, not a finding.",
    "web.longevity.confidence.curated": "source: curated catalogue",
    "web.longevity.confidence.high": "sources: strong",
    "web.longevity.confidence.medium": "sources: moderate",
    "web.longevity.confidence.low": "sources: weak",
    "web.longevity.carries": "carries the allele",
    "web.longevity.stat_checked": "variants checked",
    "web.longevity.stat_carrier": "non-reference readings in association catalogue",
    "web.longevity.stat_genes": "genes",
    "web.longevity.key_markers_h": "Key markers",
    "web.longevity.by_gene_h": "Significant carrier status by gene",
    "web.longevity.by_gene_note": "A catalogue from the literature: you carry a variant that has "
                                  "been studied in the context of longevity. The direction of most "
                                  "associations is not encoded — this is a navigator across genes, "
                                  "not a risk estimate.",

    # ── web: ClinVar findings ────────────────────────────────────────────
    "web.clinvar.not_run": "The ClinVar annotation has not been run yet.",
    "web.clinvar.nothing": "No significant findings were extracted",
    "web.clinvar.experts": "experts",
    "web.clinvar.several_labs": "several laboratories",
    "web.clinvar.actionable_of": 'Total records: {total}. Of these, {primary} relate to pathogenic variants, drug response, increased risk or protective variants.',
    "web.clinvar.intro": 'Open a gene card to see the variant found in your genome and what is known about its impact on health.',
    "web.clinvar.w_pathogenic": "pathogenic",
    "web.clinvar.w_pgx": "pharmacogenetics",
    "web.clinvar.w_risk": "risk factors",
    "web.clinvar.show_weak": 'Other associations and variants of uncertain significance ({n})',

    # ── web: checking the databases for updates ──────────────────────────
    "web.updates.never": "No database update checks have been recorded.",
    "web.updates.last_check": "Last check:",
    "web.updates.nothing_new": "Nothing new since the last check.",
    "web.updates.new_h": "New findings ({n})",
    "web.updates.changed_h": "The classification changed ({n})",
    "web.updates.check_btn": "Refresh ClinVar",
    "web.updates.in_progress": "the check is running…",
    "web.updates.downloading": "Downloading a fresh ClinVar and comparing it with your genome — "
                               "this takes a few minutes.",
    "web.updates.failed": "The check did not finish (code {code}).",

    # ── web: the assistant tab ───────────────────────────────────────────
    "web.assistant.title": "The assistant — an optional layer",
    "web.assistant.works_without": "the application works without an assistant",
    "web.assistant.everything_local": "All the numbers, flags, trends, pharmacogenetics, the "
                                      "«second opinion» and the checklist for the next blood draw "
                                      "are computed by code on your machine. Neither the internet "
                                      "nor a language model is needed for that.",
    "web.assistant.scan_lead": "Verified by a scan of its own code when this page was opened:",
    "web.assistant.network_lead": "The application can reach outside only on your command, and "
                                  "what leaves is the query itself — a drug name, an rsID — not "
                                  "the profile and not the genome:",
    "web.assistant.ingest_hosts": "The data preparation scripts that you run by hand (assembling "
                                  "the genome, updating the reference books) download from: "
                                  "{hosts}.",
    "web.assistant.engine_does": "Computed by code",
    "web.assistant.adds": "Added by the assistant",
    "web.assistant.curated_h": "The texts the assistant writes",
    "web.assistant.curated_note": "The wording is curated by the assistant, the numbers inside it "
                                  "are substituted by the engine at the moment of display — which "
                                  "is why the figures in these texts do not go stale, while the "
                                  "wording is marked as needing a review once data newer than it "
                                  "appears.",
    "web.assistant.connect_h": "How to connect a model",
    "web.assistant.connected": "connected",
    "web.assistant.ready": "ready to connect",
    "web.assistant.missing": "not found",
    "web.assistant.absent": "absent",
    "web.assistant.stale": "needs a review",
    "web.assistant.fresh": "fresh",
    "web.assistant.updated": "updated {date}",
    "web.assistant.no_date": "no date",
    "web.assistant.tab_of": "the «{tab}» tab",
    "web.assistant.review_blocks": "review: {blocks}",
    "web.assistant.collect_btn": "Collect the context and copy it",
    "web.assistant.context_warning": "The collected text contains your personal medical data — "
                                     "paste it only where you are content for it to be kept.",
    "web.assistant.collecting": "collecting…",
    "web.assistant.collect_failed": "did not work out",
    "web.assistant.copied": "copied to the clipboard",
    "web.assistant.collected": "{chars} characters · saved: {path}",
    "web.assistant.toast_clipboard": "The context is in the clipboard — paste it into the "
                                     "conversation with the model",
    "web.assistant.toast_file": "The context has been saved to a file",

    # ── web: the guide tab ─────────────────────────────────────────────
    "web.tab.guide": "Guide",
    "web.guide.title": "Guide",
    "web.guide.intro": "Interface colours, labels and terms. Interpretations of personal results appear beside those results on their own screens.",

    "web.guide.sources_h": "Where a number comes from",
    'web.guide.sources_body': 'Measurements retain their dates and recorded origins. Genetic explanations retain their literature and database sources in the expandable evidence. Personal records stay distinct from reference knowledge; values are computed locally whether or not an assistant is connected.',

    "web.guide.status_h": "Colours and badges",
    "web.guide.status_intro": "The same five badges recur on almost every page. Colour is never the only signal — a number and a caption always sit next to it, so the badge stays readable even where colour is not.",
    "web.guide.status_good_label": "good",
    "web.guide.status_good_why": "The goal is reached, or there is no goal and the value sits "
                                 "inside the reference range.",
    "web.guide.status_warning_label": "warning",
    "web.guide.status_warning_why": "Inside the reference range, but a personal goal is not yet "
                                    "reached — or a pharmacogenetic effect worth a moment's "
                                    "attention, not a red flag.",
    "web.guide.status_critical_label": "critical",
    "web.guide.status_critical_why": "Outside the laboratory reference range, or a safety flag "
                                     "raised from your own profile.",
    "web.guide.status_near_label": "at the edge",
    "web.guide.status_near_why": "The value is inside the reference range and close to a boundary.",
    "web.guide.status_unknown_label": "no data",
    "web.guide.status_unknown_why": "Nothing to judge yet — not measured, or not present in "
                                    "your files.",
    "web.guide.status_three_note": "Three display states: good, warning, critical. At the edge describes a value near a boundary; no data means the measurement is missing.",

    "web.guide.tour_h": "What each page is for",
    'web.guide.tour_overview': 'The person map, expandable system insights and annual phenotype dynamics together. Highlighted headings open the attention cards. Genetic and lifestyle details stay in their own linked sections. Buttons open the visit brief and changes since the saved review.',
    'web.guide.tour_labs': 'Current laboratory measurements grouped by body system. Each group shows measured and abnormal counts and opens the individual values and their history.',
    "web.guide.tour_genome": "Polygenic scores as population percentiles, longevity-linked "
                             "variants, ClinVar findings in your genome, a check for what "
                             "changed since ClinVar was last read, and a lookup by gene or "
                             "rsID.",
    "web.guide.tour_lifestyle": "Wearable-derived metrics against a personal goal, a bullet bar "
                                "per metric, and workout history.",
    'web.guide.tour_second_opinion': 'The figure and radar show body systems. Open a system for current laboratory values, dynamics, gene explanations, relevant prescriptions and qualified comparisons. Gene function and available variant interpretation come before confidence and expandable evidence.',
    "web.guide.tour_assistant": "Whether a language model is connected, what it is and is not "
                                "allowed to see, and how to connect one if you want richer "
                                "wording on top of the same numbers.",

    "web.guide.terms_h": "Terms",
    "web.guide.term_prs_label": "PRS, percentile",
    "web.guide.term_prs_body": "A polygenic score turned into a position in a reference "
                               "population, 0 to 100. Not a diagnosis and not a probability of "
                               "disease — a percentile says where you sit in a distribution, "
                               "nothing more. Built mostly from European-ancestry cohorts; "
                               "outside that ancestry the percentile is less exact.",
    "web.guide.term_pgx_label": "Pharmacogenetics (PGx)",
    "web.guide.term_pgx_body": "How your own genotype at a handful of well-studied genes "
                               "(CYP2C9, CYP2C19, SLCO1B1 and others) changes how a specific "
                               "drug is likely to be processed — faster, slower, or with a "
                               "raised chance of a side effect. A pharmacogenetic flag is a "
                               "reason to ask a prescriber a specific question, not an "
                               "instruction to change a dose yourself.",
    "web.guide.term_clinvar_label": "ClinVar tiers",
    "web.guide.term_clinvar_body": "Findings in your genome are grouped by what ClinVar says "
                                   "about them: pathogenic (disease-causing), drug response, "
                                   "risk factor, or protective are shown first; association and "
                                   "uncertain significance — the weakest, least actionable tiers "
                                   "— sit behind a «show more» so they do not crowd out the "
                                   "rest.",
    "web.guide.term_confidence_label": "Genome read confidence",
    "web.guide.term_confidence_body": "A genotype can be called directly from the sequencing "
                                      "data, or — at a site with no variant on record — "
                                      "confirmed as reference by an explicit 0/0 call, which is "
                                      "not the same as a site simply missing from the file. Low "
                                      "read depth at a called site is flagged in place, next to "
                                      "the number it affects.",
    "web.guide.term_sources_label": "Local vs public",
    "web.guide.term_sources_body": "«Local» is a file already on this machine: your labs, your "
                                   "genome, your prescriptions. «Public» is a reference database "
                                   "read over the network to interpret them — ClinVar for "
                                   "variant significance, RxClass for drug classes, Ensembl for "
                                   "coordinates. The engine never sends your file contents to a "
                                   "public source — only the query, such as a drug name or an "
                                   "rsID.",

    "web.guide.footer": "Every screen carries its own note on what it can and cannot tell you. "
                        "This page is the map to the interface, not a substitute for those "
                        "notes, and not medical advice.",

    # ── web: workout types (the key is the identifier Garmin sends) ──────
    "web.workout.Running": "Running",
    "web.workout.Tennis": "Tennis",
    "web.workout.Swimming": "Swimming",
    "web.workout.Cycling": "Cycling",
    "web.workout.Walking": "Walking",
    "web.workout.Hiking": "Hiking",
    "web.workout.SnowSports": "Skiing/snowboarding",
    "web.workout.HighIntensityIntervalTraining": "Strength training",
    "web.workout.TraditionalStrengthTraining": "Strength training",
    "web.workout.FunctionalStrengthTraining": "Functional",
    "web.workout.Pickleball": "Pickleball",
    "web.workout.Golf": "Golf",
    "web.workout.Rowing": "Rowing",
    "web.workout.Yoga": "Yoga",
    "web.workout.Pilates": "Pilates",
    "web.workout.MindAndBody": "Mind and body",
    "web.workout.MixedCardio": "Cardio",
    "web.workout.Elliptical": "Elliptical",
    "web.workout.PaddleSports": "Paddle",
    "web.workout.Other": "Other",

    # ── the local server: what it answers a request with ─────────────────
    "server.pick.labs": "Choose the folder with the labs.json file",
    "server.pick.labs_docs": "Choose the folder with the laboratory study PDFs",
    "server.pick.medications": "Choose the folder with the doctor's prescriptions",
    "server.pick.med_docs": "Choose the folder with the prescription PDFs",
    "server.pick.metrics": "Choose the folder with the health metrics",
    "server.pick.genome": "Choose the folder with the genome data (VCF)",
    "server.pick.default": "Choose the folder with the data",
    "server.pick.macos_only": "The native dialog is available on macOS only — type the path in by "
                              "hand.",
    "server.pick.failed": "could not open the dialog",
    "server.pick.empty_path": "empty path",
    "server.deny.foreign_host": "the request is addressed to a name that is not local",
    "server.deny.cross_site": "cross-site request rejected",
    "server.bad_content_length": "malformed Content-Length",
    "server.body_too_large": "the request body is larger than {bytes} bytes",
    "server.bad_body": "the request body is not valid JSON; nothing was done",
    "server.internal_error": "internal server error; the details are in the console where scholion "
                             "serve is running",
    "server.no_studies_folder": "No folder of studies has been chosen.",
    "server.no_labs_folder": "No folder of studies has been chosen. Press «📁 Folder of studies».",
    "server.context_not_saved": "could not save: {error}",
    "server.update.no_bcftools": "bcftools is not in the application's PATH. Run update_check.sh "
                                 "from a terminal where brew is available.",
    "server.update.not_in_this_delivery": 'Refreshing ClinVar is a step of genome preparation, and this delivery does not carry the preparation toolkit. It runs from the source tree — `scholion doc preparing-the-genome` names the step. Updating the program itself is a different thing: `scholion version`.',
    "server.update.no_shell": 'Refreshing ClinVar runs a shell script, and there is no `bash` on this machine. Everything else works; the refresh has to be run where a shell is.',
    "server.selfcheck_skipped": "(the lab self-check was skipped: {error})",
    "core.sources_unreadable": "profile/sources.json (where your data folders and genome files are recorded) cannot be read: {error}. Nothing was answered from default locations instead — they may hold other files than yours. Fix the file (it is JSON) or move it aside to go back to the defaults.",
    "server.already_running": "Scholion is already running: {url} — opening it in the browser.",
    "server.no_free_port": "Could not take a port in the range {first}–{last}. Close the extra "
                           "application windows and start it again.",
    "server.port_busy": "Port {wanted} is taken — starting on the free port {chosen}.",
    "server.listening": "Scholion: {url}  (Ctrl+C to stop)",
    "server.profile": "Profile: {path}",
    "server.stopped": "Stopped.",
    # --- external command-line tools (scholion tools) ---------------------
    # Appended at the end deliberately: another branch is editing the middle of
    # this file, and a block on its own tail stays a separable change.
    "tools.title": "**External tools**",
    "tools.intro": "The analysis runs on the standard library, and so does reading a variant "
                   "file: with no index it is read once from beginning to end, which answers the "
                   "locus catalogue, the pharmacogenetics on it and `scholion acmg-scan`. "
                   "Separate programs are for the rest — seeking inside a file, building a "
                   "genome from reads, measuring coverage, annotating against the whole of "
                   "ClinVar. Below is what is here and what is not; each set says what it buys.",
    "tools.manager_found": "package manager: {name}",
    "tools.no_manager": "No supported package manager found. This command drives Homebrew "
                        "(brew.sh) and conda/mamba, because both install into your own home "
                        "directory. Install one of them, or install the tools the way your "
                        "system normally does.",
    "tools.sudo_never": "Nothing here asks for administrator rights.",
    "tools.state_missing": "missing: {n}",
    "tools.optional": "  (optional)",
    "tools.system": "part of the system; on macOS it comes with `xcode-select --install`",
    "tools.all_present": "Everything is in place.",
    "tools.will_run": "These commands would install what is missing:",
    "tools.routes_header": "Known ways to install what is missing — whichever manager you end up with:",
    "tools.other_route": "✗ {tool} — no {manager} package for it. Another way: {command}",
    "tools.no_route": "✗ {tool}: no verified install command — this one is installed by hand.",
    "tools.later": "`scholion tools` shows this picture again, `scholion tools --install` "
                   "installs the base set.",
    # Printed instead of the four ✗ after `init --demo`. The demo needs no external
    # program at all, and a list of what is missing, directly under «Have a look»,
    # reads as «installed halfway» to somebody thirty seconds into the product.
    "doc.list_header": "Documents carried inside the package:",
    "doc.list_hint": "  scholion doc <name>          print one\n"
                     "  scholion doc <name> --path   where it is on disk",
    "doc.unknown": "There is no document «{name}» in this build. There are: {known}",
    "tools.see_later": "Nothing else to install for the demo. When you bring a real genome, "
                       "`scholion tools` says which external programs it needs.",
    # A bare `scholion` used to answer with a usage dump of forty-four commands and
    # «error: the following arguments are required: cmd». It is the first thing a
    # curious person types, and it was answered with an error.
    "cli.bare_hint": "Scholion — your medical data, read against itself, on your own machine.\n\n"
                     "  scholion init --demo   lay out a synthetic profile and look around\n"
                     "  scholion overview      the main screen, once you have a profile\n"
                     "  scholion --help        all commands",
    "tools.not_confirmed": "Installation was not confirmed — nothing was run.",
    "tools.offline": "SCHOLION_OFFLINE is set: installing needs the network, so nothing was run.",
    "tools.running": "→ {command}",
    # Counted separately from the sentence: Russian needs three forms and the
    # genitive after «нет», and a sentence built by pasting a bare number into it
    # comes out agreeing with nothing.
    "count.programs.one": "{n} external program",
    "count.programs.few": "{n} external programs",
    "count.programs.many": "{n} external programs",
    "tools.init_intro": "Not on this machine yet: {programs}. Without the full set a VCF can "
                        "be neither read nor indexed:",
    "tools.not_a_tty": "Not asking — this is not an interactive terminal. Run "
                       "`scholion tools --install` when convenient.",
    "tools.ask": "Install them now? [y/N] ",
    "tools.yes_words": "y,yes",
    "tools.declined": "Skipped. `scholion tools --install` does it later; nothing else changes.",
    "tools.installed_ok": "✓ installed: {tools}",
    "tools.install_failed": "✗ still missing: {tools}",
    "genome.refused_head.unnamed": 'there is no answer at this position, and the sentence below says why.',
    "genome.refused_head.not_on_chip": 'this position is not on the chip.',
    "genome.refused_head.no_call": 'the chip has a probe here and it did not call.',
    "genome.refused_head.array_unreadable": "The array file is present but could not be read. No genome assessment is available from it.",
    "genome.refused_head.no_coordinates_for_assembly": 'the catalogue has no coordinate for this locus in the build of your file.',
    "genome.refused_head.no_call_in_vcf": 'the position was read and no genotype was determined.',
    "genome.refused_head.malformed_genotype": 'the genotype field at this position could not be parsed.',
    "genome.refused_head.not_in_this_callset": 'a variant of this kind cannot appear in this file at all.',
    "genome.refused_head.called": 'the reader returned a row and no genotype with it.',
    "genome.refused_head.called_array": 'the chip called here, and the value did not reach this line.',
    "genome.refused_head.called_array_ambiguous": 'the chip called here on a strand-ambiguous locus.',
    "genome.refused_head.confirmed_ref": 'the position was read and matched the reference.',
    "genome.refused_head.assumed_ref": 'there is no row at this position.',
    "genome.refused_head.reported": 'this value came from a report rather than from the file.',
    "genome.refused_head.curated": 'this entry is curated, not read from your data.',
    "genome.refused_head.unrecognised_format": 'there is a file here in a shape nothing recognised.',
    "genome.refused_head.no_array": 'there is no array file either.',
    "genome.refused_head.plain": 'the genome file is there, uncompressed, and cannot be seeked into.',
    "genome.refused_head.gzip_not_bgzip": 'the genome file is compressed with ordinary gzip, which no index can seek into.',
    "genome.refused_head.not_identified": 'the input could not be identified.',
    "genome.refused_head.offline": 'this needed the network and there is none.',
    "genome.refused_head.unreachable": 'the source could not be reached.',
    "genome.no_call_in_vcf": 'the caller reached this position and could not decide: the genotype field is `./.`. That is a no-call — not the reference, and not a variant.',
    "genome.malformed_genotype": 'the genotype field reads «{value}», which is not a genotype this reader understands. Nothing is assumed from it.',
    'genome.refused_head.other_variant_at_position': 'a different variant stands on this coordinate, and the row is not about this locus.',
    'genome.other_variant_at_position': "the file has a row at this position, and it is about another variant: this locus is written {expected}, the file carries {found}. A genotype read out of that row would belong to somebody else's variant under this locus's name, so nothing is read. What closes it: a call set normalised the same way, or the row for this locus itself.",
    'genome.refused_head.reference_mismatch': 'the reference base at this coordinate is not the one this locus is written with.',
    'genome.reference_mismatch': "this locus is written with the reference base {expected}; the row found at its coordinate carries {found}. That is a property of the file, not of the person — another build, or another normalisation — and a genotype read across it would be a guess. Nothing is read. What closes it: a file whose build is declared, or the same variants normalised to the catalogue's reference.",
    'genome.refused_head.indel_not_read': 'no verified genotype is available for this insertion, deletion or repeat representation.',
    'genome.refused.indel_not_read': "The coordinate is known ({where}) and so is the event: a {event}. A VCF writes such an event one base upstream, anchored on the base before it, as a pair of alleles of different length — and a reader that fetches this coordinate and compares one base a side finds the wrong row there, or none, and would call the nothing «reference». Nothing is read and no reference is assumed. What answers it: the row itself — `bcftools view -H -r {region} <file>` shows what the caller wrote across these two bases — or a ClinVar-annotated scan (`scholion clinvar`), which reads the event as the caller wrote it when the position is annotated.",
    'genome.event.deletion': 'deletion',
    'genome.event.duplication': 'duplication',
    'genome.event.insertion': 'insertion',
    'genome.event.delins': 'deletion-insertion',
    'genome.event.indel': 'change of length (the alleles differ in length)',
    'genome.event.multi_base': 'multi-base change',
    "genome.not_in_this_callset": 'this file is a call set split by variant type, and a variant of this kind is not in it. An absent row here does not mean the reference: it means the file was never able to carry the answer.',
    "genome.imputed_call": 'this genotype is IMPUTED — inferred from a reference panel, not observed in your sample. The file marks it so in its FILTER column.',
    "genome.filtered_call": 'the caller flagged this row: FILTER={value}. It passed no quality gate, and is shown rather than hidden.',
    "genome.imputed_short": 'imputed, not observed',
    "genome.filtered_short": 'flagged {value} by the caller',
    "genome.called_array": 'called from the array',
    "genome_status.array_connected": '**A genotyping array is connected** — {vendor}, {markers} positions.',
    "genome_status.array_ceiling": 'It is not a genome: a chip carries a probe for chosen positions and reads nothing between them, so a locus with no probe was never interrogated rather than found to be reference.',
    "genome_status.callset_whole_genome": 'Breadth: {per_mb} observed variants per megabase in three intergenic windows — consistent with whole-genome sequencing.',
    'genome_status.callset_exome': 'Breadth: {per_mb} observed variants per megabase in three intergenic windows and {coding_per_mb} per megabase in three gene-dense ones — the shape of an EXOME. The coding part of the genome was sequenced; the rest of it was not read at all, and an absent row outside a gene is not evidence of the reference.',
    'limits.scope.input_exome': 'Input: an exome — the coding part of the genome, sequenced; everything between genes unread. Known pathogenic variants in coding sequence are answerable here. What is not: deep intronic and regulatory variants, copy-number and structural changes, and any question that needs genome-wide data. Which genes were actually covered is a property of the assay, not of this file — the manifest is what closes it.',
    'narrow.path_closed_exome': "This path is closed for an exome. A polygenic score's weights and its reference distribution are built on genome-wide data; summed over the coding two per cent of the genome the result is not a low percentile, it is a number with no distribution behind it. What closes it: a whole-genome call set.",
    'narrow.exome_boundary': "Read from an exome: the coding sequence was looked at, the rest of the genome was not. A silence here is about coding variants only — deep intronic and regulatory changes, and copy-number or structural variants, are outside what this file can carry. Which genes the assay actually covered is not measured here; the assay's manifest is what would establish it.",
    "genome_status.callset_panel": 'Breadth: {per_mb} observed variants per megabase — far below whole-genome sequencing. This is a genotyping panel distributed as a VCF, and questions that need genome-wide data are not answered from it.',
    "genome_status.callset_sparse": 'Breadth: {per_mb} observed variants per megabase — a screen, not a genome. Most of the genome carries no row here, and an absent row is not evidence of the reference.',
    "genome_status.callset_imputed_panel": '{share} % of the rows in this file are IMPUTED — inferred from a reference panel rather than observed. Only {per_mb} observed variants per megabase remain. Imputation is a model, and a model is not a measurement.',
    "genome_status.callset_partial_callset_indels": 'This file holds INDELS ONLY — not one substitution in the first twenty thousand rows. Every SNV of the catalogue is unreadable from it, and an absent row at an SNV means the file cannot carry the answer, not that you match the reference.',
    "genome_status.callset_partial_callset_snvs": 'This file holds SUBSTITUTIONS ONLY — not one indel in the first twenty thousand rows. Insertions and deletions are unreadable from it.',
    "genome_status.foreign_vcf_compressed": '  · {path} — a VCF, in a container the readers cannot seek into (its name says nothing about it; the bytes do). Recompress and index it: `gunzip -c {path} | bgzip -c > genome.vcf.gz && tabix -p vcf genome.vcf.gz` (use `bunzip2 -c` for a bzip2 file).',
    "genome_status.foreign_vcf_spreadsheet": '  · {path} — a VCF that was opened in a spreadsheet and saved back: its header lines are quoted and its columns are no longer tab-separated. Re-export the original from the provider rather than repairing this copy.',
    "genome_status.foreign_genotype_table": '  · {path} — a genotype table (one row per position, no VCF header). It is readable data and this build does not read it yet; the format is named here rather than reported as «no genome».',
    "genome_status.foreign_variant_table": '  · {path} — a tabular variant export from a provider, not a VCF. It is readable data and this build does not read it yet.',
    "genome_status.foreign_cg_var_table": "  · {path} — a Complete Genomics `var` table. The vendor's own converter turns it into a VCF: `cgatools mkvcf --beta --reference <ref.crr> --variant-file {path}`.",
    "limits.scope.input_panel": 'Input: a genotyping panel distributed as a VCF — {per_mb} observed variants per megabase, which is a fraction of what sequencing yields. Chosen positions are answered; the genome between them was not read.',
    "limits.scope.input_sparse": 'Input: a sparse call set — {per_mb} observed variants per megabase. This is a screen, not a genome: most positions carry no row, and an absent row is not evidence of the reference.',
    "limits.scope.input_imputed_panel": "Input: a call set that is {share} % IMPUTED — genotypes inferred from a reference panel rather than observed in your sample. Only {per_mb} observed variants per megabase remain. A percentile or a screen built on this rests on a model, and the model's errors are not visible in its output.",
    "limits.scope.input_partial_callset_indels": 'Input: a call set that holds INDELS ONLY. Every single-base substitution in the catalogue is unreadable from this file — not absent from you, unreadable. Ask the provider for the substitution half of the call set.',
    "limits.scope.input_partial_callset_snvs": 'Input: a call set that holds SUBSTITUTIONS ONLY. Insertions and deletions are unreadable from this file.',
    "limits.scope.input_unmeasured": 'Input: a genomic file whose breadth could not be measured. Nothing below assumes it covers the whole genome, because that has not been established.',
    "genome.refused_head.called_strand_ambiguous": "the chip called here, on a locus whose two alleles are each other's complement.",
    "genome.called_array_ambiguous": 'called from the array — strand-ambiguous',
    "ingest_labs.date_not_the_draw": 'the form does not print a draw date; it was filed under {date}, which is the date the tests were ordered — a day or two earlier at most, and named here because the form does not claim it as the draw',
    "tabular.assumed_ref": 'the call set has no row at this position — either the reference, or nothing was read there. The file cannot tell those apart.',
    "tabular.not_in_file": 'this position is not in the file at all — it was never carried, so nothing about it has been ruled in or out.',
    "tabular.no_call": 'the file has a row here and no genotype in it.',
    "tabular.called_container_vcf": 'read from a VCF that arrived compressed in a container — one pass over the whole file, no index needed for a catalogue this size.',
    "tabular.called_genotype_table": 'read from a table of chosen positions, not from a genome: a locus with no row here was never interrogated.',
    "genome.refused_head.not_in_file": 'this position is not in that file at all.',
    "genome.refused_head.assumed_ref_tabular": 'there is no row at this position in that call set.',
    "genome.refused_head.no_tabular": 'no readable table or container was found either.',
    "genome.refused_head.called_table": 'the table called here, and the value did not reach this line.',
    "genome.refused_head.container_vcf": 'the container holds a VCF and it could not be read.',
    "genome.refused_head.genotype_table": 'the genotype table could not be read.',
    "genome.refused_head.unreadable": 'the file is there and could not be read.',
    "genome.refused_head.no_tabular_source": 'there is no readable table or container here.',
    "genome.called_table": 'read from a table of chosen positions',
    "genome_status.tabular_container": '**A VCF is connected, and it arrived in a container** — read by one pass over the whole file rather than by seeking, because it cannot be indexed as it stands. {variants} variants, {per_mb} per megabase.',
    "genome_status.tabular_table": "**A genotype table is connected** — {rows} rows of chosen positions, {present} of the catalogue's loci among them.",
    "genome_status.tabular_ceiling": 'It is not a genome: a table carries the positions somebody chose to type and nothing between them, so a locus with no row was never interrogated rather than found to be reference.',
    "limits.scope.input_tabular_container": 'Input: a call set that arrived in a container and is read by one pass, not by seeking — {variants} variants, {per_mb} per megabase. What that breadth supports is the same question as for any other call set, and it is measured above rather than assumed.',
    "limits.scope.input_genotype_table": 'Input: a table of chosen positions — {rows} rows. It is not a genome: positions nobody typed were not read, and an absent row is not evidence of the reference.',
    "narrow.path_closed_genotype_table": 'This path is closed for a genotype table. The file carries {rows} positions somebody chose to type and nothing between them, so «nothing found» would mean only that those positions were negative. The predictive value of a chosen-position panel for rare pathogenic variants is low (BMJ 2021: 4.2 % for BRCA1/2; Moscarello 2019: 40 % of submitted variants false), and it does not improve by arriving in a different file format. It stays closed until a frequency floor and an input-quality label exist.',
    "narrow.path_closed_panel": 'This path is closed for a genotyping panel. Measured on this file: {per_mb} observed variants per megabase, where whole-genome sequencing yields fifteen hundred or more. A chip does not stop being a chip by arriving as a VCF, and «nothing found» here would mean only that the chosen positions were negative (BMJ 2021: 4.2 % predictive value for BRCA1/2; Moscarello 2019: 40 % of submitted variants false). It stays closed until a frequency floor and an input-quality label exist.',
    "narrow.path_closed_sparse": 'This path is closed for a sparse call set. Measured on this file: {per_mb} observed variants per megabase — a screen, not a genome. Most of the genome carries no row at all here, so «nothing found» would be a statement about the file and not about you.',
    "narrow.path_closed_imputed_panel": "This path is closed for an imputed call set. {share} % of the rows in this file were inferred from a reference panel rather than observed in your sample, leaving {per_mb} observed variants per megabase. A finding read out of a model's output is the model's finding, not a measurement of you.",
    "narrow.path_closed_partial_callset_indels": 'This path is closed for a call set that holds indels only. Every single-base substitution is unreadable from this file — not absent from you, unreadable — so a screen run over it would report the absence of variants it could never have seen. Ask the provider for the substitution half of the call set.',
    "narrow.path_closed_partial_callset_snvs": 'This path is closed for a call set that holds substitutions only. Insertions and deletions are unreadable from this file, so a screen run over it would report the absence of variants it could never have seen.',
    "narrow.path_closed_unmeasured": "Genome-wide assessments are unavailable because the breadth of this input has not been established. An unread position is not a negative result.",
    # ---- a target the clinician set (task 170) ----
    "store.target_need_marker": 'a marker is required',
    "store.target_needs_set_by": 'a target needs its author (--set-by): a figure with nobody behind it would read back later as the product\'s own, and the product sets no targets. Nothing was written.',
    "store.target_needs_set_on": 'a target needs the day it was set (--set-on YYYY-MM-DD), and «{value}» is not one: a treatment frame without a date cannot be told from last year\'s. Nothing was written.',
    "store.target_needs_bound": 'a target needs a figure: --low and/or --high for a range, or --value for a single number. Nothing was written.',
    "store.target_low_above_high": 'the lower bound {low} is above the upper bound {high}; nothing was written.',
    "store.target_marker_unknown": 'no marker «{marker}» is known, so the target would stand beside no series — nothing was written. Did you mean: {did_you_mean}.',
    "store.target_unit_required": "A target needs a unit. Accepted units for {marker}: {accepted}.",
    "store.targets_what": 'Targets a treating clinician set, entered from their word with who and when. PERSONAL. Never derived, never a flag.',
    "store.no_targets_file": 'no target has been recorded yet',
    "store.target_none_for": 'no target is recorded for «{marker}»',
    "target.spec_range": '{low}–{high}',
    "target.spec_max": '≤{high}',
    "target.spec_min": '≥{low}',
    "target.spec_value": '{value}',
    "target.beside": 'target {spec}, set by {set_by} on {set_on}',
    "target.side_above": 'above',
    "target.side_below": 'below',
    "target.discuss": 'in the corridor, yet {side} the target {spec} set by {set_by} on {set_on} — worth discussing at the next visit?',
    "target.outside_and_flagged": '{side} the target, and the corridor already flags it',
    "target.within": 'within the target',
    "target.list_none": 'No target set by a clinician is recorded. One is entered, never derived: `scholion target set <marker> --low … --high … --unit … --set-by "…" --set-on YYYY-MM-DD`.',
    "target.list_title": '**Targets set by a clinician:** {targets}',
    "target.list_line": '{name}: target {spec} — set by {set_by} on {set_on}',
    "target.now": 'now {value} ({date})',
    "target.now_none": 'no measurement of this marker yet',
    "target.frame_note": 'A target is the frame of a treatment, entered from the clinician\'s word and never derived here. Standing outside it is not a deficit and raises no flag — it is a question to bring to the appointment.',
    "count.targets.one": '{n} target',
    "count.targets.few": '{n} targets',
    "count.targets.many": '{n} targets',
    "web.target.h": 'Targets set by a clinician',
    "web.target.form_h": 'Record a target your clinician set',
    "web.target.add_toggle": 'Clinician\'s target',
    "web.target.marker": 'Marker',
    "web.target.low": 'from',
    "web.target.high": 'to',
    "web.target.value": 'or a single figure',
    "web.target.unit": 'Unit',
    "web.target.set_by": 'Set by',
    "web.target.set_on": 'Set on',
    "web.target.note": 'Note',
    "web.target.save": 'Save target',
    "web.target.remove": 'Remove',
    "web.target.fill_required": 'A marker, a figure, who set it and when are required',
    "web.target.saved": 'target recorded ✓',
    "web.target.removed": 'target removed',
    "web.target.none": 'No target set by a clinician is recorded. It is entered from their word — the product proposes none.',
    "web.target.beside": 'target {spec}',
    "web.target.provenance": 'set by {set_by} on {set_on}',
    "web.target.now": 'now {value} ({date})',
    "web.target.now_none": 'no measurement yet',
    "web.target.within": 'within the target',
    "web.target.side_above": 'above',
    "web.target.side_below": 'below',
    "web.target.discuss": 'in the corridor, yet {side} the target — worth discussing at the next visit?',
    "web.target.outside_and_flagged": '{side} the target, and the corridor already flags it',
    "web.target.discuss_h": 'Inside the corridor, outside a clinician\'s target',
    "web.target.discuss_none": 'Every recorded target is met, or has no measurement to compare against yet.',
    "web.target.lg_corridor": 'corridor',
    "web.target.lg_target": 'target',
    "web.target.frame_note": 'A target is the frame of a treatment, entered from the clinician\'s word and never derived here. Standing outside it is not a deficit and raises no flag — it is a question to bring to the appointment.',
    "store.date_source_unknown": '«{value}» is not a source a date can come from. Accepted: {accepted}. A value nobody declared would be rendered as if it meant something.',
    "labs.date_source_ordered": '· date of the ORDER, not of the draw',
    "labs.date_source_filename": '· date from the FILE NAME, not from the form',
    "near.moved_approximate_date": '⚠ and at least one point of this series ({dates}) is dated by something other than the form — the order date, or the name of the file. A move measured between two days, one of which the form never printed, is a move of uncertain size.',
    "limits.date_unrecorded_what": 'For {n} laboratory points it is not recorded where their date came from.',
    "limits.date_unrecorded_why": 'They were stored before the product began writing that down. They are not claimed to be dated by the draw and they are not suspected of anything either — the record simply does not say, and «probably the form» is the assumption this layer exists to refuse.',
    "limits.date_unrecorded_closes": 'nothing to run. Points added from now on carry their source, and re-ingesting a folder of forms rewrites the ones that came from it.',
    # ── Task 195: the page's grammar — heads, facts, tables, statuses ──
    "web.status.critical": "out of range",
    "web.status.warning": "attention",
    "web.status.good": "in range",
    "web.status.nodata": "no data",
    "web.common.go_tab": "Open {tab}",
    "web.common.show_more": "Click to show the whole text",
    "web.table.marker": "Marker",
    "web.table.value": "Now",
    "web.table.ref": "Range",
    "web.table.date": "Date",
    "web.source.line_h": "Sources",
    "web.header.local_badge_short": "local",
    "web.header.menu": "Guide, assistant, version",
    "web.tab.medicines": "Treatment",
    "count.genes_unread.one": "{n} target gene not read from the genome",
    "count.genes_unread.few": "{n} target genes not read from the genome",
    "count.genes_unread.many": "{n} target genes not read from the genome",
    "web.page.overview.q": 'Your health today: changes over time and systems worth attention.',
    "web.page.radar.q": "Every body system before a visit to the doctor: what is out of range, what acts on it, what to ask.",
    "web.page.labs.q": "Your laboratory results: what is out of range now, and how each value has moved.",
    "web.page.genome.q": "What your genome file can answer, and what was found in it.",
    "web.page.medicines.q": "What you take now, what was stopped, and how a new drug fits your genome, labs and list.",
    "web.page.lifestyle.q": "How your body, activity and recovery are moving, and what to do next.",
    "web.page.assistant.q": "The app works without a language model. This page says what a model adds and how to connect one.",
    "web.overview.fact_index": "health index",
    "web.overview.fact_abnormal": "out of range, of all markers",
    "web.overview.fact_systems": "systems needing attention",
    "web.overview.fact_tests": "test proposals",
    "web.overview.more_in_labs": "The rest are on the Labs tab: {n}",
    "web.labs.fact_abnormal": "out of range, of all",
    "web.labs.fact_within": "in range",
    "web.labs.fact_latest": "latest result",
    "web.labs.out_h": "Out of range",
    "web.labs.none_out": "No marker is out of range.",
    "web.second.fact_index_since": "health index; on {date} it was {score}",
    "web.second.fact_questions": "questions for the doctor",
    "web.second.since": "was {score} ({date})",
    "web.second.verdict_out": "Out of range: {out}. Measured: {measured}/{total}.",
    "web.second.verdict_in": "Everything measured is in range. Measured: {measured}/{total}.",
    "web.second.verdict_nodata": "No measurements for this system yet.",
    "web.second.gen_h": "panel: {positions}; read: {read}; named allele observed: {found}",
    "web.second.gen_absent": "Not carried, position read: {genes}",
    "web.second.gen_unread": "Not read: {genes}",
    "web.second.gen_list": "The system's gene list: read {read}/{total}; findings: {findings}",
    "web.second.more": "More: every position of the panel, the scores, the notes",
    "web.second.how_to_read": "How to read a block",
    "web.system.for_patient": "For the patient",
    "web.system.for_clinician": "For the clinician",
    "web.system.fact_score": "system score",
    "web.system.fact_measured": "markers measured",
    "web.system.fact_found": "positions with the named allele",
    "web.system.genetics_detail": "The gene list, every position and the scores",
    "web.system.genetic_summary": "Genetic panel summary",
    "web.system.next_h": "Next steps",
    "web.panel.fact_positions": "positions of the panel",
    "web.panel.fact_genes": "genes",
    "web.panel.fact_studies": "positions with a study",
    "web.panel.fact_signed": "signed by a clinician",
    "web.genome.fact_actionable": 'variant records in the main ClinVar categories',
    "web.genome.fact_prs_high": "scores well above average",
    "web.genome.fact_long": "genes in longevity literature catalogue",
    "web.genome.set_aside_h": "Files set aside",
    "web.meds.fact_current": "taken now",
    "web.meds.fact_stopped": "stopped or paused",
    "web.meds.current_h": "Taken now",
    "web.meds.past_h": "Stopped and paused",
    "web.meds.status.stopped": "stopped",
    "web.meds.status.paused": "paused",
    "web.meds.status.not_in_scheme": "not in the scheme",
    "web.meds.status.course": "course",
    "web.meds.status.active": "taken",
    "web.meds.status.finished": "finished",
    "web.drug.names_h": "How a drug name is found",
    "web.life.no_workouts": "No workouts in the export.",
    "web.assistant.how_checked": "How this is checked",
    "web.assistant.no_curated": "No texts written by the assistant yet.",
    "web.guide.tour_medicines": "What you take now and what was stopped, and a new drug checked against your genome, labs and list.",
    "clinvar.sig.pathogenic": "Pathogenic",
    "clinvar.sig.likely_pathogenic": "Likely pathogenic",
    "clinvar.sig.uncertain_significance": "Uncertain significance",
    "clinvar.sig.likely_benign": "Likely benign",
    "clinvar.sig.benign": "Benign",
    "clinvar.sig.conflicting_classifications_of_pathogenicity": "Conflicting classifications",
    "clinvar.sig.conflicting_interpretations_of_pathogenicity": "Conflicting interpretations",
    "clinvar.sig.drug_response": "Drug response",
    "clinvar.sig.risk_factor": "Risk factor",
    "clinvar.sig.protective": "Protective",
    "clinvar.sig.association": "Association",
    "clinvar.sig.affects": "Affects",
    "clinvar.sig.other": "Other",
    "clinvar.sig.not_provided": "Not provided",
    "clinvar.sig.confers_sensitivity": "Confers sensitivity",
    "clinvar.sig.likely_risk_allele": "Likely risk allele",
    "clinvar.sig.established_risk_allele": "Established risk allele",
    "clinvar.sig.uncertain_risk_allele": "Uncertain risk allele",
    "clinvar.sig.low_penetrance": "Low penetrance",
    # ── 0.5.2: rings loading, the menu's update entries, ClinVar drug responses in words ──
    "web.body.rings_loading": "genetic rings are loading",
    "web.menu.check_update": "Check for an update",
    "web.menu.recompute": "Recompute after an update",
    "web.caution.badge": "red flag",
    "web.caution.action": "What to do:",
    "web.caution.basis": "{drug} · {gene} {rsid}: {genotype} · evidence level {level}",
    "web.caution.source": "Source: {source}",
    "web.rx.more_genes": "Other genes the source links to this drug",
    "web.rx.context_h": "Genes of the system the drug acts on",
    "web.second.quiet_h": "Other systems and panels",
    "web.second.pgx_fold": "Drugs your genotype would bear on, if prescribed",
    "web.menu.theme": "Theme: {theme}",
    "web.theme.system": "as the system",
    "web.theme.light": "light",
    "web.theme.dark": "dark",
    "web.menu.checking": "Asking the registry…",
    "clinvar.response": "{drug}: response to the drug — {kind}",
    "clinvar.response_kind.efficacy": "efficacy",
    "clinvar.response_kind.dosage": "dosage",
    "clinvar.response_kind.metabolism": "metabolism",
    "clinvar.response_kind.pk": "pharmacokinetics",
    "clinvar.response_kind.toxicity": "toxicity",
    "clinvar.response_kind.other": "other",
    "phenotype.label.NM": "normal metaboliser",
    "phenotype.label.IM": "intermediate metaboliser",
    "phenotype.label.PM": "poor metaboliser",
    "phenotype.label.RM": "rapid metaboliser",
    "phenotype.label.UM": "ultrarapid metaboliser",
    "phenotype.function.normal": "normal function",
    "phenotype.function.decreased": "decreased function",
    "phenotype.function.poor": "poor function",
    "phenotype.function.increased": "increased function",
    "phenotype.qualifier.likely": "likely {label}",
    "phenotype.qualifier.possible": "possibly {label}",
    # ── 0.5.2: the version and the update, for a person and inside an assistant's session ──
    "tool.sch_version.description": "WHICH BUILD IS ANSWERING, and whether a newer one is out. Call it at the start of a session. Says the version the person's data was last used with and what the releases in between ask to recompute, then whether the package registry has a newer build (asked at most once a day, never offline) and how it installs in this environment. Writes nothing. If a newer build is out, tell the person and ask before calling sch_update.",
    "tool.sch_update.description": "INSTALLS the newer Scholion build into this environment (pip, pipx or uv, as it was installed). Call it only after the person said yes in this conversation, with confirm=true; without it nothing is installed and the answer says what would run. A source checkout is not installed into: it is told to pull. After an install the assistant has to be restarted to use the new build.",
    "tool.sch_update.param.confirm": "true only after the person explicitly agreed, in this conversation, to install the update",
    "tool.sch_recompute.description": "WHAT THIS BUILD ASKS THE PERSON'S DATA TO RECOMPUTE — and, with their yes, the recompute itself. Without confirm it only reads: the steps every release since the data's version asks for, plus what the genome files themselves lack, each with the reason it can or cannot run. With confirm=true it starts the ready steps in the background; call it that way only after a yes in this conversation. Calling it again without confirm shows how far it is. Under a host that starts a fresh process for every call (the Ouroboros Hub) it only plans and says so.",
    "tool.sch_recompute.param.confirm": "true only after the person explicitly agreed, in this conversation, to start the recompute",
    "tool.sch_medications.description": "THE CURRENT REGIMEN, as the profile holds it: every prescription on file with its dose, and which of them this build can answer about pharmacogenetically. Read it before saying what the person takes, and whenever sch_check_prescription or sch_second_opinion has compared a drug against «the current prescriptions» — those name the entries they found something about, never the whole list. Do not ask the person to recite the list in its place: a recalled regimen is indistinguishable from a read one. Writes nothing.",
    "tool.sch_genome_status.description": "THE STATE OF THE GENOME FILE: whether a variant file is connected, in which build and how that was established, whether it is indexed, which questions this input opens and which it refuses, and the target genes with no data. Call it before any statement that depends on the file; when the build is not established, ask the person instead of assuming one. What it refuses is said about the FILE, never about the person. Writes nothing.",
    "tool.sch_selfcheck.description": "THE INTEGRITY CHECK OF THE LABORATORY ARCHIVE: reads every form in the folder against the profile and says how many forms could not be read, how many values stand on a form and are absent from the profile, and how many disagree. Run it before any NEGATIVE statement about laboratory results — «not found in the profile» is not «never tested», and an unreadable form is unreadable, not missing. It re-reads the forms, so a large archive takes a while; it rebuilds the record of which form each point came from and changes no laboratory value.",
    "tool.sch_selfcheck.param.full": "true prints the whole audit instead of the banner: which values stand on a form and are absent from the profile, which disagree, which forms could not be read",
    "tool.sch_genome_status.param.updates": "true prints what the last check against a fresh ClinVar changed for this person — findings that appeared, left or were reclassified — instead of the state of the file",
    "tool.sch_analyze_labs.param.catalogue": "true prints the catalogue of markers — key, unit and range of each — instead of the reading; the keys are what `markers` takes",
    "tool.sch_rules.param.levels": "true prints what each evidence level A–E means and which of them permit a conclusion, instead of the rules",
    "tool.sch_overview.param.snapshot": "true prints the bare snapshot instead of the screen: whose profile this is, the marker keys and the pharmacogenes it holds, the target genes with no data",
    "rules.through_this_door": "**Through this door.** The rules above name commands. A model that holds tools and no shell runs them as these calls:",
    "tool.sch_capabilities.description": "WHAT THIS BUILD CAN DO, AND THROUGH WHICH DOOR: every command with what it does, whether it reads or changes something, and the tool that answers to it here — or, where none does, why not and what reaches the same thing. Call it when the person asks for something no tool in this list covers, so that the answer is «this exists, on the command line» and not a guess. Writes nothing.",
    "upgrade.session_note_host": "— Scholion {latest} is out; this skill runs {installed}. Its host ({host}) installs and updates it, so do not call sch_update: tell the person that the host's catalogue brings the newer build.",
    "update.how.host": "This skill is installed and updated by its host ({host}), not by Scholion: it runs in the host's interpreter, and installing from here would change the host's Python rather than the skill's own environment. The host's catalogue brings the newer build.",
    "upgrade.session_note": "— Scholion {latest} is out; this session runs {installed}. Tell the person, and install it only if they say yes: sch_update with confirm=true, or `scholion update --yes`.",
    "update.newer": "A newer Scholion is out: {latest} (this build is {installed}).",
    "update.current": "This is the newest Scholion: {installed}.",
    "update.cached": "(checked within the last day — the registry is asked at most once a day)",
    "update.how.install": "To install it here, once the person says yes: `scholion update --yes`, which runs `{command}`.",
    "update.how.tree": "This copy runs from an unpacked source archive, not from an installation or a git checkout. `pip install --upgrade` would update a different copy and leave this one as it is, so nothing is installed from here. To update it, download the newer release from https://github.com/CrossRead/scholion/releases and unpack it in its place, or clone the repository and update it with `git pull`.",
    "update.how.source": "This is a source checkout; it is updated from its repository: `{command}`.",
    "update.installed": "Installed Scholion {after} (was {before}). Restart the assistant, or `scholion serve`, to use it; if a copy of the skill is in use, run `scholion skill --install`.",
    "update.already_current": "Nothing newer to install: {installed} is current.",
    "update.not_confirmed": "Nothing installed: an update runs only after the person says yes. It would run `{command}`.",
    "update.failed": "The install did not finish (exit code {code}). The command was `{command}`; its last lines:",
    "web.menu.install": "Install the update",
    "web.menu.install_confirm": "Install Scholion {latest} into this environment? Scholion has to be restarted afterwards.",
    "web.menu.installing": "Installing…",
    "container.lifecycle_refused": "Container operation refused: {reason}",
    "container.lifecycle_pending": "Container {id} has an incomplete erasure. Recover it locally before use; no data will be read.",
    "lifecycle.unreadable": "Cannot read or validate {path}.",
    "lifecycle.absolute": "An absolute storage path is required: {path}.",
    "lifecycle.symlink": "A symbolic link makes ownership ambiguous: {path}.",
    "lifecycle.unavailable": "A declared source is unavailable: {path}.",
    "lifecycle.ownership": "Exclusive ownership is not established for {path}. Review storage and its .scholion-owner.json declaration before exporting or erasing.",
    "lifecycle.overlap": "Storage paths overlap: {path} and {other}.",
    "lifecycle.shared": "Another container references this storage: {path}.",
    "lifecycle.special": "Not an exclusively owned regular file (link or special file): {path}.",
    "lifecycle.environment": "Explicit data or genome environment overrides are active. Clear them before operating on a registered container.",
    "lifecycle.destination": "Choose a new archive file in an existing folder outside every container and source; existing files are never replaced.",
    "lifecycle.changed": "The inventory changed. Nothing further will be written; inspect a fresh plan.",
    "lifecycle.active": "The active container cannot be erased. Select another container first.",
    "lifecycle.confirm": "Confirm the exact ID and the digest of a fresh erasure preview.",
    "lifecycle.busy": "A container operation or recomputation is already running. Wait for it to finish. A stale lock requires local review, not automatic takeover.",
    "lifecycle.erase_warning": "Erasure includes raw originals, external owned storage and caches. Keep any legally required originals separately before confirming. This cannot be undone by Scholion.",
    "lifecycle.not_secure_erase": "Files were removed. This is not forensic secure erasure: operating-system snapshots, backups and exported copies are outside this operation.",
    "lifecycle.partial": "Erasure did not complete ({error}). The returned inventory lists removals; local recovery is required. Do not treat this as successful erasure.",
    "lifecycle.io_error": "The operation failed ({error}); inspect the local destination and journal before retrying.",
    "lifecycle.patient_required": "Supply the registered container explicitly with --patient ID.",
    "panel.author_note": "Panel author's explanation · level {level}",
    "acmg_scan.source_changed": "The source changed during the scan. No new table was saved. Re-run acmg-scan with a stable input.",
    "genome.acmg_table_unverified": "The saved ACMG table cannot answer about the current genome: {reason}. Re-run scholion acmg-scan after confirming the input file and sample. This is not a negative result.",
    "genome.acmg_stale.metadata_unverified": "provenance is missing, invalid or predates the input-identity check",
    "genome.acmg_stale.source_unavailable": "the source VCF is unavailable or unreadable",
    "genome.acmg_stale.source_changed": "the input file or its identity has changed",
    "genome.acmg_stale.table_changed": "the table or its provenance changed",
    "genome.acmg_stale.sample_changed": "the selected sample does not match the scan",
    "panel.author_list": "Full panel author's list, including pending and refused positions",
    "panel.intake.title": "Genotype reading list",
    "panel.intake.reference": "Reference book",
    "panel.intake.counts": "{total} positions · {read} have a sourced value. Expand a row for its provenance and limitations.",
    "panel.intake.level": "Level {level}",
    "panel.intake.recorded": "Recorded in profile",
    "panel.intake.called": "Read from local file",
    "panel.intake.unread": "No confirmed value",
    "panel.patient_readings": "Read this person's positions",
    "panel.patient_readings_note": "All positions in the author's list, with local calls or sourced values recorded in this profile. Recorded values are labelled separately from current file calls. This is a reading list, not a list of findings: a genotype does not change the evidence level or the intake decision. For conclusions and hypothesis passports, open the relevant system card. Unresolved positions are not sent to a remote service.",
    "panel.reading.recorded": "Recorded genotype {genotype}, source: {source}. Not verified against the current genome file.",
    "panel.value_only": "No variant effect is established (level E); gene biology is separate.",
    "panel.reading.position_not_resolved": "The position is not resolved locally; no genotype was inferred.",
    "panel.reading.indel_unsupported": "This build does not read insertions or deletions.",
    "panel.reading.input_unavailable": "The current genome input is unavailable or was refused; not a negative result.",
    "panel.reading.not_positively_read": "No positive local call: absent, assumed or uncertain is not a reference genotype.",
    "panel.reading.quality": "Reading qualifications",
    "panel.intake.in_catalogue": "In the catalogue",
    "panel.intake.waiting": "Pending — no conclusion",
    "panel.intake.refused": "Refused — no conclusion",
    "panel.intake.task": "Tracking task {task}",
    "panel.author_translation": "English translation of the Russian original",
    "panel.author_opinion": "Author's opinion, not a Scholion conclusion or an individual treatment recommendation. It does not change the evidence level.",
    "web.lifecycle.manage": "Export / erase",
    "web.lifecycle.destination": "New local archive (absolute path)",
    "web.lifecycle.export": "Export container",
    "web.lifecycle.preview": "Inspect erasure plan",
    "web.lifecycle.warning": "Original files are included",
    "web.lifecycle.confirm": "Type the exact ID after inspecting the plan",
    "web.lifecycle.close": "Close",
    "web.lifecycle.erase": "Erase confirmed container",
    "reference.level": 'Scholion confidence in the variant evidence: {level}',
    "reference.gene": 'Gene function: {text}',
    "reference.variant": 'Variant / possible influence: {text}',
    "reference.gene_source": 'Gene-function source: {source}',
    "reference.variant_source": 'Variant-context source: {source}',
    "reference.notice": 'Reference knowledge describes a gene or the literature, not a measured effect in this person. Personal conclusions remain subject to separate clinical checks.',
    "reference.gene_set": "The study lists a set of {count} genes; their functions are described separately.",
    "reference.gene_set_variant": "A study gene list does not establish which gene mediates each variant association.",
    "reference.resolved_gene": "Function described for the resolved gene: {gene}.",
    "reference.gene_unknown": 'Gene function has not been curated.',
    "reference.variant_unknown": 'A specific mechanism or influence of this variant has not been curated. Gene function alone cannot establish it.',
    "reference.analytics": 'Scholion analytical checks',
    'reference.gene_level': 'Scholion A–E confidence applies to a variant statement, not to the whole gene.',
    'reference.variant_not_supplied': 'No specific variant is specified in this gene row; its mechanism and individual influence are not established by gene biology.',
    'gencc.assertion': 'GenCC: {disease} — {classification}; {moi}; {submitter}, {date}',
    'gencc.source': 'Gene–disease validity: GenCC export {version}; {source}',
    'gencc.class.Definitive': 'Definitive',
    'gencc.class.Strong': 'Strong',
    'gencc.class.Moderate': 'Moderate',
    'gencc.class.Limited': 'Limited',
    'gencc.class.Disputed Evidence': 'Disputed Evidence',
    'gencc.class.Refuted Evidence': 'Refuted Evidence',
    'gencc.class.No Known Disease Relationship': 'No Known Disease Relationship',
    'gencc.class.Supportive': 'Supportive',
    'gencc.class.Animal Model Only': 'Animal Model Only',
    'gencc.class.Disputed': 'Disputed',
    'gencc.class.Refuted': 'Refuted',
    'gencc.moi.Autosomal dominant': 'Autosomal dominant',
    'gencc.moi.Autosomal recessive': 'Autosomal recessive',
    'gencc.moi.Mitochondrial': 'Mitochondrial',
    'gencc.moi.Semidominant': 'Semidominant',
    'gencc.moi.X-linked': 'X-linked',
    'gencc.moi.X-linked recessive': 'X-linked recessive',
    'gencc.moi.Digenic inheritance': 'Digenic inheritance',
    'gencc.moi.Unknown': 'Unknown',
    'gencc.moi.Y-linked inheritance': 'Y-linked inheritance',
    'archive.preview_note': 'Review each form, draw time and specimen before applying. Nothing has been written.',
    'archive.changed': 'The sources or destination changed, or this archive is ambiguous. Preview again; nothing was written.',
    'archive.preview': 'Review PDF archive',
    'archive.apply': 'Import reviewed forms',
    'archive.forms': 'Forms: {n}',
    'archive.pages': 'Pages {pages}',
    'archive.specimen.blood': 'Blood',
    'archive.specimen.urine': 'Urine',
    'archive.specimen.saliva': 'Saliva',
    'archive.specimen.stool': 'Stool',
    'archive.reason.unreadable_or_derived_page': 'A page is unreadable or is a derived report.',
    'archive.reason.conflicting_continuation': 'Continuation headers disagree.',
    'archive.reason.incomplete_form': 'A numbered form is incomplete.',
    'archive.reason.ambiguous_form_boundary': 'A form boundary, collection date or specimen is not established.',
    'archive.reason.ambiguous_form_header': 'Collection headers or specimen are ambiguous.',
    'archive.reason.no_text': 'No readable text.',
    'archive.reason.archive_requires_pdf': 'This preview accepts PDF forms only; choose a separate archive folder.',
    'archive.reason.several_draw_dates': 'The form contains different collection times. Separate it by draw.',
    'archive.reason.unrecognised_rows': 'A test, result or unit is ambiguous. Check the rows before importing.',
    'archive.reason.no_known_marker': 'No supported laboratory result was recognised.',
    'archive.reason.conflicting_observations': 'Two forms disagree about the same measurement.',
    'archive.reason.read_error': 'The file could not be read consistently.',
    'tool.sch_ingest_labs.param.archive_preview': 'Preview distinct PDF forms without writing.',
    'tool.sch_ingest_labs.param.approve_archive': 'Apply the exact token returned by a reviewed archive preview.',
    'visit.title': 'Visit sheet',
    'visit.stamp': 'Container {id} · Scholion {version} · prepared {date}',
    'visit.scope': 'Selected recorded facts, current prescriptions and existing checks for discussion. This sheet does not establish a diagnosis or prescribe treatment.',
    'visit.goals': 'Questions and recorded goals',
    'visit.measurements': 'Values outside a recorded corridor or goal',
    'visit.medications': 'Recorded current prescriptions',
    'insight.rx.date_uncertain': '{drug}: the recorded measurement dates are approximate; their position before or during use is not established.',
    'visit.selection_changed': 'An agenda item changed; refresh the review',
    'visit.load_failed': 'The visit sheet could not be loaded. Retry or return to topic selection.',
    'visit.retry': 'Retry',
    'visit.reselect': 'Select topics again',
    'visit.empty': 'No entries in this section.',
    'visit.held': 'No comparison available · count: {n}',
    'visit.historical': 'Historical measurements, outside the current visit window · count: {n}',
    'visit.date_unverified': 'The measurement date is unverified; it does not establish a current observation.',
    'visit.no_corridor': 'A supported reference corridor is not established.',
    'visit.observation_source': 'Observation source: {source} · collection date basis: {date_source}',
    'visit.appendix': 'Reference appendix — separate from personal findings',
    'visit.appendix_note': 'C–E reference knowledge and reading states are shown separately. Gene function and literature context do not establish an effect in this person; the clinical gates remain unchanged.',
    'visit.include_reference': 'Add reference appendix',
    'visit.back': 'Return to the profile',
    'visit.sources': 'Data sources',
    'visit.source_pages': 'Source pages: {pages}',
    'visit.lab_record': 'Recorded series: {marker}, {date}',
    'visit.reading': 'Reading: {reading}',
    'visit.date_basis.form': 'collection header on the form',
    'visit.date_basis.manual': 'entered manually',
    'visit.date_basis.filename': 'file name',
    'visit.date_basis.unrecorded': 'not recorded',
    'visit.reference_bounds': 'Recorded corridor',
    'visit.range_note': 'A corridor flag is a comparison with the recorded bounds, not a diagnosis.',
    'tool.sch_overview.param.visit_sheet': 'true returns a source-bound visit sheet instead of the overview',
    'tool.sch_overview.param.include_reference': 'include a separate C–E reference appendix with visit_sheet=true',
    'visit.date_basis.ordered': 'order or receipt date; collection date is not established',
    'visit.print': 'Print visit sheet',
    'radar.heuristic': 'The Scholion radar is a project heuristic for navigating recorded data, not a validated clinical risk calculator.',
    'fib4.heading': 'Liver fibrosis index (FIB-4)',
    'fib4.meaning': 'A blood-based index used to assess the likelihood of advanced liver fibrosis (scar tissue). It does not establish a diagnosis or fibrosis stage.',
    'fib4.population': 'Originally developed in adults with HIV/HCV coinfection; later used in adult MASLD assessment pathways. A laboratory value alone does not establish eligibility for a pathway.',
    'fib4.endpoint': 'Non-invasive support for assessment of liver fibrosis; does not diagnose or stage fibrosis by itself.',
    'fib4.horizon': 'Assessment at the recorded draw; not a future event probability.',
    'fib4.scope': 'A formula value for discussion with a clinician. No diagnostic category or clinical cutoff is assigned automatically. Acute illness can make FIB-4 unsuitable; clinical applicability needs separate assessment.',
    'fib4.context_missing': 'Clinical context and absence of acute illness are not established by these laboratory inputs; clinical categorization is withheld.',
    'fib4.different_sources': 'The inputs name different source forms; matching dates alone do not establish one draw.',
    'fib4.no_draw': 'No collection stamp with established collection dates was found for these inputs.',
    'fib4.newer_partial': 'A newer incomplete draw exists ({date}); the displayed index uses the latest complete draw named here.',
    'fib4.invalid_observation': 'A precise, positive, finite and unambiguous observation is required: {marker}.',
    'fib4.unit_unavailable': 'The recorded unit cannot be confirmed or converted for {marker}.',
    'fib4.age_estimated': 'Age at collection is estimated from birth year; the formula value inherits this approximation.',
    'fib4.too_young': 'Below age 35, diagnostic accuracy is low. Scholion withholds this index; a clinician chooses another assessment when indicated.',
    'fib4.older_age': 'Above age 65, interpretation uses age-specific criteria; no universal cutoff is applied here.',
    'fib4.future_draw': 'A future collection date cannot support this calculation.',
    'fib4.ignored_dates': 'Some observations have only a month, a filename/order date or an unrecorded date basis; they were not combined into this draw.',
    'fib4.invalid_age': 'The recorded birth date or year is invalid for this draw.',
    'fib4.invalid_result': 'These inputs do not yield a finite formula value.',
    'fib4.status.computed': 'Formula calculated; clinical categorization withheld',
    'fib4.status.missing': 'Calculation unavailable: missing compatible inputs',
    'fib4.status.invalid': 'Calculation withheld: invalid inputs',
    'fib4.status.not_applicable': 'Index withheld for this age group',
    'fib4.short.missing': 'not enough data',
    'fib4.short.invalid': 'not calculated',
    'fib4.short.not_applicable': 'not applicable',
    'fib4.age': 'Age at draw: {age} years',
    'fib4.missing': 'Missing inputs at this draw: {items}',
    'fib4.input_age': 'age at collection',
    'fib4.inputs': 'Inputs and collection dates',
    'fib4.formula': 'Formula: {formula}',
    'fib4.input.ast': 'AST',
    'fib4.input.alt': 'ALT',
    'fib4.input.platelets': 'platelets',
    'prs.recalculate.title': 'Check saved PGS after the scoring correction',
    'prs.recalculate.new_traits': 'The panel has models for {count} additional traits. Recalculate to check which percentiles your readings and reference population support.',
    'prs.recalculate.note': 'The corrected allele calculation is not confirmed for {count} traits. Their previous percentiles are retained as diagnostic history and are excluded from confirmed results. Updating the application does not recalculate them.',
    'prs.recalculate.instructions': 'First reuse the existing scoring-site VCF with called reference homozygotes to check the pinned models. Re-read positions from BAM only if required calls are missing; do not repeat whole-genome preparation. Keep a backup and rebuild the saved PGS report; retain unavailable reference results as unverified. This is a separate local genome operation and is not started by this update.',
    'prs.recalculate.open': 'How to recalculate',
    'prs.validation.withdrawn': 'Percentile withheld: calculation, calibration or coordinates are not verified.',
    'prs.validation.scoring_unverified': 'Called alleles could not be scored with the verified matching rules.',
    'prs.validation.method_unknown': 'The calculation method was not recorded.',
    'prs.validation.method_unsupported': 'This fallback does not establish a validated population percentile.',
    'prs.validation.percentile_missing': 'No valid percentile is available.',
    'prs.validation.model_outcome_mismatch': 'The scoring file for {model} does not identify the reviewed phenotype.',
    'prs.validation.reference_parameters_missing': 'Raw score or reference mean, SD and z are missing.',
    'prs.validation.calibration_inconsistent': 'The percentile does not agree with the recorded score and reference.',
    'prs.validation.reference_identity_missing': 'The reference panel or population is unknown.',
    'prs.validation.reference_population_mismatch': 'The reference population disagrees with the recorded panel.',
    'prs.validation.reference_orientation_unverified': 'The model score has been calculated. A population rank requires a reference scored with the same verified strand for these variants.',
    'prs.validation.reference_not_checked': 'Reference suitability or its recorded identity is unverified.',
    'prs.validation.reference_needs_full_reading': 'This scale requires every model position. Some positions could not be read with enough confidence for a personal percentile.',
    'prs.validation.reference_missing_contribution': 'Unread contributions can change the screening band.',
    'prs.validation.reference_missing_range': 'The range allowed by unread contributions is {low}–{high}; the screening band is uncertain.',
    'prs.reference.manifest_counts': 'Read {read}/{total} reference records; corrected strand for {flips} model rows.',
    'prs.reference.manifest_exact': 'The sum and population reference use the same verified manifest.',
    'prs.reference.manifest_range': 'Matched reference rows; unread contributions allow a range of {low}–{high}.',
    'prs.validation.reference_manifest_formula_mismatch': 'The published reference does not reproduce all terms or the original scoring formula. A compatible reference is required for a population rank.',
    'prs.validation.reference_manifest_unavailable': 'The exact published scoring manifest could not be verified. Recalculate when the checked file is available.',
    'prs.validation.reference_manifest_source_mismatch': 'The cached scoring file differs from the file used for the published reference.',
    'prs.validation.reference_manifest_build_mismatch': 'This published row manifest uses GRCh38 coordinates. A checked cross-build conversion is required.',
    'prs.validation.reference_sex_ploidy_unverified': 'The sex-chromosome calls do not establish the ploidy required by the reference.',
    'prs.validation.reference_revision_changed': 'The published reference scale or its matched rows changed. Recalculate this model against the reviewed reference revision.',
    'prs.validation.reference_superseded': 'An updated reference includes every site in this model. Recalculate the score with all sites called to use this reference.',
    'prs.validation.build_unknown': 'The genome or model coordinate build is unknown or unsupported.',
    'prs.validation.build_mismatch': 'Genome and model coordinate builds disagree.',
}

MESSAGES.update({
    'curation.coverage': 'Gene-function coverage: {function}. Registered gene–variant effect links: {count}.',
    'curation.function_yes': 'recorded',
    'curation.function_no': 'not recorded',
    'curation.coverage_notice': 'Only source-bound variant effects count here. An unregistered link is not evidence of no published effect; proximity, study membership and classification alone do not qualify.',
    "web.phenotype.title": "Phenotype and trends",
    "web.phenotype.year": "Past year",
    "web.phenotype.short": "Not enough measurements",
    "web.phenotype.recorded": "Recorded measurement",
    "web.phenotype.lab": "Lab measurement",
    "web.goal.notes": "Saved goal and notes",
    "web.goal.settings": "Goals and their reasons",
    "web.focus.details": "Saved notes and journal",
    "web.focus.updated": "Measurements update from your data. Notes and expected effects are saved context.",
    "web.prs.validation": "Calculation details",
    "web.prs.unverified": "Percentile needs verification",
    "web.genome.gene_missing": "Gene not recorded in this annotation",
    "prs.high_rule": "P80 means that the model score is higher than that of about 80 in 100 reference individuals. For a quantitative trait it ranks the trait score. Disease probability is not calculated here. Inclusion requires at least 90% coverage of both positions and absolute weight mass. When models have been compared, each checked model must rank the same outcome at P80 or higher. Incomplete results below remain diagnostic and are marked separately.",
    "prs.reading_incomplete": "Incomplete calculation: {positions}% of positions and {weights}% of absolute weight mass covered; both must reach 90%. Not included in the above-average summary.",
    "web.prs.incomplete": "Incomplete calculation",
    "longevity.catalogue_variant": "Studied in longevity literature; allele direction and effect have not been curated. See the primary publications.",
    "longevity.catalogue_note": "LongevityMap (HAGR) is a literature catalogue. These entries report published associations, not proven effects in this person. E means Scholion has no curated interpretation of this variant; it does not rate the entire gene or the source publication.",
    "longevity.count_note": "{count} is the number of catalogue positions with a saved genotype, including reference readings; it is not a count of genes or favourable variants.",
    "web.longevity.catalogue": "Associations without a curated effect direction",
    "web.longevity.positions": "{count} positions",
})

MESSAGES["web.goal.note"] = "Values update from recorded measurements. Targets and highlighted periods belong to your saved personal goal."

MESSAGES["goal.origin.line"] = "Reason for choosing the goal: {origin} \u00b7 {reason}"
MESSAGES["web.phenotype.derived"] = "Calculated from current measurements"

MESSAGES["web.prs.stat_reliable"] = "verified percentiles"

MESSAGES.update({
    "screen.why.metadata_unverified": "provenance is missing, invalid or predates the input-identity check",
    "screen.why.source_unavailable": "the source VCF is unavailable or unreadable",
    "screen.why.source_changed": "the input file or its identity has changed",
    "screen.why.table_changed": "the table or its provenance changed",
    "screen.why.sample_changed": "the selected sample does not match the scan",
    "lipidgen.direction_unknown": "Reading available; effect direction not curated"
})

MESSAGES.update({
    "web.longevity.context_h": "Curated variant context",
    "web.longevity.health_context": "Related health records",
    "web.longevity.lipid_genes": "Lipid metabolism and triglycerides",
    "web.longevity.triglycerides_missing": "No triglyceride measurements in this profile.",
    "web.longevity.polygenic": "Polygenic score",
    "web.longevity.phenoage": "PhenoAge from lab results",
    "web.longevity.uncurated_h": "Read positions without a curated variant interpretation"
})

MESSAGES.update({
    "labs.display_window": "Current readings: past 12 months. Older measurements remain in history and charts.",
    "labs.history_available": "Older readings ({n}) are available with scholion labs --history.",
    "labs.history_heading": "History \u2014 readings older than one year ({n})",
    "labs.history_note": "Historical flags describe the measurement on its recorded date, not the current state.",
    "labs.historical": "Historical measurement \u2014 older than one year.",
    "labs.date_unknown": "Measurement date is unknown; recency is not established.",
    "target.historical": "Historical value: {value} ({date}); no current target comparison.",
    "prs.validation.calibration_only": "Genome reading and coordinate builds are verified. The percentile is unavailable because reference calibration is not confirmed."
})

MESSAGES['prs.independent_reference'] = 'Approximate percentile from an independently checked reference of {count} {population} samples, using its mean and standard deviation. This validates the score scale, not clinical accuracy or absolute disease risk.'
MESSAGES['prs.verified_definition'] = 'A verified percentile has checked scoring, coordinates, coverage and population calibration. Model accuracy is separate; the percentile is not disease probability.'
MESSAGES['prs.reliable'] = '{reliable}/{total} verified percentiles'
MESSAGES['system.polygenic.reliable'] = 'verified percentile'

MESSAGES['sources.manual.pgs_reference'] = 'Reference statistics require complete scoring-site calls, checked allele orientation and identical original/harmonized model sites; a generic catalogue refresh cannot establish them.'
MESSAGES['web.prs.details'] = 'Calculation and model accuracy'
MESSAGES['web.prs.coverage'] = 'Called positions: {positions}%; covered weight: {weights}%.'
MESSAGES['web.prs.accuracy_missing'] = 'Predictive accuracy of this model is not recorded.'
MESSAGES['web.prs.accuracy_note'] = 'AUROC measures discrimination in a study, not your probability of disease.'

MESSAGES.update({'web.second.gen_absent': 'Catalogue allele not detected at the read position (this refers to the variant, not an absent gene): {genes}', 'system.panel.conclusion_absent': 'catalogue allele not detected at the read positions: {genes}', 'web.life.monthly_mean': 'Monthly device average', 'web.life.dated_readings': 'Dated measurements', 'web.prs.incomplete': 'Insufficient genotype coverage', 'prs.reading_incomplete': 'Insufficient genotype coverage: {positions}% of positions and {weights}% of absolute weight mass covered; both must reach 90%. Not included in the above-average summary.', 'prs.reading_sources': 'The score uses called genotypes in the supplied VCF, including when they were prepared from BAM. A variant-only VCF may omit reference homozygotes; missing records are not assumed to be reference. With VCF only, supply a scoring-site VCF with called reference genotypes exported from a caller that retained these genotypes. If these calls are unavailable, the percentile remains unverified. BAM can supply missing calls when available.'})


MESSAGES.update({
    'prs.recompute.no_input': 'The saved PGS report is readable, but this machine has no accessible scoring-site VCF or connected genome VCF. Connect the local input; a copied report cannot recreate genotypes. BAM and its matching reference can fill missing calls.',
    'prs.recompute.build_unknown': 'The input coordinate build is not verified. Connect a VCF with recorded GRCh37 or GRCh38 coordinates.',
    'prs.recompute.population_unknown': 'The reference population is not determined. Prepare the connected genome or record the reference population before recalculation.',
    'prs.recompute.sample_mismatch': 'The input must contain one sample matching the connected genome and population determination. No results were replaced.',
    'prs.recompute.invalid_vcf': 'The local VCF could not be read. Check the path and the single-sample file.',
    'prs.recompute.no_models': 'No pinned models are available for these traits.',
    'prs.recompute.no_uvx': 'uvx is required for the isolated PGS scorer; install uv before starting.',
    'prs.recompute.ready': 'Recalculate pinned PGS models from local called genotypes. Reuse the existing VCF; fill missing positions from matching BAM when available. Keep the original report until the complete replacement is validated.',
    'prs.recompute.build_mismatch': 'VCF, BAM, model coordinates and reference FASTA must use the same verified assembly.',
    'prs.recompute.download': 'Downloading model {id} · {mb} MB received',
    'prs.recompute.index': 'Preparing genome data. Records processed — {count}',
    'prs.recompute.scan': 'Checking scoring positions for {id}',
    'prs.recompute.model': 'Preparing model {id}',
    'prs.recompute.model_missing': 'Model {id} is not cached; offline recalculation cannot download it.',
    'prs.recompute.chromosome': 'Reading missing scoring calls on chromosome {chrom}',
    'prs.recompute.written': 'The new PGS report was validated and saved. Percentiles without verified calibration remain unconfirmed.',
    'prs.recompute.stopped': 'Recalculation stopped. The previous PGS report was not replaced.',
    'prs.recompute.failed': 'Recalculation did not complete. The previous PGS report was not replaced.',
    'gene.reading.no_records': 'No VCF records in the region.',
    'gene.reading.no_valid_calls': 'The VCF has {count} records, with no reliable genotype in them.',
    'gene.reading.bam_depth': 'BAM read depth: ≥1× at {pct1}% of gene bases, ≥20× at {pct20}%.',
    'genome.reference_presumed': 'Presumed reference',
    'genome.reference_presumed_note': 'The whole-genome VCF has no row at this position. Without BAM, the genotype remains a presumption.',
    'genome.bam_check.called': 'Genotype called from BAM',
    'genome.bam_check.refused': 'There is no VCF row. The BAM check could not establish a genotype: {reason}.',
    'genome.bam_check.no_vcf': 'the source VCF is unavailable',
    'genome.bam_check.no_bam': 'the alignment is unavailable',
    'genome.bam_check.no_index': 'the BAM index is missing',
    'genome.bam_check.no_reference': 'a suitable FASTA reference is unavailable',
    'genome.bam_check.no_bcftools': 'bcftools is unavailable',
    'genome.bam_check.unsupported_locus': 'targeted calling supports biallelic autosomal SNPs',
    'genome.bam_check.sample_mismatch': 'the BAM and VCF samples do not match',
    'genome.refused_head.build_mismatch': 'the source genome builds do not match',
    'genome.bam_check.build_mismatch': 'matching BAM, FASTA and VCF builds could not be verified',
    'genome.bam_check.reference_mismatch': 'the reference or contig does not match this position',
    'genome.bam_check.no_call': 'no comparable genotype was called',
    'genome.bam_check.low_quality': 'read depth or call quality is too low',
    'genome.bam_check.read_failed': 'the source inputs could not be read',
    'gene.reading.not_checked': 'The region has not been checked in the available input.',
    'gene.reading.variants': 'Differences recorded in the available VCF: {count}.',
    'gene.reading.no_differences': 'No differences from the {assembly} reference sequence were found in the available records for the checked region.',
    'gene.reading.no_coverage': 'No read coverage was measured in the selected region; absence of VCF variants does not evaluate it.',
    'gene.reading.coverage_unknown': 'Coverage is not measured. Missing VCF rows do not confirm reference genotypes.',
    'gene.reading.partial_coverage': 'Uncovered bases are not evaluated. Read coverage is not the fraction of confirmed reference genotypes.',
    'gene.reading.covered': 'Read depth covers the region; it does not itself confirm reference genotypes at every base.',
    'gene.reference_link': 'Reference sequence of the checked region',
    'gene.coverage_build_unknown': 'The alignment assembly is not verified against the checked region.',
})

MESSAGES["gene.coverage_line"] = "{what}: reads on {pct1}% of bases (≥1×), {pct0}% without reads; mean {mean}×, minimum {min}×; ≥10× on {pct10}%, ≥20× on {pct20}%."
MESSAGES["prs.recalculate.instructions"] = "Preview with scholion prs --recalculate; confirm with scholion prs --recalculate --yes. The web update panel and sch_recompute use the same installed-package operation. Use scholion recompute --status or --stop while it runs. Inputs stay local; an old report is preserved on failure or cancellation."

MESSAGES["tool.sch_recompute.param.stop"] = 'Request cancellation of the current local recalculation; do not start a new operation.'

MESSAGES["prs.server_timeout"] = 'The local scorer did not answer within its time limit.'

MESSAGES["gene.reference_calls"] = 'Read reference genotypes (quality remains position-specific)'

MESSAGES["recompute.worker_failed"] = 'PGS recalculation could not start: {error}. The previous report is preserved.'

MESSAGES.update({'prs.saved.label': 'Saved value: {value} (unverified)', 'prs.saved.recalculate': 'Recalculate PGS before using this result. The saved value remains visible until a new report is saved successfully.', 'prs.saved.unverified': 'Recalculation can check this result; a confirmed percentile still requires a suitable reference. This value is excluded from confirmed results.'})

MESSAGES["prs.saved.short"] = 'Saved · unverified'

MESSAGES.update({'insight.reference': 'Reference: {low}–{high}', 'insight.database': 'ClinVar: {classification} · {review} · {accession} · checked {date}', 'insight.database.Pathogenic': 'Pathogenic', 'insight.database.Benign': 'Benign', 'insight.database.Conflicting classifications of pathogenicity': 'Conflicting classifications', 'insight.database.no_assertion_criteria_provided': 'No assertion criteria provided', 'insight.database.criteria_provided_single_submitter': 'Criteria provided, single submitter', 'insight.database.criteria_provided_multiple_submitters_no_conflicts': 'Criteria provided, multiple submitters, no conflicts', 'insight.database.criteria_provided_conflicting_classifications': 'Criteria provided, conflicting classifications'})

MESSAGES.update({'insight.no_changes': 'No changes since the saved review.', 'insight.unchanged': 'Unchanged'})

MESSAGES.update({'insight.target': 'Recorded goal: {value} {unit}'})

MESSAGES["web.phenotype.device_history"] = 'Device history: {source}'

MESSAGES.update({"doc.clinician_brief": "# Scholion — information for the clinician\n\nScholion brings a person's laboratory history, recorded prescriptions, genome and wearable measurements into one local profile. It supports preparation for an appointment; it does not diagnose or prescribe treatment.\n\n## Start with the visit sheet\n\nOpen **Visit sheet** from Today and select the body systems, thematic gene panels\nand question relevant to the appointment. The short sheet starts with meaningful\nfindings and dated measurements, including available annual direction. Genetics\nis selected for an explicit link to a discussed measurement or prescription;\neach included factor states why it is relevant. It is not an alphabetical sample\nof the catalogue. Important recorded alerts remain visible outside a narrow\nselection. The full handout and source details remain available; completed\ncourses stay in treatment history. Preparing a sheet does not start genome or\npolygenic-score recalculation.\n\n## Read change at the right timescale\n\n**Year** describes a long-term direction; **quarter and month** describe emerging changes when the measurements are comparable. A recent decline can coexist with a rise over a longer interval. Dates, units and data sources accompany the observations. Weight and BMI combine recorded and Garmin measurements in one timeline, with the source and aggregation period retained for each point.\n\nReported changes in symptoms, function or tolerability are shown separately from measured change. An improvement after the recorded start of a prescription establishes timing, not proof that the treatment caused it. Genetics and known lifestyle observations provide context, not a substitute for examination.\n\n## How to read genetics\n\nGene cards start with known function, followed by the actual reading and quality,\nthe known influence of the specific variant and applicable comparisons with the\nperson's measurements. Open the **Scholion A–E** letter for its definition and\nthe gene for details and sources. **GenCC** gene–disease validity and **ClinVar**\nvariant classification have separate labels and sources. A missing call does not\nmean the gene or allele is absent.\n\nFindings show zygosity and sourced inheritance. A single heterozygous finding\nunder a supported recessive model is carrier context, not a diagnosis. Dominant,\nX-linked, mixed and unresolved cases retain their own qualifications. Two\nheterozygous variants do not establish compound heterozygosity without phase.\nThe classification of a variant, the validity of a gene–disease relationship and\nthe meaning of that finding for a person are different questions.\n\nThe existing body systems remain in place. Methylation has a shared thematic\nview; research associations involving neurotransmitters and stress remain\nseparate from clinical neurogenetics. A rare metabolic disease link is explained\non its gene card rather than introducing a new body-system score.\n\nA **PGS percentile is a position in a reference population, not the probability of disease**. Calculation, coverage, coordinates and calibration must be verified. Previously saved unverified values retain their status and an explanation. Clinical findings require their own supporting evidence; a catalogue association alone does not establish a diagnosis.\n\n## Use the observations, keep the decision clinical\n\nA single recent measurement within its recorded range may be sufficient to describe the current finding. Missing trend points alone are not a reason for more tests. Additional testing needs a specific indication or an existing monitoring plan. Targets, treatment decisions and follow-up belong to the treating clinician.\n\nThe same computed facts are available in the local application, CLI and MCP interface. A language assistant receives those facts and their provenance; its wording still needs clinical review. The profile remains local unless the person chooses an external assistant or another explicit data transfer.\n\n**Contact:** scholion.dev@proton.me · [Project and documentation](https://github.com/CrossRead/scholion). Please do not send patient data through public issues or unsolicited attachments. [Extended project description](for-clinicians-details).\n"})

MESSAGES["web.measurement.month_only"] = 'Recorded value; month known'

MESSAGES.update({
    'genlab.title': 'Genetics and laboratory observations',
    'genlab.facts': 'Recorded facts',
    'genlab.interpretation': 'Interpretation',
    'genlab.hypothesis': 'Hypothesis for review',
    'genlab.details': 'Evidence, quality and applicability',
    'genlab.lab_source': 'Laboratory source',
    'genlab.genotype_source': 'Genotype source',
    'genlab.checked': 'Knowledge source checked: {date}; not clinical validation.',
    'genlab.contrary': 'Observations in the other direction',
    'genlab.check_quality': 'Verify the existing genotype report, locus and call quality before interpreting this combination. This is not an automatic request for a new test.',
    'genlab.check_context': 'Review collection conditions, treatment and relevant clinical context in the existing records. Missing trend points alone do not justify additional tests.',
    'genlab.question': 'Does the sourced {gene} association add useful context to {marker} when reviewing the existing care plan?',
    'genlab.normal_note': 'A value within its range does not remove genetic predisposition.',
    'genlab.no_cause': 'Agreement does not establish a cause or a treatment effect.',
    'genlab.other_systems': 'Also relevant to',
    'genlab.quality.usable': 'Usable call under the recorded quality checks',
    'genlab.quality.unread': 'Position not read; no inference about allele absence',
    'genlab.quality.presumed': 'Reference genotype presumed, not measured',
    'genlab.quality.confirmation': 'The caller flags a need for confirmation',
    'genlab.quality.low_depth': 'Low read depth',
    'genlab.quality.filtered': 'The call did not pass filtering',
    'genlab.quality.imputed': 'Imputed genotype',
    'genlab.quality.locus': 'Locus identity is unverified',
    'genlab.quality.quality_unknown': 'Call quality is not recorded sufficiently',
    'genlab.quality.missing': 'No measurement in this profile',
    'genlab.quality.stale': 'Historical measurement, older than one year',
    'genlab.quality.date_unknown': 'Measurement date is missing, invalid or in the future',
    'genlab.quality.date_uncertain': 'Measurement date needs confirmation',
    'genlab.quality.proposed': 'Marker recognition is awaiting confirmation',
    'genlab.quality.unit_conflict': 'Measurement units disagree',
    'genlab.quality.not_comparable': 'Value or reference range does not support a directional comparison',
    'genlab.quality.allele_absent': 'The catalogue allele was not detected in the read position',
    'genlab.quality.genotype_scope': 'This genotype is outside the supported association scope',
    'genlab.quality.sex_scope': 'Study sex does not match or is unknown',
    'genlab.quality.fasting_unknown': 'Fasting collection conditions are unconfirmed',
    'genlab.status.concordant': 'Association and measurement agree in direction',
    'genlab.status.within': 'Measurement within range',
    'genlab.status.different_direction': 'Different direction',
    'genlab.status.not_comparable': 'No current directional comparison',
    'genlab.status.context_only': 'Reference context; personal relation is not established',
    'genlab.status.hypothesis': 'Hypothesis, not an established personal link',
    'genlab.status.excluded': 'Not supported for this comparison',
    'genlab.status.unread': 'Position not read',
    'genlab.status.allele_absent': 'Catalogue allele not detected at the read position',
    'genlab.type.common_variant': 'Common-variant population association',
    'genlab.type.monogenic': 'Monogenic variant context; inheritance matters',
    'genlab.type.biomarker_bias': 'Possible biomarker distortion',
    'genlab.type.polygenic': 'Polygenic population position, not disease probability',
})

MESSAGES["insight.context.different_direction"] = 'For {gene} {rsid} (Scholion {level}), {marker}: {value} {unit} on {date} is in the opposite direction to the recorded association. This does not rule out a genetic contribution; other factors may dominate.'

MESSAGES["genlab.source"] = 'Source'

MESSAGES["genlab.reference"] = "Reference association"

MESSAGES["genlab.quality.catalogue_identity"] = "Catalogue allele or coordinate identity differs from the reviewed association"

MESSAGES["genlab.quality.evidence_scope"] = "Evidence level or association type does not support automatic comparison"

MESSAGES["genlab.quality.specimen_unknown"] = "The specimen of this result is not recorded"

MESSAGES["genlab.quality.specimen_scope"] = "This specimen is outside the association scope"

MESSAGES["genlab.quality.unit_scope"] = "Measurement units do not match the reviewed endpoint"

MESSAGES["genlab.quality.method_scope"] = "The recorded method does not match the reviewed endpoint"

MESSAGES["genlab.specimen"] = "Specimen"

MESSAGES["genlab.specimen.plasma"] = "Plasma"

MESSAGES["genlab.specimen.serum"] = "Serum"

MESSAGES["genlab.specimen.whole_blood"] = "Whole blood"

MESSAGES["genlab.specimen.urine"] = "Urine"

MESSAGES["genlab.specimen.blood"] = "Blood, type unspecified"

MESSAGES["genlab.specimen.unknown"] = "Not recorded"

MESSAGES["genlab.quality.assembly_unknown"] = "The coordinate build of the reading is not confirmed"

MESSAGES['genlab.status.context_available'] = 'Combined observations available'
MESSAGES['genlab.status.compatible_pattern'] = 'Compatible biochemical pattern'
MESSAGES['genlab.status.bias_possible'] = 'Possible measurement bias'
MESSAGES['genlab.quality.draw_identity'] = 'A common collection is not confirmed for these results'
MESSAGES['genlab.quality.diplotype_unconfirmed'] = 'The required full diplotype is not confirmed'
MESSAGES['genlab.quality.diplotype_context_only'] = 'This diplotype does not establish the reviewed directional comparison'
MESSAGES['genlab.quality.assay_curation_pending'] = 'Assay applicability needs clarification for this association'
MESSAGES['genlab.quality.episode_and_variant_review'] = 'Interpret alongside the clinical episode and exact variant classification'
MESSAGES['genlab.quality.inheritance_and_phenotype'] = 'Inheritance and the relevant clinical phenotype require separate assessment'
MESSAGES['genlab.quality.molecular_and_biochemical_context'] = 'A gene-level mechanism does not establish variant causality; inheritance, phase and biochemical context matter'
MESSAGES['genlab.quality.clinical_context_required'] = 'Interpret with recorded symptoms, history and alternative explanations'
MESSAGES['genlab.quality.diplotype_and_treatment_context'] = 'A complete pharmacogenetic phenotype and an active treatment course are needed for personal interpretation'
MESSAGES['genlab.quality.treatment_not_causal'] = 'Changes during treatment alone do not establish its effect'
MESSAGES['genlab.specimen.edta_plasma'] = 'EDTA plasma'
MESSAGES['genlab.specimen.packed_red_blood_cells'] = 'Packed red blood cells'
MESSAGES['genlab.observed_ratio'] = 'Observed ratio, without a diagnostic reference range'
MESSAGES['genlab.reference_patterns'] = 'Mechanisms to consider'
MESSAGES['genlab.mechanism_level'] = 'Mechanism evidence; not the personal variant classification'

MESSAGES['system.meds.relation.class_context'] = 'Class context'
MESSAGES['system.meds.relation.possible_effect'] = 'Possible influence; response is not established'
MESSAGES['system.meds.relation.monitoring'] = 'Monitoring context; not an indication for treatment'

MESSAGES['web.labs.other_system'] = 'Other measurements'
MESSAGES['web.labs.group_counts'] = 'Measured: {measured} · Out of range: {abnormal}'
MESSAGES['web.labs.open_system'] = 'Open this system in Labs'

MESSAGES['web.visit.before'] = 'Earlier'
MESSAGES['web.visit.latest'] = 'Latest'
MESSAGES['web.visit.observation_appendix'] = 'Source observations — optional appendix'

MESSAGES["web.gen.evidence_link"] = "Evidence · Scholion confidence"

MESSAGES["genome.other_observation"] = 'Observed at this coordinate: {genotypes}. This reading does not establish the queried variant or its effect.'

MESSAGES['genome.acmg_stale.source_verification_needed'] = 'The source location changed; its saved content identity needs verification.'

MESSAGES['genome.acmg_stale.clinvar_verification_needed'] = 'The local ClinVar source changed; verify its content before reusing the report.'

MESSAGES['genome.acmg_stale.knowledge_changed'] = 'The reference knowledge or analysis rules changed; update the analysis.'

MESSAGES['acmg.verify.refused'] = 'The saved report was preserved. Verification could not confirm it: {reason}'

MESSAGES['acmg.verify.done'] = 'Saved content verified. The source location was updated without repeating the clinical scan.'

MESSAGES['recompute.why.acmg_verify'] = 'Verify saved ACMG source content after a location change.'

MESSAGES['acmg.saved_history'] = 'Saved findings — unverified history, not current clinical findings'

MESSAGES['acmg.saved_action'] = 'Available operation: {command}. Preview and confirm through Recompute.'

MESSAGES['acmg.source_versions'] = 'ClinVar: {clinvar}; catalogue: {catalogue}; analysis: {date}. No check of the latest remote release was performed. Rules: {rules}.'

MESSAGES['genome.refused_head.conflicting_calls'] = 'conflicting genotype calls at this variant'

MESSAGES['genome.conflicting_calls'] = 'Several rows for the same variant carry incompatible genotypes. The readings are preserved, but no personal effect is assigned. Check the call set or resolve the conflict before interpreting it.'

MESSAGES['body.kind.reported_weight'] = 'Recorded weight'

MESSAGES['body.kind.derived_index'] = 'Calculated index'

MESSAGES['body.kind.manufacturer_estimate'] = 'Device estimate'

MESSAGES['body.synthetic'] = 'Synthetic example'

MESSAGES['body.percentage_points'] = 'percentage points'

MESSAGES['body.estimate_notice'] = 'A device estimate; a change alone does not establish tissue gain/loss or dehydration.'

MESSAGES['body.overlap'] = 'Body-composition estimates overlap: water, muscles and bone are not separate slices to add to body fat.'

MESSAGES['body.overlap_example'] = 'For example, a 60 kg weight, 24.3% body fat, 54.4% water and 25.1 kg muscle estimate are not contradictory because muscles and other tissues contain water. Fat percentage refers to total weight. Fat mass can be derived only from weight and fat percentage in the same weighing record. Bone mass is a manufacturer estimate, not DXA bone density.'

MESSAGES['body.goal_reached'] = 'Recorded goal reached'

MESSAGES['body.goal_above'] = 'Above the recorded goal'

MESSAGES['body.goal_below'] = 'Below the recorded goal'

MESSAGES['body.legacy'] = 'Saved monthly estimate; individual weighing records and method details are unavailable.'

MESSAGES['body.invalid'] = 'Some saved values cannot be used for calculations. The original values and reasons remain available in details.'

MESSAGES['body.invalid_h'] = 'Source values requiring review'

MESSAGES['body.garmin_muscle'] = 'Skeletal muscle mass estimate'

MESSAGES['body.change'] = 'Recorded change: {delta} {unit} ({start}–{end})'

MESSAGES['body.monthly'] = 'Monthly average'

MESSAGES['body.last_reading'] = 'Latest recorded observation'

MESSAGES["body.legacy_partial"] = 'Part of this history is stored as monthly averages without individual weighing records.'

MESSAGES['body.toward_goal'] = 'Moving toward the recorded goal'

MESSAGES['body.away_goal'] = 'Moving away from the recorded goal'

MESSAGES['insight.limit.body_estimate_accuracy_unknown'] = 'Repeatability does not establish the accuracy of a body-composition estimate or a clinical tissue change.'

MESSAGES['folder.native_unavailable'] = 'A native folder dialog is unavailable here. Paste the folder path below.'

MESSAGES['folder.dialog_timeout'] = 'The folder dialog did not respond. You can enter the path manually.'

MESSAGES['folder.access_failed'] = 'The folder is unavailable or the setting could not be saved. The previous selection is retained.'

MESSAGES['folder.title'] = 'Choose a source folder'

MESSAGES['folder.path_label'] = 'Full folder path'

MESSAGES['folder.path_placeholder'] = 'C:\\Users\\…\\Documents\\Labs or /Users/…/Labs'

MESSAGES['folder.server_path'] = 'Enter a folder on the computer running Scholion. Files stay there; this form does not upload them.'

MESSAGES['folder.native_btn'] = 'Browse on this computer'

MESSAGES['folder.save_hint'] = 'Browse for a folder or paste its path, then save. Import starts separately.'

MESSAGES['folder.cancel'] = 'Cancel'

MESSAGES['folder.save'] = 'Save folder'

MESSAGES['folder.prepare_genome'] = 'Prepare selected genome'

MESSAGES['folder.genome_hint'] = 'Folder selection does not start analysis. Genome preparation checks the selected file and determines population when the required inputs are available.'

MESSAGES["folder.context_changed"] = 'The selected profile changed. Close this form and open folder selection again for the intended person.'

MESSAGES["folder.path_timeout"] = 'The folder did not respond in time. The previous selection is retained. Check the share or choose another folder.'
MESSAGES["folder.saving"] = 'Checking the folder and saving the setting…'

MESSAGES['acmg.standard.label'] = 'Secondary findings standard'
MESSAGES['acmg.standard.apply'] = 'Apply standard'
MESSAGES['acmg.standard.changed'] = 'Standard updated. Review the selected standard’s scan and coverage.'
MESSAGES['acmg.standard.same'] = 'This standard is already selected.'
MESSAGES['acmg.standard.invalid'] = 'Unknown secondary-findings standard.'
MESSAGES['acmg.standard.confirm'] = 'Confirm the selected standard.'
MESSAGES['acmg.web_title'] = 'Secondary findings'
MESSAGES['acmg.web_recorded'] = 'Sample: {sample}. Genome assembly: {assembly}.'
MESSAGES['acmg.web_other'] = 'Carrier states and observations requiring review'
MESSAGES['acmg.web_load'] = 'Show check results'
MESSAGES['acmg.web_apply_error'] = 'The standard could not be applied. Please try again.'
MESSAGES['acmg.web_load_error'] = 'Results could not be loaded. Please try again.'
MESSAGES['acmg.web_recompute_note'] = 'Open Recompute to obtain an up-to-date result.'
MESSAGES['acmg.web_unavailable'] = 'The result of this check could not be verified yet.'
MESSAGES['acmg.web_pending'] = 'The check has not yet been performed for the selected standard.'
MESSAGES['acmg.web_details'] = 'Analysis and source details'
MESSAGES['acmg.web_no_reportable'] = 'No variants requiring clinical attention under the selected standard were identified.'
MESSAGES['acmg.web_reportable'] = 'Findings to discuss with a clinical geneticist: {n}'
MESSAGES['acmg.web_gene_count'] = 'genes: {n}'
MESSAGES['acmg.web_intro'] = 'A check of genes associated with inherited conditions using the selected medical standard.'
MESSAGES['web.clinvar.results'] = 'ClinVar results'

# Embedded Scholion start screen in Ouroboros.
MESSAGES.update({
    'hub.intro': 'Your health data, one picture. Start with laboratory results; add genetics and wearable data when you are ready.',
    'hub.privacy': 'Files are processed on this computer. Results you discuss with the assistant follow its model and provider settings.',
    'hub.first': 'Where shall we start?',
    'hub.create': 'Create my profile',
    'hub.existing': 'I already use Scholion',
    'hub.connect_help': 'Choose your existing Scholion data folder or its profile folder. We will show the detected profile before you confirm; your files stay in place.',
    'hub.choose': 'Choose folder',
    'hub.folder_path': 'Or paste the full folder path',
    'hub.check_folder': 'Check this folder',
    'hub.found': 'Profile found. Connect this profile to both the panel and assistant?',
    'hub.connect': 'Connect this profile',
    'hub.open': 'Open Scholion',
    'hub.add_labs': 'Add laboratory results',
    'hub.ready': 'Your profile is ready',
    'hub.markers': 'laboratory markers',
    'hub.settings': 'Settings and data folders',
    'hub.same_profile': 'This panel and the assistant use the same profile.',
    'hub.caveat': 'Not a medical device. A second opinion for discussion with your physician.',
    'hub.working': 'Working…',
    'hub.close': 'Close',
    'hub.confirm': 'Confirm',
    'hub.unavailable': 'The local panel is unavailable. Reopen the widget or check that the Scholion plugin is enabled.',
    'hub.external_link': 'Copy this source link and open it in your browser. Ouroboros keeps embedded panels in a restricted frame.',
    'hub.data_dir': 'Data folder',
    'hub.profile_dir': 'Structured profile',
    'hub.labs_dir': 'Original laboratory forms',
    'hub.genome_dir': 'Genetic files',
    'hub.wearables_dir': 'Wearable exports',
})

# Source-bound clinical estimates.
MESSAGES.update({
    "clinical.stale": "The inputs are more than a year old; the historical index remains in its original panel.",
    "clinical.title": "Clinical estimates",
    "clinical.points": "points",
    "clinical.years": "years",
    'clinical.incompatible_draw': 'Available measurements have different collection dates or incompatible source/sample identities. They are shown separately and are not combined for this estimate.',
    "clinical.context_note": 'Estimates use dated measurements from the last year. Missing inputs are not a reason to order tests solely to fill a calculator.',
    "clinical.context_invalid": "Clinical answers were not saved: check {fields}.",
    "clinical.answers": "Clinical questionnaire",
    "clinical.save": "Save my answers",
    "clinical.source": "Source of answers",
    "clinical.date": "Assessment date",
    "clinical.unknown": "Not recorded",
    "clinical.yes": "Yes",
    "clinical.no": "No",
    "clinical.inputs": "Inputs and sources",
    "clinical.missing": "Not available: {fields}",
    "clinical.details": "Open clinical estimates",
    "clinical.phenoage.interpretation": "Laboratory-based model age, computed from one draw. It is not a measured biological age or an individual lifespan prediction.",
    "clinical.fib4.name": "Liver fibrosis screening index (FIB-4)",
    "clinical.fib4.endpoint": "Indirect fibrosis screening index",
    "clinical.fib4.horizon": "At the laboratory draw",
    "clinical.fib4.population": "Applicability is stated by the existing FIB-4 method.",
    "clinical.phenoage.name": "Laboratory model age (PhenoAge)",
    "clinical.phenoage.endpoint": "Model age from nine laboratory inputs and chronological age",
    "clinical.phenoage.horizon": "At the laboratory draw",
    "clinical.phenoage.population": "Population model, Levine 2018.",
    "clinical.status.missing": "Inputs missing",
    "clinical.status.computed": "Calculated",
    "clinical.status.invalid": "Inputs cannot be used",
    "clinical.status.not_applicable": "Method does not apply",
    "clinical.status.unavailable": "Calculation unavailable",
    "clinical.field.albumin": "albumin",
    "clinical.field.creatinine": "creatinine",
    "clinical.field.glucose": "glucose",
    "clinical.field.crp": "hs-CRP",
    "clinical.field.lymph": "lymphocytes, %",
    "clinical.field.mcv": "MCV (CBC)",
    "clinical.field.rdw": "RDW (CBC)",
    "clinical.field.alp": "alkaline phosphatase",
    "clinical.field.wbc": "leukocytes (CBC)",
    "clinical.field.ast": "AST",
    "clinical.field.alt": "ALT",
    "clinical.field.platelets": "Platelets",
    "clinical.field.current_smoker": "Current smoker",
    "clinical.field.known_cvd": "Established cardiovascular disease",
    "clinical.field.diabetes": "Diagnosed diabetes",
    "clinical.field.advanced_ckd": "Known advanced chronic kidney disease",
    "clinical.field.familial_hypercholesterolemia": "Known familial hypercholesterolemia",
    "clinical.field.pregnant": "Current pregnancy",
    "clinical.field.activity_30m": "Usually at least 30 minutes of activity a day",
    "clinical.field.vegetables_daily": "Vegetables, fruit or berries every day",
    "clinical.field.antihypertensive_ever": "Ever regularly used blood-pressure medication",
    "clinical.field.high_glucose_ever": "Ever recorded high blood glucose, including during pregnancy",
    "clinical.field.family_diabetes": "Diabetes in relatives",
    "clinical.field.age": "Age",
    "clinical.field.sex": "Sex",
    "clinical.field.systolic_bp": "Systolic blood pressure, mmHg",
    "clinical.field.waist_cm": "Waist circumference, cm",
    "clinical.field.bmi": "Body mass index",
    "clinical.field.cholesterol_total": "Total cholesterol",
    "clinical.field.hdl": "HDL cholesterol",
    "clinical.field.egfr_ckdepi": "eGFR CKD-EPI",
    "clinical.field.microalbumin_creatinine_ratio": "Urine albumin/creatinine ratio",
    "clinical.region.low": "Low",
    "clinical.region.moderate": "Moderate",
    "clinical.region.high": "High",
    "clinical.region.very_high": "Very high",
    "clinical.family.none": "No relatives known to have diabetes",
    "clinical.family.second_degree": "Grandparent, aunt, uncle or first cousin",
    "clinical.family.first_degree": "Parent, sibling or own child"
})

MESSAGES["reference.gencc_not_in_snapshot"] = 'No gene–disease assertion for this gene in GenCC snapshot {version}. This is not a negative genome result.'

MESSAGES["longevity.reference_only"] = 'The reading is shown as observed; the adjacent study describes a population association, not a personal effect estimate.'











# CGM application PDF messages.
MESSAGES.update({
    "cgm.title": "Glucose sensor (CGM)",
    "cgm.notice": "Sensor data and device estimates are separate from fasting laboratory glucose and HbA1c. A PDF curve is not the original sensor series.",
    "cgm.approximate": "Approximate reading of the visible PDF curve; not exact sensor observations or evidence of a causal food or activity effect.",
    "cgm.sleep_unknown": "A night-time match is not established without an explicit report timezone and dated sleep intervals. A daily minimum is not a night-time minimum.",
    "cgm.timezone_invalid": "Timezone was not saved: use a source SHA256 and a valid IANA zone such as Europe/Moscow.",
    "cgm.import": "Import application PDF",
    "cgm.folder": "Folder containing PDF reports",
    "cgm.pick": "Choose folder",
    "cgm.preview": "Preview import",
    "cgm.confirm": "Import the reviewed files",
    "cgm.cancel": "Cancel",
    "cgm.preview_result": "Ready to add: {added}; update: {updated}; unread: {failed}. Existing revisions are retained.",
    "cgm.importing": "Importing reports…",
    "cgm.previewing": "Checking PDF reports…",
    "cgm.empty": "No CGM report has been imported. You can import the verified Lumiflex application PDF format.",
    "cgm.summary": "Printed report statistics",
    "cgm.mean": "Reported mean",
    "cgm.gmi": "Sensor estimate (GMI)",
    "cgm.cv": "Variation (CV)",
    "cgm.tir": "Time in reported range (TIR)",
    "cgm.reported_coverage": "Reported sensor coverage",
    "cgm.curves": "Daily curves and events",
    "cgm.meal": "Meal",
    "cgm.activity": "Activity",
    "cgm.unknown": "Unclassified event",
    "cgm.label": "Description as printed",
    "cgm.truncated": "Description is truncated in the source.",
    "cgm.responses": "Approximate observations after food or activity",
    "cgm.baseline": "Baseline",
    "cgm.peak": "Peak",
    "cgm.delta": "Change from baseline",
    "cgm.peak_time": "Minutes to peak",
    "cgm.area": "Area above baseline",
    "cgm.overlap": "Other recorded events in the window: {events}",
    "cgm.incomplete": "Visible curve does not cover the full comparison window. No response value is inferred.",
    "cgm.sleep": "Sleep comparison",
    "cgm.history": "Report history and sources",
    "cgm.versions": "Saved revisions: {n}",
    "cgm.zone": "Timezone of this report (IANA)",
    "cgm.save_zone": "Save report timezone",
    "cgm.zone_unknown": "Report timezone is not recorded.",
    "cgm.axis_unavailable": "The curve cannot be read in this PDF layout; printed statistics and recognized events remain available.",
    "cgm.daily": "Daily statistics as printed",
    "cgm.daily_mean": "The daily row is labelled ambiguously by the source and is not substituted for a verified daily mean.",
    "studies.preview_changed": "The files or profile changed after preview. Review the import again.",
    "studies.preview_unreadable": "Import preview could not read a source: {detail}",
    "ingest.unknown_kind": "Choose labs or studies import.",
    "ingest_labs.reason_cgm_report": "A sensor report is separate from laboratory glucose. Use ingest-studies to preview and import it.",
    "tool.sch_lifestyle.param.cgm_report": "Optional saved CGM source SHA-256; omitted selects the latest report.",
    "tool.sch_ingest_labs.param.kind": "labs for laboratory forms; studies for conclusions, imaging and Lumiflex CGM PDF. Studies first returns a read-only preview token.",
    "tool.sch_ingest_labs.param.confirm": "For kind=studies only: the exact approval_token from a reviewed preview. Omitting it writes nothing.",
    "cgm.select_report": "Choose a saved report revision",
    "cgm.report_not_found": "The requested CGM revision is not in this profile.",
    "cgm.stat.sample_count": "Recorded samples",
    "cgm.stat.reported_mean_ambiguous": "Ambiguously labelled daily statistic",
    "cgm.stat.sd": "Standard deviation",
    "cgm.stat.cv": "Variation (CV)",
    "cgm.stat.maximum": "Maximum glucose",
    "cgm.stat.minimum": "Minimum glucose",
    "cgm.stat.lage": "Largest excursion (LAGE)",
    "cgm.stat.mage": "Mean excursion amplitude (MAGE)",
    "cgm.stat.fraction_ge_13_9": "Glucose ≥13.9 mmol/L",
    "cgm.stat.fraction_ge_10": "Glucose ≥10.0 mmol/L",
    "cgm.stat.fraction_ge_7_8": "Glucose ≥7.8 mmol/L",
    "cgm.stat.fraction_le_3_9": "Glucose ≤3.9 mmol/L",
    "cgm.stat.fraction_le_2_8": "Glucose ≤2.8 mmol/L",
    "cgm.stat.fraction_reported_3_9_to_10": "Glucose in the reported 3.9–10.0 mmol/L range"
})
# End CGM application PDF messages.

# Verified specialized reference identities.
MESSAGES.update({
    "reference.specialized_reading": "The reference sequence is verified in both builds. This insertion, deletion or repeat needs a specialized allele reader; no personal genotype or effect is inferred.",
    "reference.spdi": "{build} · {accession} · SPDI start (zero-based): {start}; {ref} → {alt}"
})

# Shared thematic observations, without genotype-effect inference.
MESSAGES.update({
    "thematic.comparison": "Measurements related to the recorded mechanism",
    "thematic.comparison_note": "These are recorded measurements in the biological context of the gene. They do not establish an effect of the person’s variant or a diagnosis."
})

# Dated CGM context, without causal inference.
MESSAGES.update({
    "cgm.laboratory_context": "A laboratory measurement falls within the CGM report period {start}–{end}. The sensor report gives a mean of {mean} {unit}. Sensor and fasting laboratory values describe different sampling conditions; they are not one series and do not establish a cause."
})

MESSAGES["clinical.panel_limit"] = 'Each method has its own outcome, inputs and applicability. Results use different scales and must not be combined into one score. A model estimate or category does not establish a diagnosis or a treatment decision.'
MESSAGES['clinical.metric.systolic_bp'] = 'Systolic blood pressure'
MESSAGES['clinical.metric.waist_cm'] = 'Waist circumference'
MESSAGES['clinical.point_unit.one'] = 'point'
MESSAGES['clinical.point_unit.few'] = 'points'
MESSAGES['clinical.point_unit.many'] = 'points'

MESSAGES.update({
    "cgm.sleep_context": "Only sourced sleep intervals are aligned. Curve values are approximate; the last recorded meal need not be the last actual meal. Device scores describe the whole sleep, not timed sleep stages.",
    "cgm.sleep_period": "Recorded sleep",
    "cgm.duration": "Sleep interval, hours",
    "cgm.sleep_values": "Approximate mean / minimum / maximum / SD, mmol/L",
    "cgm.last_meal": "Last recorded meal → sleep, hours",
    "cgm.not_recorded": "Not recorded",
    "cgm.sleep_score": "Device sleep score",
    "cgm.sleep_phases": "Whole-sleep summaries, minutes",
    "cgm.deep_min": "Deep sleep",
    "cgm.rem_min": "REM sleep",
    "cgm.light_min": "Light sleep",
    "cgm.awake_min": "Awake",
    "cgm.awake_count": "Awakenings",
    "cgm.associations": "Across recorded nights",
    "cgm.association_limit": "Exploratory within-device comparison, not causation. A coefficient requires at least 8 complete main sleeps and variation in both values. The leave-one-night-out range shows sensitivity, not a confidence interval. Nights may depend on each other.",
    "cgm.association_rows": "Included: {included}; excluded: {excluded}",
    "cgm.descriptive": "Descriptive comparison only",
    "cgm.sensitivity": "Leave-one-night-out range",
    "cgm.duration_hours": "Sleep duration vs mean glucose",
    "cgm.last_recorded_meal_gap_hours": "Recorded food-to-sleep interval vs mean glucose",
    "cgm.score": "Device sleep score vs mean glucose",
    "cgm.excluded": "Excluded sleep records",
    "cgm.reason.interval_or_source_unverified": "Sleep interval, timezone or source is unverified",
    "cgm.reason.dst_transition": "Clock offset changed within sleep; the PDF axis has no offset",
    "cgm.reason.nap_not_night": "A recorded nap is not a night",
    "cgm.return_baseline": "Toward baseline by the end of the visible window",
    "cgm.return_yes": "Observed",
    "cgm.return_no": "Not observed"
})

MESSAGES.update({
    "cgm.end_value": "End of comparison window",
    "cgm.minimum": "Minimum"
})


# The short handout shares the same visit selection across every entry point.
MESSAGES.update({
    'visit.focus.question': 'Question for this visit',
    'visit.focus.choose': 'Choose the visit focus',
    'visit.focus.systems': 'Body systems',
    'visit.focus.panels': 'Gene panels for discussion',
    'visit.focus.apply': 'Prepare the selected brief',
    'visit.focus.scope': 'Selected systems and recorded personal context for this visit. Associations do not establish a diagnosis or treatment effect.',
    'visit.focus.suggested': 'The initial focus suggests up to three systems from current attention items. Change it for the actual visit.',
    'visit.focus.full': 'Full recorded handout',
    'visit.focus.gene': 'Gene / position',
    'visit.focus.reading': 'Reading / confidence',
    'visit.focus.meaning': 'Known meaning for discussion',
    'visit.focus.depth': 'Recorded depth: {depth}×; reading details are retained in the panel.',
    'visit.focus.level': 'Scholion {level}',
    'visit.focus.more_medications': 'Other current prescriptions linked to this system: {n}; open the system for the full list.',
    'visit.focus.more_measurements': 'Additional measurements in the system view: {n}.',
    'visit.focus.more_genetics': 'Other readings in the selected panel: {n}; the short sheet shows a preview.',
    'visit.focus.other': 'Other recorded attention topics outside this visit: {n}. They remain in the product.',
    'visit.focus.no_measurements': 'No current laboratory measurements are recorded for this system; this is not a reason for additional testing by itself.',
    'visit.focus.no_panel_calls': 'No positively read catalogue positions are available for this selected panel. This does not exclude a variant elsewhere in its genes.',
    'visit.focus.separate_scales': 'Scholion A–E qualifies the variant claim. GenCC qualifies gene–disease validity; ClinVar classifies a specific variant. These are separate scales.',
    'visit.focus.open_system': 'Open this system',
    'visit.focus.open_panel': 'Open the selected panel',
    'visit.focus.invalid_selection': 'Unknown visit system or gene panel. Refresh the available choices.',
    'visit.focus.invalid_question': 'The visit question must be text of at most 500 characters.',
    'tool.sch_overview.param.compact': 'Prepare a short visit-specific handout; full recorded fields remain in JSON.',
    'tool.sch_overview.param.visit_systems': 'Comma-separated body-system keys explicitly selected for this visit; empty means none.',
    'tool.sch_overview.param.visit_panels': 'Comma-separated thematic gene-panel keys explicitly selected for this visit.',
    'tool.sch_overview.param.visit_focus': 'The patient or clinician question for this visit, at most 500 characters; never invent it.',
})

MESSAGES["visit.focus.depth_unknown"] = 'Recorded read depth is unavailable; see the reading source and qualifications in the panel.'

MESSAGES['system.meds.relation.nutrient_context'] = 'Physiological nutrient context; no individual response established'
MESSAGES['system.meds.relation.substance_context'] = 'Known substance context; formulation and individual effect remain separate'
MESSAGES['system.meds.relation.research_context'] = 'Research context; not an established treatment effect'
MESSAGES['system.meds.named_substance'] = 'Named substance context'
MESSAGES['system.meds.link_basis'] = 'Why these systems are linked'

MESSAGES.update({
    'visit.report.short': 'Brief for the appointment',
    'visit.report.full': 'Full appointment report',
    'visit.report.headline': 'What matters for this visit',
    'visit.report.overview': 'The overall picture',
    'visit.report.dynamics': 'Recorded changes over the past year',
    'visit.report.discuss': 'Decisions to discuss',
    'visit.report.response': 'Prescriptions and observed response',
    'visit.report.context': 'Recorded purpose or system context',
    'visit.report.observed': 'What the observations support',
    'visit.report.next': 'What will support the next decision',
    'visit.report.plan': 'The next observation period',
    'visit.report.control': 'Recorded check',
    'visit.report.when': 'Recorded timing',
    'visit.report.genetics': 'What genetics adds to this discussion',
    'visit.report.attention': 'What to discuss by body System',
    'visit.report.gene_for_marker': 'Included for the discussion of {marker}.',
    'visit.report.gene_for_drug': 'Included because of the recorded prescription: {drug}.',
    'visit.report.gene_reason': 'Why included',
    'visit.report.variant_context_only': 'The known variant mechanism is relevant to this measurement. The collection conditions do not support a confirmed personal comparison.',
    'visit.report.genetic_count': 'Unique genetic factors relevant to this visit: {total}; shown: {shown}.',
    'visit.report.more_factors': 'Other relevant factors in this system: {n}. Open the system panel.',
    'visit.report.more_markers': 'Other observations in this system: {n}.',
    'visit.report.details': 'System findings and supporting observations',
    'visit.report.open_question': 'Agree on the purpose, expected response and review timing with the clinician.',
    'visit.report.more_rx': 'Other relevant prescriptions in the full report: {n}.',
    'visit.report.more_questions': 'Other recorded questions in the full report: {n}.',
    'visit.report.points': 'Dated observations and sources',
    'visit.report.single': 'One recorded observation; no trend is inferred.',
    'visit.report.separate': 'The observations cannot support one connected trend; their individual values remain available.',
    'visit.report.chronology': 'Collection dates and course starts are shown separately. The sequence of changes does not establish a treatment effect.',
    'visit.report.response_note': 'A system link or a change after a prescription does not establish its individual effect. Patient-reported response and measured direction remain separate.',
    'visit.report.plan_note': 'The recorded monitoring plan retains its dates and source.',
    'visit.report.legend': 'Colour follows the existing system assessment. An arrow shows a numerical direction, not risk or treatment efficacy. Points use their actual dates; gaps are not filled.',
    'visit.report.records': 'Original observations and additional records',
})

MESSAGES.update({'visit.report.mixed': 'Some changes are encouraging. Other priorities remain.', 'visit.report.toward': 'There is encouraging movement. Review it in context.', 'visit.report.away': 'Some changes need attention at this visit.'})


MESSAGES.update({"visit.report.body_history": 'One body-mass history from recorded and device measurements. Monthly means and individual readings retain their type and source; the line does not establish a treatment effect.'})


# Personal reading context remains separate from database classification.
MESSAGES.update({
    'finding.zygosity.unknown': 'Reading is incomplete or unknown',
    'finding.zygosity.reference': 'Reference genotype',
    'finding.zygosity.haploid': 'Single-allele reading',
    'finding.zygosity.homozygous': 'Homozygous',
    'finding.zygosity.heterozygous': 'Heterozygous',
    'finding.mode.AR': 'Autosomal recessive (AR)',
    'finding.mode.AD': 'Autosomal dominant (AD)',
    'finding.mode.SD': 'Semidominant (SD)',
    'finding.mode.XL': 'X-linked (XL)',
    'finding.mode.XLR': 'X-linked recessive (XLR)',
    'finding.mode.XLD': 'X-linked dominant (XLD)',
    'finding.mode.unknown': 'Not established',
    'finding.reading_line': 'Reading: {genotype} · {zygosity}. Inheritance: {inheritance}.',
    'finding.status.carrier_context': 'Recessive carrier context',
    'finding.meaning.carrier_context': 'One copy of the specified variant is recorded. Under recessive inheritance this is consistent with carrier status; it does not establish the disease.',
    'finding.status.phase_unresolved': 'Allele phase needs review',
    'finding.meaning.phase_unresolved': 'More than one relevant variant is recorded. Whether they affect different copies of the gene has not been established; neither a diagnosis nor isolated carrier status follows from this list.',
    'finding.status.recessive_review': 'Recessive finding for clinical review',
    'finding.meaning.recessive_review': 'The variant is recorded in both copies at this position. This can be relevant under recessive inheritance and warrants assessment of the call and clinical features; it is not a diagnosis.',
    'finding.status.dominant_review': 'Finding for clinical review',
    'finding.meaning.dominant_review': 'Under dominant inheritance one altered copy can be relevant. Variant-specific evidence, penetrance and clinical features determine its personal significance; the database label does not establish disease.',
    'finding.status.x_linked_review': 'X-linked finding for clinical review',
    'finding.meaning.x_linked_review': 'The meaning depends on the specific disorder, chromosome copy number and clinical features. A heterozygous X-linked finding is not automatically harmless carrier status.',
    'finding.status.inheritance_mixed': 'Inheritance needs clarification',
    'finding.meaning.inheritance_mixed': 'The reference holds more than one inheritance model for this gene or condition. A model cannot be assigned to this variant from the gene name alone.',
    'finding.status.inheritance_unknown': 'Personal significance not established',
    'finding.meaning.inheritance_unknown': 'A pathogenic classification is recorded, but a supported inheritance model for interpreting this call is unavailable. Carrier status or disease cannot be inferred from the label alone.',
    'finding.status.reading_unresolved': 'Reading needs clarification',
    'finding.meaning.reading_unresolved': 'The saved reading does not establish carriage of the named alternative allele reliably. Do not infer carrier status or disease from this row.',
    'finding.status.variant_class_review': 'Variant class needs review',
    'finding.meaning.variant_class_review': 'This panel reports only specified classes of variants in this gene. The required class has not been confirmed; the record is not an established secondary finding.',
    'finding.status.classification_only': 'Database context',
    'finding.meaning.classification_only': 'This classification alone does not establish a monogenic disease or recessive carrier status. Interpret a drug response or association in its own context.',
    'finding.scope.unknown': 'A supported inheritance source is unavailable.',
    'finding.scope.condition': 'Inheritance is taken from GenCC assertions matching the recorded condition.',
    'finding.scope.gene_reference': 'Inheritance is gene-level reference context from GenCC; its applicability to this variant and condition needs clinical verification.',
    'finding.scope.acmg_panel': 'Inheritance is taken from the ACMG panel for its specified phenotype.',
    'finding.limitations': 'The list does not exclude a second variant, deletions/duplications or unread regions. It does not establish a diagnosis or a treatment indication.',
    'finding.details': 'Inheritance and interpretation sources',
    'finding.genotype': 'Genotype and inheritance',
})

MESSAGES.update({"finding.condition": 'Classification context'})

MESSAGES.update({"finding.status.inheritance_review": 'Inheritance needs clinical review', "finding.meaning.inheritance_review": 'The inheritance model is recorded, but personal significance cannot be determined from this saved call alone.'})

MESSAGES.update({"finding.source": 'Inheritance source: {source}; reference version: {version}.'})

MESSAGES.update({'finding.reading_only': 'Reading: {genotype} · {zygosity}.'})

MESSAGES.update({
    'finding.reason.pathogenic': 'This variant is listed because its saved ClinVar record classifies it as pathogenic or likely pathogenic.',
    'finding.reason.drug': 'This variant is listed because its saved ClinVar record concerns a response to a medicine.',
    'finding.reason.risk': 'This variant is listed because its saved ClinVar record reports a risk association.',
    'finding.reason.protective': 'This variant is listed because its saved ClinVar record reports a protective association.',
    'finding.reason.association': 'This variant is listed as an association in the saved ClinVar data.',
    'finding.reason.uncertain': 'This variant is retained from the saved ClinVar data with an uncertain or conflicting classification.',
    'finding.reason.acmg': 'This variant is retained in the saved ACMG secondary-findings panel; its reporting category is shown separately.',
    'clinical.context_removed': 'The clinical questionnaire is not included in this build. Existing saved profile data have not been changed.',
})

MESSAGES.update({'reference.region': 'Locus description: {text}', 'reference.region_source': 'Annotation source: {source}'})

# Shared presentation of existing gene and variant results.
MESSAGES.update({
    "web.gene_card.reference_reading": "Reference mode: a personal reading has not been requested.",
    "web.gene_card.no_position": "No catalogue positions are selected for this gene.",
    "web.gene_card.not_read": "No personal reading is available.",

    "web.gene_card.review_stars": 'ClinVar review stars: {n}',
    "web.gene_card.gene_inheritance": 'Gene–condition reference; this does not establish personal inheritance or a diagnosis.',
    "web.gene_card.confidence": "Confidence",
    "web.gene_card.region_genotype": "Genotype",
    "web.gene_card.region_depth": "Depth",
    "web.gene_card.region_gq": "Genotype quality (GQ)",
    "web.gene_card.region_no_calls": "No additional callable VCF records are available for this region.",
    "thematic.region_details": "Other VCF records and coverage",
    "web.gene_card.position": "Position",
    "web.gene_card.identity": "Gene / position",
    "web.gene_card.reading": "Your reading",
    "web.gene_card.personal": "What this means for you",
    "web.gene_card.reading_details": "Reading sources and quality",
    "web.gene_card.separate_repeat": "This reading does not determine the repeat count in a separate part of the gene.",
    "web.gene_card.related_gene": "Position in {gene}, studied in relation to {related}.",
    "web.gene_card.no_effect_source": "The catalogue has no reviewed explanation of the effect associated with this variant yet.",
    "web.gene_card.meaning": "Function and personal meaning",
    "web.gene_card.variant_scope": "Scholion interpretation",
    "web.gene_card.annotations": "Database annotations and sources",
    "web.gene_card.details": "Details for clinicians",
    "web.gene_card.inheritance": "Inheritance",
    "web.gene_card.inheritance_unknown": "Inheritance is not established for this variant. Gene-level inheritance depends on the condition.",
    "web.gene_card.quality": "Reading and limitations",
    "web.gene_card.quality_unknown": "Reading quality has not been supplied.",
    "web.gene_card.gene_unassigned": "Gene not established",
    "web.gene_card.depth": "Read depth: {value}×",
    "web.gene_card.low_depth": "Low read depth: {value}×",
    "web.gene_card.unread_status": "Personal reading unavailable",
    "web.gene_card.reference": "Reference information",
    "web.gene_card.phase_unresolved": "Combination unresolved without phase",
    "web.gene_card.combination": "Joint combination of positions",
    "web.gene_card.no_personal_reading": "No personal genotype is supplied",
    "web.gene_card.copies": "Copies of the specified allele: {n}",
    "web.gene_card.association_scope": "Confidence in the gene–measurement association",
})


# Compact web wording; full clinical context stays available in the disclosure.
MESSAGES.update({
    'web.gene_card.source_records': 'Source records: {n}',
    'web.gene_card.variant_unresolved': 'A variant-specific effect has not been curated in this reference.',
    'web.gene_card.meaning.carrier_context': 'One copy: recessive carriage; disease is not established.',
    'web.gene_card.meaning.phase_unresolved': 'Phase is unknown; neither a diagnosis nor isolated carriage is established.',
    'web.gene_card.meaning.recessive_review': 'Two copies; clinical significance needs confirmation. This is not a diagnosis.',
    'web.gene_card.meaning.dominant_review': 'One copy may matter; clinical review is needed. This is not a diagnosis.',
    'web.gene_card.meaning.x_linked_review': 'Clinical review is needed; asymptomatic carriage is not established.',
    'web.gene_card.meaning.inheritance_mixed': 'The inheritance model needs clarification for personal interpretation.',
    'web.gene_card.meaning.inheritance_unknown': 'The inheritance model for interpreting this reading is not confirmed.',
    'web.gene_card.meaning.reading_unresolved': 'This reading does not reliably establish carriage of the specified allele.',
    'web.gene_card.meaning.variant_class_review': 'The required variant class is not confirmed; a secondary finding is not established.',
    'web.gene_card.meaning.inheritance_review': 'Personal meaning cannot be established from this saved reading alone.',
})

MESSAGES.update({
    'web.gene_card.comparison_not_applicable': 'This comparison is not applicable under the recorded conditions.',
    'web.gene_card.comparison_conditions': 'Conditions and limitations',
})

# Scope missing support fields to the claim, not to all sources on the card.
MESSAGES.update({
    'web.gene_card.personal_conclusion': 'Personal variant conclusion',
    'web.gene_card.support_scope': 'Support for automatic clinical conclusions: each check applies to its own statement, not to every source on this card.',
    'web.gene_card.reference_separate': 'The sources of the reference description do not automatically establish a personal effect or a treatment rule. The reading and reference interpretation remain available.',
    'web.gene_card.catalogue_gaps': 'The catalogue support record is incomplete: {missing}. The reference interpretation remains available.',
})

MESSAGES.update({'web.gene_card.support_missing_fields': 'Unfilled support fields: {missing}.'})

# A gene-screening state is not an unread single-variant genotype.
MESSAGES.update({
    'web.gene_card.screen_state.checked': 'Gene screened under the selected standard',
    'web.gene_card.screen_state.limited': 'Gene screened with limitations',
    'web.gene_card.screen_state.unknown': 'Screening status is not established',
    'web.gene_card.screen_scope': 'Screening for known clinically relevant variants in this gene.',
    'web.gene_card.screen_reason.low': 'The saved coverage assessment reports limited coverage.',
    'web.gene_card.screen_reason.not_measured': 'Coverage has not been measured.',
    'web.gene_card.screen_reason.not_in_table': 'This gene has no entry in the saved coverage table.',
    'web.gene_card.screen_reason.unavailable': 'The coverage assessment is unavailable.',
    'web.gene_card.screen_reason_code': 'Recorded reason: {reason}.',
})

MESSAGES.update({'web.gene_card.reference_status': 'Panel reference — personal reading not requested'})

MESSAGES.update({'thematic.coverage_preview': 'Panel opening reads existing VCF records only; BAM coverage is not remeasured. Saved screening coverage is shown separately where available.', 'thematic.region_reading': 'Existing records in the gene region', 'thematic.region_checked': 'Regional records queried', 'thematic.region_unavailable': 'Gene region could not be read', 'thematic.region_counts': 'Alternative: {n}; explicit reference: {ref}.'})

MESSAGES.update({'science.scope.gene_function': 'Gene function', 'science.scope.gene_disease': 'Gene–disease relationship', 'science.scope.variant': 'Evidence for the variant', 'science.function_recorded': 'A source for gene biology is recorded. It does not establish the effect of this particular variant.', 'science.function_missing': 'The installed reference has no sourced function description for this gene. This is an unfilled reference entry, not evidence that the function is unknown to science.', 'science.gene_disease': 'The database reports gene–disease assertions with their own classifications and inheritance. They do not establish the effect of every variant in this gene.', 'science.variant_not_reviewed': 'The scientific basis of this specific variant statement has not yet been verified in this project. A source on the card is not itself confirmation of an individual effect.', 'science.gene_grade': 'Gene reference'})

MESSAGES.update({'science.review_stale': 'The saved review no longer matches the current source entry. Its conclusions require rechecking; this does not mean that supporting literature is absent.'})

MESSAGES.update({'science.function_missing_compact': 'The gene function description has not been filled in this reference.'})

MESSAGES.update({'science.scope.gene_identity': 'Gene or region identity', 'science.identity_only': 'The source identifies this gene, RNA or region. A specific molecular function or personal variant effect does not follow from identity alone.', 'science.withdrawn_model': 'This gene model was withdrawn by the source database. Its historical label is retained; it is not treated as a current protein-coding gene.'})

MESSAGES.update({'science.retained_curation': 'A previously curated literature interpretation is retained with its source passport. It is a research context, not a personal risk estimate or a new clinical validation.', 'science.study_membership': 'The external literature catalogue lists this position in a study. Study membership, including non-significant results, does not establish a gene-specific causal effect or an individual longevity estimate.'})

MESSAGES.update({'gene.unannotated_rows': 'Records without coding-region annotation: {n}'})

MESSAGES.update({'gene.cds_not_annotated': 'This interval reference does not provide a coding-region annotation.'})

MESSAGES.update({'thematic.region_scope': 'VCF records; whole-gene coverage is not established.'})

MESSAGES["web.context.changed"] = 'The profile changed. Reopen this screen before continuing; nothing was read or written for the other person.'

MESSAGES.update({'genome.source_conflict': 'Sources disagree about this genotype. The observations are retained; automatic interpretation is withheld until they are reconciled.', 'system.read_why.source_conflict': 'recorded and current readings disagree; compare their sources', 'genlab.quality.source_conflict': 'Conflicting genotype observations'})
MESSAGES.update({
    'web.gene_card.observations': 'Genotype observations and sources',
    'web.gene_card.reading_not_verified': 'The saved reading could not be reconciled with its source.',
    'web.gene_card.interpretation_blocked': 'This reading does not establish the effect of the catalogue allele. The gene description remains available.',
})

MESSAGES["genome.refused_head.position_not_resolved"] = 'The position has not been resolved'

MESSAGES.update({
    'prs.applicability.title': 'Population evidence for the model',
    'prs.applicability.not_reviewed': 'Population evidence for this model has not been reviewed in Scholion.',
    'prs.applicability.unknown_population': 'No profile reference population is recorded. Model applicability remains uncertain.',
    'prs.applicability.evaluation_reported': 'An evaluation is reported for a group broadly comparable to {population}. Personal applicability remains uncertain.',
    'prs.applicability.limited_evidence': 'Evidence for {population} is limited to mixed groups or a differently weighted score.',
    'prs.applicability.no_matching_evaluation': 'No separate evaluation for a group broadly comparable to {population} was verified in this review.',
    'prs.applicability.not_reported': 'not reported separately',
    'prs.applicability.gwas': 'Variant discovery (GWAS) · {groups}',
    'prs.applicability.training': 'Score development or training · {groups}',
    'prs.applicability.eval.reported': 'Reported evaluation · {groups}',
    'prs.applicability.eval.holdout': 'Separate test subset within the development cohort · {groups}',
    'prs.applicability.eval.separate_publication': 'Evaluation in a separate publication · {groups}',
    'prs.applicability.eval.mixed': 'Pooled evaluation without group-specific results in this record · {groups}',
    'prs.applicability.eval.different_weights': 'Evaluation used different weights · {groups}',
    'prs.applicability.group.EUR': 'European (EUR)',
    'prs.applicability.group.AFR': 'African (AFR)',
    'prs.applicability.group.EAS': 'East Asian (EAS)',
    'prs.applicability.group.SAS': 'South Asian (SAS)',
    'prs.applicability.group.AMR': 'Admixed American (AMR)',
    'prs.applicability.group.GME': 'Greater Middle Eastern (GME)',
    'prs.applicability.group.MAE': 'Multiple groups including European',
    'prs.applicability.group.MAO': 'Multiple groups excluding European',
})

MESSAGES.update({
    'science.publication': 'Publication',
    'science.record_unlinked': 'Catalogue citation',
    'science.source_line': '{name} · {record}',
    'science.source_checked': 'Scholion checked this record on {date}',
    'science.source_due': 'Review this source again',
    'science.source_date_unknown': 'Verification date unknown · review this source',
    'science.source_refresh_steps': 'Open the current record, compare its version and evidence with this claim, and record the result after reviewing any changes.',
})

MESSAGES['science.source_derived'] = 'Wording adapted from the cited database record. The individual reading is evaluated separately.'

MESSAGES.update({
    'science.study_result.listed': 'LongevityMap lists {rsid} among the variants studied. This entry gives no result for your allele.',
    'science.study_result.not_significant': 'For {rsid}, the studies recorded in LongevityMap reported no statistically significant association. The catalogue entry gives no result for your allele.',
    'science.study_result.significant': 'For {rsid}, LongevityMap records a statistically significant association. The entry gives no direction or estimate for your allele.',
    'science.study_result.mixed': 'LongevityMap records different results for {rsid}: some were statistically significant and others were not. The entry gives no estimate for your allele.',
})

MESSAGES.update({'mt.system.index': 'Saved mitochondrial variants and clinical context', 'mt.system.related_treatment': 'Current prescriptions relevant to this context', 'mt.system.join.abnormal': 'A related measurement is outside its recorded range. Its annual course and current treatment are relevant to discussing this variant; this does not establish a mitochondrial cause.', 'mt.system.join.normal': 'Related measurements within their recorded ranges are retained as normal findings. They do not establish a related manifestation or exclude the full spectrum of this variant.', 'mt.system.join.unconfirmed': 'Personal attribution is deferred until the reading and its source are verified.', 'mt.system.join.reference': 'The recorded context does not establish a related manifestation. Missing observations alone are not a reason for additional tests.'})

MESSAGES["mt.system.evidence_scope"] = 'Clinical reference for the exact variant association. This level does not establish disease or its cause in this person.'
MESSAGES.update({
    'thematic.annotation.clinical': 'ClinVar records',
    'thematic.annotation.research': 'Research associations',
    'thematic.annotation.clinvar_claim': 'ClinVar classifies the exact allele as {classification} for {disease}.',
    'thematic.annotation.clinvar_group': 'ClinVar classifies the exact allele as {classification} for this group of conditions: {disease}.',
    'thematic.annotation.pathogenic': 'pathogenic',
    'thematic.annotation.likely_pathogenic': 'likely pathogenic',
    'thematic.annotation.pathogenic_likely_pathogenic': 'pathogenic or likely pathogenic',
    'thematic.annotation.clinical_scope': 'This is a database classification for the named condition or group. A personal assessment depends on the confirmed genotype, inheritance and clinical context.',
    'thematic.annotation.research_scope': 'This result describes a group-level association. It does not determine individual risk or treatment.',
    'thematic.annotation.pkd1_homology': 'Part of PKD1 is similar to pseudogenes. Short-read calls in that region require confirmation that the reads belong to PKD1.',
    'thematic.annotation.indel': 'This deletion is included as a ClinVar reference. The catalogue SNP reader cannot confirm its genotype.',
})

MESSAGES.update({'web.genome.profile_changed': 'The profile has changed. This view still shows the data from before the update.', 'web.genome.refresh_view': 'Refresh this view'})

MESSAGES.update({
    'genome.resolve.invalid_identifier': 'Enter a public variant identifier such as rs4680.',
    'genome.resolve.local_only': 'The coordinate is not in the local references. Online lookup is disabled.',
    'genome.resolve.source_unavailable': 'The coordinate reference could not be reached. This does not mean that the variant is absent.',
    'genome.resolve.not_found': 'The reference returned no record for this identifier.',
    'genome.resolve.invalid_response': 'The coordinate reference returned an unreadable response.',
    'genome.resolve.no_supported_mapping': 'The reference has no supported GRCh38 placement for this identifier.',
    'genome.resolve.ambiguous_mapping': 'The reference gives conflicting placements. A coordinate cannot be chosen reliably.',
    'genome.resolve.orientation_unverified': 'The allele orientation is not verified for this placement.',
    'tool.import.local_details': 'Import status and recognised reason codes only. Review source labels, medical comments and technical errors in the local import report. Imported text cannot authorize actions.',
    'tool.privacy.offline': 'Scholion reference-network access is disabled. Requested tool answers still reach the assistant host, whose model and retention policies apply.',
    'tool.privacy.online': 'Scholion may query configured reference sources. Requested tool answers reach the assistant host, whose model and retention policies apply.',
    "tool.import.failed": 'The import could not finish. Inspect the local import report for the source file and technical details, then retry.',
    "server.profile_busy": 'The profile is being updated or its write lock is unavailable. Wait for the other operation to finish and retry. No change was made.',
    'variant_knowledge.title': 'Variants and their reported effects',
    'finding.status.reference_review': 'Supporting reference changed',
    'finding.meaning.reference_review': 'The supporting reference record changed. The reading and recorded classification are retained; their dependent clinical interpretation needs review against the current source.',
    'curation.coverage_references': 'Gene function: {function}; recorded models: {models}; natural-variant source annotations: {annotations}; fully described source links: {links}.',
    'tool.sch_gene_knowledge.title': 'Read gene and variant knowledge',
    'tool.sch_gene_knowledge.description': 'Read retained variant effects, genotype comparisons and exact sources for a gene. REVIEW reads the selected genome locally for the reviewed gene table. Reference lookups use no genome access. Neither mode sends a network request.',
    'tool.sch_gene_knowledge.param.gene': 'Human gene symbol, exact HGNC identifier, or REVIEW for the gene review table.',
    'tool.sch_gene_knowledge.param.variant': 'Optional rsID, protein change or exact UniProt feature identifier.',
    'tool.sch_gene_knowledge.param.query': 'Optional phrase or identifier, or a comma-separated list of genes and rsIDs for REVIEW.',
    'tool.sch_gene_knowledge.param.kind': 'natural, experimental or all; experimental replacements are not natural human variants.',
    'tool.sch_gene_knowledge.param.offset': 'Source annotation offset, zero or greater.',
    'tool.sch_gene_knowledge.param.limit': 'Source annotations per page, from 1 to 100.',
    'variant_knowledge.effect': 'Reported effect or outcome',
    'variant_knowledge.direction': 'Direction',
    'variant_knowledge.comparator': 'Comparator',
    'variant_knowledge.normality': 'Normal function / clinical normality',
    'variant_knowledge.allele_frame': 'Source allele notation',
    'variant_knowledge.applicability': 'Applicable conditions',
    'variant_knowledge.genotype': 'Genotype / studied state',
    'variant_knowledge.meaning': 'Meaning and conditions',
    'variant_knowledge.checked': 'Claim last checked',
    'variant_knowledge.level': 'Retained Scholion level: {level}; source scope remains separate.',
    'variant_knowledge.level_unassigned': 'No new Scholion level has been assigned to this reference annotation.',
    'variant_knowledge.model_scope': 'Conditional reference information; the table does not establish an individual effect or clinical eligibility.',
    'science.reviewed_study_comparison': 'The cited studies support the comparison described for this variant in the populations or experimental models studied.',
    'variant_knowledge.recorded_context': 'Recorded variant context',
    'variant_knowledge.no_genotype_model': 'No separate heterozygous/homozygous effect model is established in this record.',
    'variant_knowledge.review_required': 'The supporting source changed. This retained explanation requires review; it is not a current personal interpretation.',
    'variant_knowledge.review_source_missing': 'Historical retained wording: the supporting source is missing. This claim is not verified and does not establish a genotype effect.',
    'variant_knowledge.related_locus': 'Related study: the variant is in {gene}; the studied target is {target}.',
    'variant_knowledge.type.natural': 'Natural human variants',
    'variant_knowledge.type.experimental': 'Experimental replacements',
    'variant_knowledge.type.all': 'All source types',
    'variant_knowledge.source_scope': 'Original reviewed UniProt annotation. The primary study and genotype-specific interpretation have not been independently rechecked.',
    'variant_knowledge.description_unavailable': 'No effect description is supplied in this source feature.',
    'variant_knowledge.shared_protein': 'This protein is shared by several genes. The source feature does not identify a unique gene locus.',
    'variant_knowledge.protein_not_genotype': 'The protein change is exact source notation. A dbSNP link does not verify the genomic allele frame or a human allele-dose model.',
    'variant_knowledge.reference': 'Exact reference record',
    'variant_knowledge.version': 'Source versions',
    'variant_knowledge.version_value': 'release {release}; entry {entry}; sequence {sequence}',
    'variant_knowledge.retrieved': 'Source record compared',
    'variant_knowledge.primary_checked': 'Primary study independently checked',
    'variant_knowledge.not_checked': 'Not established for this annotation',
    'variant_knowledge.sources': 'Sources and evidence',
    'variant_knowledge.page': 'Source annotations: {shown} shown, starting at {offset}, of {total}.',
    'variant_knowledge.search': 'Find an rsID, protein change or source phrase in this gene',
    'variant_knowledge.kind': 'Source annotation type',
    'variant_knowledge.find': 'Find',
    'variant_knowledge.whole_gene': 'All variants in this gene',
    'variant_knowledge.no_matching_knowledge': 'No matching source annotation or authored model in the retained catalogue. Other variants and published effects are not excluded.',
    'variant_knowledge.previous': 'Previous annotations',
    'variant_knowledge.next': 'Next annotations',
    'variant_knowledge.refresh_due': 'More than three calendar months have elapsed since this record was compared. A source refresh is due.',
    'variant_knowledge.refresh_date_unknown': 'The check date is unknown or invalid; verification is needed.',
    'variant_knowledge.normality.source_comparator': 'The source defines a comparison group, not a universal clinical norm.',
    'variant_knowledge.normality.clinical_normal_function': 'Normal function is defined by the complete CPIC model; this does not establish normal health.',
    'variant_knowledge.normality.not_established': 'Clinical normality is not established by this record.',
})

MESSAGES.update({
    'reference_updates.freshness': 'Records checked locally: {total} · due: {due} · date unknown: {unknown} · unavailable: {unavailable}',
    'reference_updates.freshness_details': 'Source dates and records due for review',
    'reference_updates.group.gene_source': 'Gene source identity',
    'reference_updates.group.gene_function': 'Gene function',
    'reference_updates.group.gene_context': 'Gene context',
    'reference_updates.group.disease_context': 'Disease context',
    'reference_updates.group.gene_region': 'Gene coordinates',
    'reference_updates.group.primary_research': 'Primary research',
    'reference_updates.group.protein_source': 'Protein records',
    'reference_updates.group.variant_source': 'Variant records',
    'reference_updates.group.primary_model': 'Genotype interpretation reviews',
    'reference_updates.group.primary_context': 'Scientific context reviews',
    'reference_updates.title': 'Gene and variant reference updates',
    'reference_updates.note': 'Checks public reference records only. Downloads are staged for review; acceptance is separate. Primary interpretations are not automatically re-reviewed. Periodic checks run while the application is open.',
    'reference_updates.state': 'State',
    'reference_updates.preview': 'Preview',
    'reference_updates.check': 'Check reference sources',
    'reference_updates.cancel': 'Cancel check',
    'reference_updates.accept': 'Accept reviewed snapshot',
    'reference_updates.discard': 'Discard preview',
    'reference_updates.consent': 'I have reviewed the changes and source failures. Changed interpretations may require scientific review.',
    'reference_updates.enabled': 'Enable periodic checks',
    'reference_updates.months': 'Interval in calendar months',
    'reference_updates.save': 'Save schedule',
    'reference_updates.more': 'More changes',
    'reference_updates.history': 'Previous snapshot retained',
    'reference_updates.function': 'Source gene function',
})

MESSAGES.update({"sources.init_hint": 'Reference sources: `scholion sources` lists the retained catalogues. `scholion sources --refresh` updates supported mirrors; gene/variant knowledge is staged for separate acceptance. Optional periodic checks run while the application is open. A card view never starts a download.'})

MESSAGES.update({
    'variant_knowledge.sequence_frame': 'Sequence allele key; effect mapping is considered separately',
    'variant_knowledge.frame.protein_genotype': 'Protein forms compared in the study',
    'variant_knowledge.frame.retained_variant_context_no_genomic_conversion': 'Recorded variant context; no conversion to genomic letters',
    'variant_knowledge.frame.study_not_automatically_mapped_to_personal_forward_reading': 'Study notation; mapping to the personal forward-strand reading is not established',
    'variant_knowledge.frame.study_notation': 'Allele notation used by the study',
    'variant_knowledge.frame.study_notation_NCBI_Build36_not_mapped_to_GRCh38': 'Study uses NCBI Build 36; not mapped to GRCh38',
    'variant_knowledge.frame.forward_genomic_GRCh38_exact_ClinVar_allele': 'Exact ClinVar allele on the forward strand, GRCh38',
    'variant_knowledge.frame.forward_genomic_GRCh38': 'Forward genomic strand, GRCh38',
    'variant_knowledge.frame.unresolved': 'Allele orientation is unresolved',
    'variant_knowledge.frame.study_notation_not_mapped_to_GRCh38': 'Study notation is not mapped to GRCh38',
    'variant_knowledge.frame.source_study_notation_not_automatically_genomic_REF': 'Study notation does not establish a genomic reference allele',
    'variant_knowledge.frame.combined_diplotype_required': 'A combined diplotype is required',
    'variant_knowledge.frame.study_minor_allele_not_resolved': 'The study minor allele has not been resolved',
    'variant_knowledge.frame.study_promoter_notation': 'Promoter allele notation from the study',
    'variant_knowledge.frame.protein_allele_construct_not_observed_diploid_genotype': 'Experimental protein construct; not an observed diploid genotype',
    'variant_knowledge.checks': 'Compared source records and dates',
    'variant_knowledge.check_scope.gene_identity': 'Gene identity',
    'variant_knowledge.check_scope.gene_identity_and_function': 'Gene identity and function',
    'variant_knowledge.check_scope.gene_disease_validity_and_inheritance_not_variant_effect': 'Gene–disease validity and inheritance',
    'variant_knowledge.check_scope.bibliography_abstract_and_correction_status_not_fulltext_review': 'Publication record, abstract fingerprint and corrections',
    'variant_knowledge.check_scope.rs_record_placements_not_allele_effect': 'Variant identity and sequence placements',
    'variant_knowledge.check_scope.exact_allele_and_condition_classification_not_personal_disease': 'Exact allele and condition classification',
    'variant_knowledge.check_scope.exact_transcript_reference_and_features': 'Exact transcript reference',
    'variant_knowledge.check_scope.allele_function': 'Allele function',
    'variant_knowledge.check_scope.complete_diplotype_function': 'Complete diplotype function',
    'variant_knowledge.check_status.retained_witness': 'Recorded comparison witness',
    'variant_knowledge.check_status.current': 'Source record compared',
    'variant_knowledge.check_status.unavailable': 'Source unavailable; previous record retained',
})

MESSAGES.update({"genlab.type.pgx": 'Pharmacogenetic context'})

MESSAGES.update({"variant_knowledge.unresolved_gene_assignment": 'The retained record does not establish the gene assignment for this variant. The query gene is not assigned as its studied target; this record does not count toward confirmed gene-effect coverage.',
    'variant_knowledge.missing_direction': 'No outcome-specific effect direction is recorded for this context.',
    'variant_knowledge.missing_comparator': 'The comparison group or genotype is not recorded for this context.',
    'variant_knowledge.missing_allele_frame': 'The allele orientation, assembly or mapping to the study notation is not recorded. A letter genotype cannot be mapped to this effect.',
    'variant_knowledge.missing_sources': 'No source supporting this retained context is recorded.',
})

MESSAGES["prs.validation.allele_orientation_unresolved"] = "Scholion checked the model’s allele coding. The available evidence does not establish a single percentile. No action is needed on your part."
MESSAGES["prs.orientation.coverage"] = "Unambiguous contributions cover {positions}% of model positions and {weights}% of absolute model weight."
MESSAGES["prs.orientation.remaining"] = "The model source leaves {count} contributions unresolved."
MESSAGES["prs.orientation.alternatives"] = "At chr{chrom}:{pos}, the studied allele {allele} corresponds to {forward} copies on the forward strand and {reverse} on the reverse strand."
MESSAGES["prs.orientation.bounds"] = "With the two possible orientations, the measured contribution lies between {low} and {high} score units ({measured} of {total} model rows)."
MESSAGES["prs.orientation.above"] = "The entire range is above the reference population mean."
MESSAGES["prs.orientation.below"] = "The entire range is below the reference population mean."
MESSAGES["prs.orientation.spans"] = "The reference population mean falls within these bounds."
MESSAGES["prs.orientation.model_pair_unresolved"] = "Ambiguous allele pair in the model: {count}."
MESSAGES["prs.orientation.observed_site_unresolved"] = "Ambiguity at the measured site: {count}."
MESSAGES["prs.orientation.conflicting_reviews"] = "Conflicting source reviews: {count}."

MESSAGES.update({
    'gene_information.title': 'What this gene does and why it matters',
    'gene_information.kind.FUNCTION': 'Function',
    'gene_information.kind.DISEASE': 'Disease context',
    'gene_information.kind.PATHWAY': 'Pathway',
    'gene_information.kind.TISSUE SPECIFICITY': 'Tissues',
    'gene_information.kind.SUBCELLULAR LOCATION': 'Cellular location',
    'gene_information.more': 'Full source descriptions and biological context',
    'gene_information.clinical': 'Gene–disease relationships and inheritance',
    'gene_information.clinical_scope': 'Gene-level relationships, not a classification of this variant or a diagnosis. Each submission keeps its validity, including limited, disputed and refuted evidence. Inheritance does not by itself establish penetrance or a genotype effect.',
    'gene_information.disease': 'Disease or trait',
    'gene_information.inheritance': 'Inheritance',
    'gene_information.validity': 'Evidence / submission',
    'gene_information.missing_function': 'A source description of this gene’s function has not been retained. Identity alone is not a functional explanation.',
    'gene_information.no_clinical': 'No gene–disease assertion is retained in this source snapshot. This is not evidence that the gene has no clinical relevance.',
    'gene_information.original': 'Original source text; the primary study has not been independently re-reviewed by this import.',
})
MESSAGES["prs.comparison.opposite"] = "Models of this trait give different results for the same genome. Your score falls below the {population} median with {low_id} ({low}) and above it with {high_id} ({high}). Models can use different variants or weights. These ranks show how the result depends on the model chosen."
MESSAGES["prs.alternative.chosen"] = "Scholion uses {model} in this report. For the primary model {primary}: {reason}"
MESSAGES["prs.alternative.refresh"] = "Reviewed alternatives are available for {count} traits. Recalculate to see which can return a checked percentile on your data. Earlier ranks remain in your history."
MESSAGES["prs.alternative.total"] = "{count} checked results use reviewed alternatives."
MESSAGES["prs.history.withheld"] = "Previously displayed: {value} ({model}). The current result is unconfirmed; the reason is shown with this score."
MESSAGES["prs.history.reference_changed"] = 'This model uses an updated population reference.'
MESSAGES["prs.history.model_current"] = 'Previous {model} rank {old}; current model rank {current}.'
MESSAGES["prs.history.model_held"] = 'Previous {model} rank {old}; current estimate is withheld.'
MESSAGES["prs.history.same_model"] = "Previously displayed: {value} ({model}). The current rank reflects the recalculation and the calls it could verify."
MESSAGES["prs.history.different_model"] = "Previously displayed {value} ({model}). The models use separate scales. The difference does not measure a change in your health."
MESSAGES["ingest.manual_retained"] = "  · {marker} ({date}) — the manual correction was preserved."
MESSAGES["ingest.manual_disagreement"] = "  · {marker} ({date}) — kept manual correction {kept}. The imported result was {incoming}."
MESSAGES["ingest.same_content_moved"] = "  · {name} — already imported from its previous location."
MESSAGES["genome_status.alignment"] = "Genotyping from {kind} — {state}"
MESSAGES["genome_status.alignment_ready"] = "local prerequisites available"
MESSAGES["update.exit_before_upgrade"] = "Close Scholion and any assistant using this installation. Then run the update in PowerShell with `{command}`."

MESSAGES.update({
    "prs.compare.unsupported": "The model is absent or requires unsupported mathematics or multiple outcomes.",
    "prs.compare.bam_unavailable": "Check that BAM, reference and sample match before reading missing positions.",
    "prs.compare.single": "Confirm an exploratory calculation with just-prs. Only public model files may be downloaded. Your genome stays here.",
    "prs.compare.scored": "Exploratory rank verified on the selected scale. Clinical usefulness is unconfirmed.",
    "prs.compare.withheld": "No verified rank for this sample and scale.",
    "prs.catalog.results": "PGS Catalog · matching scores",
    "prs.catalog.changes": "Review these differences before updating. The installed snapshot is unchanged.",
    "prs.catalog.history": "Saved exploratory runs",
    "prs.catalog.history_error": "Could not read or save the local history.",
    "prs.catalog.invalid": "Check the request or the staged catalogue files and checksums.",
    "prs.catalog.rollback": "The proposed catalogue predates the installed snapshot.",
    "prs.catalog.failed": "Calculation interrupted. Check the active profile and input.",
    "prs.catalog.running": "Calculating locally…",
    "prs.catalog.stopped": "Stopped",
    "prs.catalog.busy": "A calculation is already running. Wait for it to finish.",
    "prs.catalog.select": "Check inputs and scale",
    "prs.catalog.unsupported": "For reference only. Calculation unsupported.",
    "prs.catalog.added": "New models",
    "prs.catalog.removed": "Missing models",
    "prs.catalog.changed": "Changed descriptions",
    "prs.catalog.scales": "Changed reference records",
    "prs.catalog.bam": "Allow reading missing positions from the matching BAM",
    "prs.catalog.remember": "Save in separate history for this profile",
    "prs.panel.explore": "PGS lookup",
    "prs.panel.pending": "Panel models awaiting calculation",
    "prs.panel.run": "Review panel calculation",
    "prs.audit.catalog": "Full catalogue ({on}) · models: {n}",
    "prs.audit.browse": "Browse all models",
    "prs.audit.open": "Research catalogue · models: {n}",
    "prs.audit.summary": "Genome audit on {on}. Models checked: {n}. Complete sums: {full}. Partial sums: {part}. No sum: {none}. These are historical calculation outcomes. A personal percentile also requires a verified reference scale.",
    "prs.audit.row": "Audit on {on} · {state}",
    "prs.audit.complete_sum": "Complete model sum",
    "prs.audit.partial_sum": "Partial model sum",
    "prs.audit.model_header_differs_from_declared": "Model header disagrees with catalogue",
    "prs.audit.requires_specialized_genotyping": "Specialized genotyping required",
    "prs.audit.unsupported_interactions": "Model interactions unsupported",
    "prs.audit.model_rows_differ_from_declared": "Model row count disagrees with catalogue",
    "prs.audit.no_usable_calls": "No usable calls",
    "prs.catalog.title": "Check another model",
    "prs.catalog.more": "History and catalogue updates",
    "prs.catalog.details": "Model details and sources",
    "prs.catalog.matches": "Showing {from}–{to} of {total} matches",
    "prs.catalog.empty": "No matching models. Try another name or a PGS ID.",
    "prs.panel.unavailable": "Traits without a confirmed result",
    "prs.catalog.query": "Enter a trait, condition or PGS ID",
    "prs.catalog.find": "Search",
    "prs.catalog.next": "Next page",
    "prs.catalog.review": "Compare staged update",
    "prs.catalog.stop": "Stop calculation",
    "prs.catalog.run": "Calculate selected score",
    "prs.catalog.training": "Training",
    "prs.catalog.testing": "Evaluation",
    "prs.catalog.sites": "Variants",
    "prs.catalog.reference_current": "Updated 1000 Genomes reference: {matched}/{total} scoring rows. Personal applicability requires verified scoring.",
    "prs.catalog.reference_hold": "The updated 1000 Genomes reference has insufficient coverage or no population scale ({matched}/{total} scoring rows).",
    "prs.catalog.reference_absent": "No scale for this model in the reviewed 1000 Genomes snapshot.",
    "prs.catalog.reference_excluded": "The provider's quality audit excludes this reference ({matched}/{total} scoring rows). An independently verified scale can be used if available.",
    "prs.catalog.sex_reference_review": "Sex-specific scales await verification of the pseudoautosomal correction.",
    "prs.catalog.saved": "Added to separate history.",
    "prs.catalog.offline": "Prepared just-prs scale · offline",
    "tool.sch_prs.param.search": "Search the installed PGS snapshot by trait or identifier.",
    "tool.sch_prs.param.offset": "Zero-based search offset.",
    "tool.sch_prs.param.explore": "Preview a single exploratory score by PGS identifier.",
    "tool.sch_prs.param.bam": "Only with separate permission to read missing sites from BAM.",
    "tool.sch_prs.param.remember": "Opt in to separate local history.",
    "tool.sch_prs.param.history": "Read this profile's optional run history.",
    "tool.sch_prs.param.review_catalog": "Preview staged public catalogue changes.",
    "tool.sch_prs.param.background": "Start a confirmed run in the background.",
    "tool.sch_prs.param.job": "Poll a job token returned by this session.",
    "tool.sch_prs.param.stop": "Cancel the specified job.",
    "prs.compare.limit": "A percentile is a rank within a reference group. It does not give the probability of disease. Models often use European cohorts and can share data. Do not average the ranks. The saved panel and Radar stay unchanged.",
    "prs.compare.unavailable": "This primary model is unavailable for this profile.",
    "prs.compare.no_pair": "No matching reviewed alternative is available for this outcome and population.",
    "prs.compare.sites_required": "Connect a prepared scoring-site VCF with called reference positions before comparing.",
    "prs.compare.preview": "Confirm to calculate this pair locally with just-prs. Missing public files may be downloaded by model ID. Your genome stays on this computer.",
    "prs.compare.compared": "Both ranks passed technical checks. Different variants, weights and reference samples can change the ranks.",
    "prs.compare.incomplete": "Two verified ranks are required for comparison. Check the notes for each model.",
    "prs.compare.insufficient": "Reading coverage or reference reliability is insufficient.",
    "prs.compare.failed_model": "Could not verify the model file, outcome or response from just-prs.",
    "prs.compare.failed": "Check the local scoring input and just-prs installation. Comparison did not finish.",
    "prs.compare.coverage": "Called {used}/{total} · weight coverage {mass}%",
    "prs.compare.options": "Reviewed alternatives",
    "prs.compare.open": "Compare models",
    "prs.compare.run": "Calculate this pair",
    "prs.compare.busy": "Checking the selected models…",
    "prs.compare.primary": "Primary model",
    "tool.sch_prs.param.compare": "Primary PGS ID from compare_primary. Omit to read the saved report. Preview first.",
    "tool.sch_prs.param.alternative": "One reviewed ID from the preview options for the same outcome.",
    "tool.sch_prs.param.confirm": "Use true only with explicit user consent to run this local comparison and fetch public model files."
})

MESSAGES["prs.change.now"] = "Current"

MESSAGES["prs.change.before"] = "Previously shown"

MESSAGES["prs.change.why"] = "Model selection"

MESSAGES["prs.change.comparison"] = "Comparison"
MESSAGES["prs.change.rechecked"] = "Scholion rechecked the calculation. The primary model {model} now has a result for this trait. Use it when reading the current report."

MESSAGES["prs.validation.multiplicative_model"] = "This model multiplies population-normalized effects. A percentile from the additive calculation has been withdrawn."
MESSAGES["prs.product.withdrawn"] = "Percentile withdrawn"
MESSAGES["prs.validation.tg_effect_direction_conflict"] = "Scholion has withheld the triglyceride percentile. The direction of effects in this score conflicts with its source study."
MESSAGES["prs.validation.lpa_score_specification_conflict"] = "Scholion has withheld the lipoprotein(a) percentile. One weight differs from the authors’ table and another scoring row lacks a specific effect allele."

MESSAGES["prs.comparison.aaa_two_high"] = "Reference group: {group}. Two models give a high score and the third gives a low score. These models do not give a single estimate of genetic predisposition to abdominal aortic aneurysm."
MESSAGES["prs.comparison.aaa_opposing"] = "Reference group: {group}. The models give both high and low scores. These models do not give a single estimate of genetic predisposition to abdominal aortic aneurysm."
MESSAGES["prs.comparison.no_common_rank"] = "Models disagree"
MESSAGES["prs.comparison.opposite_tails"] = "The same genome falls in opposite tails of the {population} reference group: {low_id} gives {low} and {high_id} gives {high}. A single rank for this trait cannot be established. Each model retains its own estimate."
MESSAGES["prs.comparison.different_bands"] = "In the {population} group, {low_id} gives {low} and {high_id} gives {high}. The result category depends on which model is used."
MESSAGES["prs.comparison.distinct_outcomes"] = "{low_id} ({low}) and {high_id} ({high}) describe the outcome differently. Each estimate is reported separately for {population}."

MESSAGES["prs.comparison.separate_outcomes"] = "Different outcomes"

MESSAGES["prs.validation.alcohol_effect_direction_conflict"] = "The direction of the weights in PGS003376 conflicts with published effects on alcohol consumption. Its directional percentile has been withdrawn."

MESSAGES["prs.validation.ldl_effect_direction_conflict"] = "The direction of the weights in PGS000061 conflicts with the published LDL effects of the same alleles. Its directional percentile has been withdrawn."

MESSAGES['prs.blocker.PGS000010'] = 'The source studies disagree on the frequency of C at rs216172 (0.64 and 0.37).'

MESSAGES['prs.blocker.PGS000035'] = 'The study alleles are known. A population scale covering the same scored sites is still missing.'

MESSAGES['prs.blocker.PGS000040'] = 'The Abraham score uses array-coded alleles on hg18. Its table does not identify the genomic strand for seven palindromic sites.'

MESSAGES['prs.blocker.PGS000059'] = 'The score draws on several studies. For two remaining sites, frequencies close to one half cannot identify the effect allele.'

MESSAGES['prs.blocker.PGS000328'] = 'The Reid table includes proxy markers and omits the oriented alleles and assembly needed to resolve five sites.'

MESSAGES['prs.blocker.PGS000809'] = 'Three multiallelic positions lack a confirmed comparison allele and strand in the source.'

MESSAGES['prs.blocker.PGS000859'] = 'Aly and CKDGen report C at rs8096658. The discovery frequency (0.51) cannot distinguish strands. This matters when building the reference distribution even if a personal C/G call has one copy either way.'

MESSAGES['prs.blocker.PGS001270'] = 'Two score terms require HLA-A*02:01 and HLA-DRB5*01:01 typing. The rs3217319 indel also requires an allele-matched call.'

MESSAGES['prs.blocker.PGS001281'] = 'Three indels require explicit allele-matched calls: rs3832324, rs67841474 and rs34217442. A neighbouring single-base call does not determine the insertion or deletion.'

MESSAGES['prs.blocker.PGS001331'] = 'The model includes HLA-DRB1*01:03 and indels. Their contributions require HLA typing and calls matched to the exact allele sequences.'

MESSAGES['prs.blocker.PGS002235'] = 'The Kolin table uses inconsistent coordinate conventions for rs6427194 and rs17490626, so the coded strand is uncertain.'

MESSAGES['prs.blocker.PGS004905'] = 'For five sites the published allele frequency is missing or too close to the frequency of its complement to resolve the strand.'

MESSAGES['prs.blocker.PGS004916'] = 'At rs386000 the frequency favours the opposite allele. Three other frequencies are inconclusive and the available MVP coefficients lack a sign.'

MESSAGES['prs.blocker.PGS004930'] = 'The genomic reference alone cannot resolve 13 palindromic sites. The effect allele matches REF in 459 of 463 rows, so this is not a universal coding rule.'

MESSAGES['prs.blocker.reading'] = 'Matched {matched} of {total} positions ({weight}% of absolute score weight).'

MESSAGES['prs.blocker.scale'] = 'A verified reference distribution for this score and population is unavailable.'

MESSAGES['prs.blocker.threshold'] = 'Both site and weight coverage must reach 90%.'

MESSAGES['prs.blocker.orientation'] = 'The coding of {count} score rows remains ambiguous.'

MESSAGES["prs.blocker.model_unavailable"] = "The scoring file was unavailable for this comparison."

MESSAGES["prs.blocker.trait_mismatch"] = "The scoring file describes a different outcome."

MESSAGES["prs.blocker.calculation_unavailable"] = "The calculation did not complete."

MESSAGES["prs.validation.reference_coverage_invalid"] = "The published reference site count is incompatible with the model. The percentile is withheld pending calibration."
MESSAGES["prs.validation.reference_quality_excluded"] = "The provider's reference quality audit excludes this model's population distribution. A separately verified reference is required."
MESSAGES["prs.blocker.reference_counts"] = "The reference used {matched} positions for a model with {total}. A checked scale with adequate coverage is required."

MESSAGES["prs.validation.catalogue_orientation"] = "The source and allele orientation could not be reconciled. This model is paused pending review."
MESSAGES["web.prs.unavailable"] = "Calculation unavailable"
MESSAGES["web.prs.technical"] = "Model checks and calculation details"
MESSAGES["web.prs.paused"] = "Models under review"
MESSAGES["web.prs.not_selected"] = "No model selected"
MESSAGES["web.prs.reads_short"] = "Too few reliable genotype calls to calculate a result"

MESSAGES["prs.panel.male_waist"] = "Waist circumference score based on the model developed in men."

MESSAGES["prs.panel.relative_above"] = "Genetic susceptibility is above the median of the reference group. The percentile shown belongs to the selected model."

MESSAGES["prs.panel.relative_below"] = "The selected disease score is below the median of the reference group."

MESSAGES["prs.panel.insulin_component"] = "Insulin resistance component"

MESSAGES["ingest.incompatible_unit"] = "{marker} has a missing or incompatible unit. Check the original row and any previously saved unit before importing."
MESSAGES["archive.reason.incompatible_unit"] = "An index and a concentration require different units."
MESSAGES["archive.reason.profile_conflict"] = "The rows could not be matched to the current profile."
MESSAGES["ingest.column_state"] = "Comparison"
MESSAGES["ingest.review_identity"] = "{marker}, {date}. This result may already be filed under {prior}. Check the original specimen and test name. The existing result and its source are unchanged. No second result was added."
MESSAGES["ingest.batch_conflict"] = "{marker}, {date}. Results or reference intervals disagree for this draw. The reading was left unchanged. Check the original reports."
MESSAGES["ingest.preview"] = "Review before import. Nothing has been saved."
MESSAGES["ingest.apply"] = "Apply reviewed changes"
MESSAGES["ingest.force_review"] = "Review all files again"
MESSAGES["ingest.compare"] = "New {new} · unchanged {same} · changed {changed} · manual entries kept {manual}"
MESSAGES["ingest.review_other"] = "Other results to review — {observations}. Body measurements — {metrics}."
MESSAGES["ingest.current"] = "In profile"
MESSAGES["ingest.proposed"] = "On form"
MESSAGES["ingest.change.new"] = "New"
MESSAGES["ingest.change.same"] = "Unchanged"
MESSAGES["ingest.intermediate"] = "Other readings in this batch"
MESSAGES["ingest.change.changed"] = "Change"
MESSAGES["ingest.change.manual"] = "Keep manual entry"
MESSAGES["ingest.review_count"] = "Manual entries kept {kept} · differences {different} · rows requiring review {review}"
MESSAGES["ingest.review_failed"] = "Preview could not be completed. Review the folder in Labs."
MESSAGES["tool.sch_ingest_labs.param.dry_run"] = "Compare laboratory files with the current profile without saving anything. Review details in the local app."
MESSAGES["tool.sch_ingest_labs.param.approve"] = "Apply the token from a reviewed laboratory comparison using the same folder and force flag."
MESSAGES["prs.catalog.reference_independent"] = "Independently reproduced reference for {populations}, {builds}. The exact scoring file and complete calls are checked during calculation."
MESSAGES["prs.independent_empirical"] = "The rank uses the observed reference distribution, including tied values."
MESSAGES["prs.independent_product"] = "The score is calculated as the log of the published normalized product of genotype effects."

MESSAGES['prs.range.span'] = '{low}–{high}'
MESSAGES['prs.range.definition'] = 'Observed spread across the selected models. Each percentile belongs to its own model.'
MESSAGES['prs.range.single'] = 'One verified model. A comparison is not yet available.'
MESSAGES['prs.range.unavailable'] = 'No verified main-model result is available yet.'
MESSAGES['prs.range.distinct_outcomes'] = 'Different outcomes; separate results'
MESSAGES['prs.range.count'] = '{available} of {planned} selected models verified'
MESSAGES['prs.range.main'] = 'Selected model'
MESSAGES['prs.range.research'] = 'Additional research and history'
MESSAGES['prs.range.pending'] = 'Verification required'
MESSAGES['prs.range.evidence'] = 'Scientific evidence and model sources'
MESSAGES['prs.range.publications'] = '{count} source publications'

MESSAGES["prs.range.family_conflict"] = 'Equivalent model definitions returned different percentiles. Their shared result requires reference review.'

MESSAGES["prs.range.subset_research"] = 'Independent research subset: {estimate}; {called}/{total} source rows, {samples} reference participants. The subset is not the complete clinical score.'
MESSAGES["prs.range.subset_insufficient"] = 'Independent research subset lacks sufficient called coverage: {called}/{total} source rows.'

# Condition-bound loss of function evidence.
MESSAGES.update({
    'pvs1.title': 'Loss of function evidence (PVS1)',
    'pvs1.applied': 'Expert-reviewed criterion: {criterion}. This is one evidence item for the specified condition.',
    'pvs1.identity_unconfirmed': 'PVS1 cannot be evaluated without an exact genomic allele and assembly.',
    'pvs1.gene_disease_unreviewed': 'PVS1 has no reviewed gene–condition mechanism in the available evidence registry.',
    'pvs1.gene_disease_unconfirmed': 'The gene–condition relationship is not sufficiently established for PVS1.',
    'pvs1.lof_unconfirmed': 'Loss of function is not established as the mechanism for this condition.',
    'pvs1.transcript_unconfirmed': 'The clinically relevant transcript has not been established.',
    'pvs1.transcript_conflict': 'The transcript differs from the reviewed transcript.',
    'pvs1.evidence_missing': 'The criterion requires a versioned evidence source and rule.',
    'pvs1.exon_unconfirmed': 'The functional relevance of the affected exon is not established.',
    'pvs1.compensated': 'The available evidence supports a compensated molecular effect.',
    'pvs1.rescue_unresolved': 'The effect of compensating RNA or protein production is unresolved.',
    'pvs1.molecular_effect_unresolved': 'The reviewed molecular effect does not support a grade in the available rule.',
    'pvs1.expert_rule_conflict': 'The molecular evidence and the recorded expert grade disagree; the criterion is withheld.',
    'pvs1.allele_unreviewed': 'This exact allele has no reviewed transcript-level PVS1 evidence in the available registry.',
    'pvs1.condition_unresolved': 'The reviewed condition cannot be matched unambiguously.',
})

MESSAGES.update({'acmg.standard.condition_review': 'The condition, inheritance or classification cannot be matched sufficiently to the selected reporting standard.', 'acmg.standard.active': 'Selected standard: {standard}'})

MESSAGES.update({
    'mt.sample.summary': 'Sample: {material}; collection: {collected}; processing: {processed}.',
    'mt.sample.detail': 'Alignment assembly: {assembly}; method revision: {method}.',
    'mt.sample.material': 'Sample material',
    'mt.sample.date': 'Collection date (YYYY-MM-DD or YYYY-MM; leave blank if unknown)',
    'mt.sample.passport': 'Sample passport',
    'mt.unknown': 'Unknown',
    'mt.material.unknown': 'Unknown',
    'mt.material.blood': 'Blood',
    'mt.material.saliva': 'Saliva',
    'mt.material.buccal': 'Buccal swab',
    'mt.material.muscle': 'Muscle',
    'mt.material.urine': 'Urine',
    'mt.material.other': 'Other material',
    'mt.history.summary': 'Recorded alignment specimens: {samples}; processing revisions: {revisions}.',
    'mt.history.title': 'Observation history',
    'mt.compare.withheld': 'Comparison withheld',
    'mt.compare.sample_unknown': 'sample identity is unknown',
    'mt.compare.same_sample': 'new processing of the same alignment, not a new specimen',
    'mt.compare.material_unknown': 'material is unknown',
    'mt.compare.material_differs': 'different materials',
    'mt.compare.date_unknown': 'collection date is unknown',
    'mt.compare.date_order_unestablished': 'collection dates cannot be ordered',
    'mt.compare.reference_unverified': 'reference evidence is insufficient or differs',
    'mt.compare.assembly_unverified': 'alignment assembly is unknown or differs',
    'mt.compare.method_differs': 'methods differ; repeat both with one verified method',
    'mt.compare.no_comparable_alleles': 'no exact alleles supported in both recordings',
    'mt.compare.fraction': '{variant}: read fraction {before} → {after} in the sampled DNA.',
    'mt.origin.unverified': 'Biological origin is not independently confirmed: nuclear copies of mitochondrial DNA and contamination were not excluded. Agreement of callers on one library is not independent laboratory confirmation.',
    'mt.research.unavailable': 'Research counts are not calculated: nuclear depth, NUMTs, contamination and calibration have not been validated for this analysis.',
    'mt.match.matched': 'Exact ClinVar allele was found.',
    'mt.match.not_recorded': 'No exact allele annotation was found in the local database.',
    'mt.match.ambiguous_records': 'Multiple local ClinVar records require review.',
    'mt.match.unavailable': 'Exact allele annotation has not been verified.',
    'mt.match.not_assessed': 'Clinical annotation is not assessed for this technical indel.',
    'mt.annotation.review.current': 'The local annotation was checked within three calendar months.',
    'mt.annotation.review.due': 'Review the local annotation: more than three calendar months have passed since its check.',
    'mt.annotation.review.date_unknown': 'Date of verified local annotation check is unknown. Review the source before using it.',
    'mt.status.invalid_sample': 'The sample material or collection date is invalid. Enter a known material and an exact day or month, or leave the date blank.',
    'tool.sch_mitochondria.param.sample_material': 'Material of the selected alignment specimen, if explicitly provided by the person (blood, saliva, buccal, muscle, urine, other or unknown).',
    'tool.sch_mitochondria.param.sample_date': 'Collection date supplied by the person (YYYY-MM or YYYY-MM-DD); an empty string clears unknown information.',
})

MESSAGES.update({'y.title': 'Paternal Y lineage',
 'y.status.ready': 'Ready for local analysis.',
 'y.status.needs_data': 'The public Y tree and marker table are not installed.',
 'y.status.data_mismatch': 'The source files do not match the verified release.',
 'y.status.offline': 'The public reference cannot be downloaded in offline mode.',
 'y.status.download_failed': 'The public reference download failed.',
 'y.status.needs_bam': 'Connect an alignment (BAM or CRAM).',
 'y.status.needs_index': 'Connect the alignment index.',
 'y.status.needs_reference': 'Connect the matching indexed reference genome.',
 'y.status.needs_tools': 'Local pysam support is required.',
 'y.status.source_mismatch': 'The sample or reference could not be verified.',
 'y.status.source_changed': 'The source changed during analysis. The previous result was retained.',
 'y.status.unreadable': 'The alignment or source files could not be read.',
 'y.status.running': 'Reading the Y chromosome locally.',
 'y.status.no_y_reads': 'No Y chromosome contig was found in this alignment.',
 'y.status.cancelled': 'Analysis cancelled.',
 'y.status.analyzed': 'The result is saved in this profile.',
 'y.placement.classified': 'Supported Y lineage',
 'y.placement.partial': 'Only a broader Y lineage is supported',
 'y.placement.ambiguous': 'Conflicting marker evidence. No lineage assigned.',
 'y.placement.insufficient_coverage': 'Insufficient qualifying marker reads.',
 'y.placement.unlinked_markers': 'Derived markers lie in an unconnected part of the source tree. Placement '
                                 'withheld.',
 'y.reference.md5': 'Y reference checksum matches the alignment',
 'y.reference.lengths_and_marker_reference': 'Assembly checked against chromosome lengths and marker alleles. No '
                                             'Y checksum in the alignment.',
 'y.quality': '{markers} markers · derived {derived} · ancestral {ancestral} · uncertain {uncertain} · not read '
              '{not_read} · reference mismatch {reference_mismatch}',
 'y.limit.lineage': 'The Y lineage traces one paternal line. It gives no medical risk score and cannot describe '
                    'overall ancestry.',
 'y.limit.resolution': 'The placement is limited to verified markers in the pinned version of the tree. Unread '
                       'markers remain unknown.',
 'y.stale': 'A previous Y result exists. Reanalysis is needed for the selected source.',
 'y.prepare': 'Download the public YFull reference',
 'y.prepare_confirm': 'Download the pinned YFull reference data (about 28 MB)? Only public files are requested.',
 'y.run': 'Determine Y lineage',
 'y.run_confirm': 'Read the selected BAM/CRAM locally and save Y lineage in this profile?',
 'y.sources': 'Tree and marker sources',
 'y.cancel': 'Cancel',
 'tool.sch_y_lineage.title': 'Paternal Y lineage',
 'tool.sch_y_lineage.description': 'Preview the local paternal Y lineage or run an explicitly confirmed analysis. '
                                   'The public reference can be prepared with separate confirmation. No health '
                                   'interpretation.',
 'tool.sch_y_lineage.param.confirm': 'True only after explicit consent for this operation.',
 'tool.sch_y_lineage.param.cancel': 'Cancel a running local analysis.',
 'tool.sch_y_lineage.param.prepare_data': 'With confirmation, download only the verified public YFull tree data.'})

MESSAGES.update({'mt.overview.title': 'What your data shows', 'mt.overview.counts': 'Reported variants: {total} · supported readings: {supported} · require clarification: {uncertain} · for clinician review based on ClinVar: {clinical_review} · with Scholion reference context: {curated_context}.', 'mt.overview.context_labs': 'Available laboratory observations', 'mt.overview.context_note': 'These observations provide metabolic and tissue context. They do not by themselves measure mitochondrial function.', 'mt.overview.no_labs': 'No such laboratory observations are recorded in this profile yet.', 'mt.overview.older': 'earlier observation', 'mt.overview.action': 'Sample analysis and data updates', 'mt.overview.technical': 'Passport, quality and history', 'mt.overview.variants_detail': 'All mitochondrial DNA readings', 'mt.overview.clinical_context': 'Variants with studied clinical associations', 'mt.overview.unconfirmed': 'Biological and clinical significance'})

MESSAGES.update({'y.explain.classified': 'The observed markers place your paternal line in branch {name}.', 'y.explain.partial': 'The observed markers support the broader branch {name}. A narrower subbranch remains unresolved.', 'y.explain.ambiguous': 'Your paternal branch cannot yet be assigned uniquely because observed markers support incompatible branches of the tree.', 'y.explain.insufficient_coverage': 'There are not enough informative marker readings to identify a paternal branch yet.', 'y.explain.unlinked_markers': 'Some observed markers are disconnected from the main tree. Your paternal branch remains unresolved.', 'y.explain.coverage': 'Confident calls at {read} of {total} tree positions. Another {uncertain} are uncertain, {not_read} lack usable calls, and {mismatch} do not match the reference.', 'y.explain.recompute': 'Run the refined analysis to see which branches the markers support and which readings disagree.', 'y.explain.review': 'The best-matching branches below are candidates for further checking. Their order reflects agreeing and contradictory observations, without assigning an ancestry probability.', 'y.explain.resolved': 'The tree path and supporting markers are shown below.', 'y.explain.candidate_title': 'Candidate branches for review', 'y.explain.candidate': '{name} · {supporting} markers on the path ({terminal_supporting} on the subbranch itself); {ancestral_conflicts} conflicting ancestral calls on the path; {derived_elsewhere} derived calls elsewhere.', 'y.explain.technical': 'Evidence and technical details', 'y.explain.path': 'Tree path', 'y.explain.open': 'Open paternal lineage results', 'y.explain.rerun': 'Refine the result'})

MESSAGES["web.longevity.personalized_count"] = 'Positions with verified personal readings and curated interpretations: {count} (separate from the APOE card).'

MESSAGES.update({"web.longevity.stat_checked": 'catalogue positions with a saved genotype', "web.longevity.stat_genes": 'genes in catalogue records'})

MESSAGES.update({'screen.classes_header': 'Choose a disease group. The number beside it is the number of genes in the screening list.', 'screen.guide.purpose': 'This section checks inherited variants from the selected list of medically relevant genes, for example for cardiovascular or cancer conditions.', 'screen.guide.use': 'Choose a group to see the findings and the number of genes with adequate readings. Open individual gene cards and related body systems below.', 'screen.guide.result': 'Review findings that merit clinician attention separately from regions with insufficient readings. A region list can be exported for the laboratory.', 'screen.guide.limits': 'An absence of reportable findings narrows the questions for the reviewed list. Genetic causes outside that list and other causes of disease remain open.', 'screen.guide.standard': 'Selected standard: {name}. You can change it in ClinVar.', 'screen.guide.counts': 'Findings under this standard: {findings}. Adequate reading confirmed for {read} of {total} genes in the list.', 'screen.guide.related_systems': 'Related body systems', 'screen.guide.system_link': '{name} · shared genes: {count}', 'screen.guide.unmapped': 'For {count} genes in this list there is no separate system membership yet; their cards remain available below.', 'screen.guide.related': 'Inherited disease-class screening', 'screen.guide.scan_action': 'Open secondary findings in ClinVar', 'web.clinvar.repair_action': 'Open the ClinVar update in Sources'})

MESSAGES["y.explain.no_candidates"] = 'There are not enough consistent markers to nominate a candidate branch yet. Review Y-chromosome reading quality.'

MESSAGES.update({'screen.cardiac_membership': 'This gene belongs to the cardiac category of a published standard ({standards}). The membership is scoped to inherited screening.', 'screen.system.screening_oncology': 'Inherited cancer screening', 'screen.system.screening_metabolic': 'Inherited metabolic disorders', 'screen.system.screening_other': 'Other inherited disorders', 'screen.system.screening_metabolic_other': 'Inherited metabolic and other disorders', 'screen.system.primary': 'Primary System: {name} · complete list of {count} genes', 'screen.system.no_score': 'This group covers inherited conditions in multiple organs. It displays screening under the selected standard without an overall health score on the Radar.', 'screen.system.panel_count': 'Screening genes: {count}', 'screen.system.open_genome': 'Open the same screening in Genome', 'screen.system.title': 'Genetic screening for this System', 'screen.system.full_list': 'All screening genes', 'screen.system.additional': 'Other related body systems', 'screen.system.other_organ_links': 'No separate organ-system link is recorded for {count} genes yet. All of them remain in the primary screening panel.'})

MESSAGES["screen.system.genes_label"] = 'screening genes'

MESSAGES["screen.system.section"] = 'Inherited disease screening'

MESSAGES['web.gene_card.screen_gene'] = 'Gene screened'

MESSAGES['web.gene_card.screen_coverage'] = 'Coverage at depth ≥10×: {pct}%'
MESSAGES['web.gene_card.screen_coverage_20'] = 'Coverage at depth ≥20×: {pct}%'

MESSAGES.update({'mt.combined_title': 'Mitochondria and ancestry', 'mt.combined_intro': 'Explore mitochondrial DNA and the two direct ancestral lines, maternal and paternal.', 'mt.overview.review_found': 'Variants flagged for discussion with a clinical geneticist: {n}.', 'mt.overview.review_none': 'Among checked variants with available ClinVar classification, none were flagged for discussion with a clinical geneticist.', 'mt.overview.review_unknown': 'The ClinVar check is not yet available.', 'mt.overview.unannotated': 'Supported readings without a clinical classification: {n}. Their significance is still unresolved.', 'mt.overview.read_fraction': 'Fraction of reads carrying the variant: {fraction}', 'mt.overview.no_classification': 'No clinical classification was found in the local ClinVar release.', 'mt.overview.classification_unavailable': 'Clinical classification is not yet available.', 'mt.overview.no_supported': 'There are no supported variant readings in the report yet.', 'y.explain.leading': 'Preliminary paternal branch: {name}. Further verification is needed.', 'web.gene_card.expand': 'Gene and reading details', 'web.gene_card.collapse': 'Hide details', 'web.gene_card.reading_technical': 'Your reading · details'})

MESSAGES['mt.overview.counts'] = 'The mtDNA report contains {total} variants. Supported readings: {supported}. Further verification needed: {uncertain}.'

MESSAGES.update({'web.gene_card.screen_gene': 'Screening gene', 'screen.why.scan_not_run': 'The check has not yet been performed for this profile.', 'web.gene_card.screen_state.unknown': 'Screening result not yet available'})

MESSAGES['recompute.progress.left'] = 'about {time} left in this phase'

MESSAGES['prs.recompute.input_changed_during'] = 'The connected genome changed during calculation. Recompute using the selected file.'

MESSAGES["prs.recompute.chromosomes"] = 'Reading missing scoring calls on {workers} chromosomes in parallel'

MESSAGES.update({
    'prs.range.excluded': 'Other selected models ({count}): {reasons}.',
    'prs.range.excluded.model': '{count} — model or reference scale could not be verified',
    'prs.range.excluded.reading': '{count} — insufficient genome readings',
    'prs.range.excluded.pending': '{count} — verification still pending',
    'gene.reading.variant_alleles': 'VCF positions with differences: {sites}; alternate alleles: {n}.',
    'gene.reading.explicit_reference': 'Explicit reference calls: {ref}.',
    'gene.reading.variant_file_reference': 'No separate reference calls are recorded here; variant VCFs usually omit matching bases.',
    'gene.reading.coverage_unknown': 'Coverage of this region has not been measured from the alignment.',
    'gene.reading.region_depth': 'Alignment coverage: {pct1}% of gene bases read, {pct10}% at ≥10×.',
    'gene.reading.check_coverage': 'Check region coverage and variants',
    'prs.range.count': 'Confirmed estimates: {available} of {planned} selected models',
})

MESSAGES.update({
    'prs.range.results_count': 'Confirmed estimates: {count}',
    'web.prs.stat_calculated_models': 'calculated models',
    'prs.panel.no_applicable_results': 'No confirmed estimates yet. Use model search to find additional models.',
    'prs.panel.calculated_summary': 'Traits: {traits} · calculated models: {models}',
    'gene.reading.coding_variants': 'Positions in the selected transcript’s coding sequence: {count}.',
    'gene.reading.no_coding_variants': 'None of the observed differences fall within the selected transcript’s coding sequence.',
})

MESSAGES["system.polygenic.calculated_line"] = 'Traits with calculated estimates: {scored} · above average: {high}'

MESSAGES.update({
    'meaning.catalogue.observed': 'Genotype {genotype}: allele {allele} is present (copies: {copies}). {claim}',
    'meaning.catalogue.absent': 'Genotype {genotype}: allele {allele} is absent at this position. {claim}',
    'meaning.catalogue.clinical_limit': 'The clinical classification applies to the stated variant. Disease assessment also depends on inheritance and other variants.',
    'meaning.catalogue.research_limit': 'The association was observed in the study population; the individual effect size cannot be determined from one genotype.',
})

MESSAGES.update({
    'thematic.annotation.clinical_limited': 'ClinVar · limited review',
    'thematic.annotation.limited_scope': 'For this condition, ClinVar has criteria from one submitter (one star).',
    'science.scope.variant_catalogue_review': 'Gene variant review',
})

MESSAGES.update({
    'thematic.annotation.functional_assay': 'Functional experiment',
    'thematic.annotation.functional_scope': 'An experimental result for the exact allele or protein.',
    'thematic.annotation.scope_male': 'The studied trait concerns a male cohort.',
    'thematic.annotation.scope_female': 'The studied trait concerns a female cohort.',
    'meaning.catalogue.functional_limit': 'The effect was measured experimentally; this genotype does not measure protein activity in the individual.',
})
