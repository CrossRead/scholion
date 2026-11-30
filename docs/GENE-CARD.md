# Gene card component

The shared card opens with its reading and explanation visible. “Variants and effects”, database annotations and clinician details start collapsed in both languages and registers. Searching or paging through variants keeps the reader’s open section in place.

The gene card is a reusable presentation component, owned by
`src/scholion/web/gene-cards.js` and `gene-cards.css`. All web entry points use
it: genome findings, ClinVar, screening, thematic panels, Radar, gene and region
details, pharmacogenetics and visit reports. A page chooses which results to
show; the component decides how a card presents them. No page builds its own
card anatomy or overrides its typography.

The reading belongs to the patient selected for the request. A reference-only card
and a variant without a usable call can show study or catalogue information under
the reference heading. A personal interpretation requires a reading to which the
interpretation applies. The reading field explicitly identifies a missing call.

## Boundaries

```
Core result (unchanged public API)
    -> create(services).render(result, options)
        -> compose reference, scientific and clinical details
        -> project(result, options): card view model
        -> renderModel(model, options): HTML
    -> insert HTML in the page; existing delegated navigation handles links
```

`project` normalizes existing result shapes without changing them. `renderModel`
reads only that model, never a raw API response. Neither operation performs IO,
mutates a result, reads the active profile, caches a genotype or establishes a
clinical conclusion. The backend remains the source of scientific support,
inheritance, clinical applicability and coverage. CLI, MCP and plugin consumers
continue to receive the same core results; this browser model is not a new
public data schema.

`create` binds the application's translation, escaping, confidence badge, date,
register, passport, author-note and clinical-basis presentation services once.
The register is a callback, and translation stays live: switching language or
patient/clinician mode must not reuse stale output. Input is supplied afresh for
each render. Existing page function names are thin compatibility delegates to
this instance; do not add content logic to those delegates.

## Input and view model

Pass the complete guarded result, retaining its reference and personal context.
The normalizer handles existing flat catalogue rows, `reading`, `result` and
object-valued `genotype` shapes. Do not duplicate their precedence at call sites.

When a reading carries `reading_record.schema == 1`, it is the result of the
shared observation resolver (see [Variant readings](VARIANT-READINGS.md)). Its
selected genotype and quality take precedence over legacy outer display fields;
missing depth must not be filled from a different observation. The card does not
select a source, validate a call or recompute an effect. It displays the core's
conflict/applicability restriction next to the reading and suppresses allele-copy
claims when that restriction is present. Gene function, reference information and
database assertions remain available. Source observations, including underlying
scoring-site calls, are accessible in the reading-details disclosure. Hashes and
internal profile identifiers are not displayed.

| View-model group | Responsibility |
| --- | --- |
| `gene`, `position`, `coordinate`, `protein` | Identity, including gene-only results |
| `genotype`, `zygosity`, `copies`, `compound`, `calledDiplotype` | Existing technical reading; no clinical carriage inferred from an allele |
| `unavailable`, `referenceOnly`, `geneScreen`, `geneRegion` | Distinct unread, reference, screening and region states |
| `quality`, `depth`, `source`, `confidence`, `readingMessage` | Reading provenance and limitations |
| `level`, `levelShort`, `functionText`, `summary` | Supplied confidence, gene function and interpretation |
| `status`, `statusLabel`, `personalMeaning`, `context` | Supplied personal interpretation and qualifications |
| `classification`, `condition`, `review`, `stars`, `snapshot` | ClinVar annotation, separate from Scholion confidence |
| `assertions`, `modes`, `inheritance`, `reference` | Independent database assertions, inheritance and scoped scientific review |

`geneScreen` is used only for gene-level screening, with `read`, `why`,
`findings` and `scanStatus`. `geneRegion` is used only for gene-level interval
results. Neither is a surrogate genotype. Compound readings keep their compound
identity rather than being labelled as single-position zygosity.

## Component interface and extension points

Use the bound instance's `render(result, options)` for one card and
`findings(hit, options)` for a finding with one or more gene contexts. The latter
preserves the finding's shared reading and personal interpretation when adding
each gene's reference annotation. `referenceExtras` renders catalogue-specific
explanations. `reference`, `mechanism`, `preview` and `brief` also serve existing
non-card presentations; their meaning and output remain shared.

The component owns the gene title link on single cards and grouped positions.
It opens an exact NCBI Gene or HGNC record when the reference supplies one,
otherwise it searches NCBI Gene by the preferred human gene symbol.
For grouped positions it checks all available references; changing the row
order cannot change the title destination. Conflicting direct records use the
symbol search only if the symbol is unambiguous.
Unresolved gene sets and regions use a text title. Variant position links
retain their local navigation.

The explanation uses one heading. It presents the supplied meaning, direction
and comparison, mechanism, relevant personal context, then limitations. It
shows only applicable fields and leaves evidence and sources separately
accessible. Research reference context does not substitute for a withheld
personal interpretation.

General cautions belong in the Genome tab's shared interpretation note. The
card omits a research limitation explicitly scoped to that note
(`limitations_scope: genome`); standalone reports retain the supplied text.
Keep limitations specific to the study, variant or reading on the card.

Options include `register`, `fallback`, `referenceOnly`, `compound`,
`geneScreen` and `geneRegion`. A supplied `assessment` is a reading label
for a gene assessment such as a drug phenotype; it is not a genotype.
Use `comparisonText`, `contextTexts` and `limitationTexts` for existing
view-specific explanation facts; the component escapes and places them in
the same order as the corresponding fields of the result. Use
`personalComparisonText` for a comparison tied to the reading; it is
suppressed with `contextTexts` when personal interpretation is withheld.
Optional HTML slots are deliberate boundaries:

| Slot | Placement and caller responsibility |
| --- | --- |
| `annotationHtml` | Additional annotation content inside the annotation disclosure |
| `detailHtml` | Override for composed reference/clinical details; normally supplied by the component |
| `extraHtml` | Additional reading/inheritance details inside that disclosure |
| `contextHtml` | Personal or screen context after the main explanation and before its limitations |
| `readingHtml` | Additional reading facts, e.g. a prescription gene assessment's marker links and genotypes |

Slots contain trusted application-rendered HTML, not raw user or API strings.
Escape dynamic data before filling a slot. Ordinary text is escaped by the
component. Slots must not replace the four-column card, invent a clinical
conclusion or conceal a refused interpretation. Database annotations and
inheritance details start collapsed. Navigation attributes and print selectors
are part of the presentation contract.

## Styles and changes

`gene-cards.css` follows the page's style block, preserving the cascade. It uses
existing Crossread aliases and owns the card, support fields and comparison-slot
styles, including responsive and print rules. It is served locally and packaged
alongside the script; no network or additional runtime is required.

For a card change, edit the component and its stylesheet, then exercise the bound
instance with synthetic data in both languages and registers. Verify gene-only,
called, unread, reference, compound, screening and interval results; test the
affected slots and disclosures. Keep scientific qualifications and distinct
source assertions. For a new API result shape, extend `project` and test it
there rather than adding another layout in a page. Page-specific data fetching,
filtering and surrounding navigation remain page responsibilities.

`test_gene_card_component_boundary.py` checks component ownership and the actual
bound API. Existing gene-card, scientific-support, panel and screening tests
retain semantic coverage. An architectural refactor also needs before/after
HTML and computed-style comparison, plus a check that the sanitized installed
wheel serves both component assets.

## Gene curation and source review

### Gene-function and variant-effect coverage

Gene-function curation and variant-effect curation are separate claims. A gene
may have a sourced function description without any registered effect variant.
Calling it curated for variant effects requires at least one explicit
gene–variant–effect–source link. A link identifies the exact variant (rsID, or an
appropriate HGVS, repeat, structural or haplotype model), the measured outcome,
direction or explicit uncertainty, comparator, applicable population or model,
limitations and source review date. It never upgrades clinical eligibility.

The current source-bound research registry supplies qualifying SNP links through
the shared core. Stale source witnesses or unresolved allele models do not count.
Other annotations remain available but do not silently become registered effects.
The common card, CLI and agent responses retain both coverage scopes. A zero
registered count describes the registry, not the absence of published evidence.

Count genes with at least one qualifying link, links and unique variant IDs
separately. Every gene counted as variant-effect curated must have a link, so
link count is at least the number of covered genes. Unique rsID count need not
exceed gene count: the relationship can be many-to-many, and not all variants
use rsIDs. Proximity, LD, study membership, gene–disease validity and variant
classification alone do not establish a variant effect or a genotype gradient.

### Supported reference sources

The following sources are supported for the stated curation purposes. The
delivery column distinguishes a retained record, a local pipeline and a source
consulted during curation. The runtime inventory and available import commands
are shown by `scholion sources`.

| Source | What to verify | How Scholion uses it |
| --- | --- | --- |
| [HGNC](https://hgnc.genenames.org/help/symbol-report/index.html) | Approved human symbol, HGNC ID, aliases, previous symbols and gene type | Curated identity and alias records |
| [NCBI Gene / RefSeq](https://www.ncbi.nlm.nih.gov/guide/howto/find-func-gene/) | Human Gene ID, gene or RNA function and curated gene summary | Sourced gene descriptions retained in the catalogue |
| [UniProtKB / Swiss-Prot](https://www.uniprot.org/help/uniprotkb) | Reviewed human protein accession, molecular activity, substrate or binding partner and evidence | Curated citations and checked protein-function descriptions |
| [Gene Ontology](https://geneontology.org/docs/guide-go-evidence-codes/) | Term ID, evidence code, qualifier, taxon and supporting reference | Selected annotations with evidence and attribution retained |
| [dbSNP / RefSNP](https://www.ncbi.nlm.nih.gov/snp/) | rsID status, assembly placement and reference and alternate alleles | Curated variant identity and coordinate references |
| [MANE](https://www.ncbi.nlm.nih.gov/refseq/MANE/) and [Ensembl](https://rest.ensembl.org/) | Assembly, transcript accession and version or exact variant placement | Local reference and annotation pipeline; Ensembl REST for permitted public locus lookups |
| [ClinVar](https://www.ncbi.nlm.nih.gov/clinvar/docs/review_status/) | Classification for the exact allele and condition, review status, conflicts and record version | Locally annotated findings and scoped catalogue annotations |
| [GenCC](https://thegencc.org/) | Gene–disease relationship, disease identifier, inheritance, submitter and classification | Retained submissions from a dated export |
| [ClinGen](https://www.clinicalgenome.org/docs/gene-disease-validity-classification-information/) | Relevant expert gene–disease assessment and its scope | Consult during curation and identify ClinGen as a submitter when citing its GenCC assertion |
| [CPIC](https://cpicpgx.org/guidelines/) | Applicable gene–drug guideline, allele or diplotype, phenotype and guideline version | Retained pharmacogenetic guidance and supported data importer |
| [LongevityMap](https://genomics.senescence.info/longevity/) | Membership in a published study and its cited literature | Local catalogue import; verify effect claims against the primary study |
| [PubMed](https://pubmed.ncbi.nlm.nih.gov/) / [Europe PMC](https://europepmc.org/) | Find the primary article and verify its design, participants, allele, outcome and limits | Literature discovery. Cite the study by PMID, DOI or stable publisher link |

### Checks for each new or changed entry

1. Confirm human gene identity in HGNC and NCBI Gene. Resolve an ambiguous
   label only when the exact locus, assembly or transcript identifies the
   intended gene. Record the identifiers used.
2. Check gene or RNA function in NCBI Gene / RefSeq. For a protein, consult
   reviewed human UniProt when available. Use GO only with its evidence code
   and qualifiers. Record which sources were checked, including unavailable
   records and disagreements. Use the evidence that supports the actual
   wording.
3. For a variant, check exact alleles and assembly in RefSNP or the
   corresponding reference record, and check MANE or Ensembl when the
   explanation depends on a transcript. For a clinical classification, check
   ClinVar. For a gene–disease or inheritance claim, check GenCC and an
   applicable ClinGen expert assessment. For a gene–drug claim, check CPIC.
   Verify a stated variant mechanism or measured effect in the primary study.
4. Write a short patient explanation of the gene's role. Put the specific
   mechanism and evidence scope in the clinician disclosure. Identify what
   was measured, and state the concrete gap if evidence is missing. Keep
   gene function, variant effect, database classification and individual
   interpretation separate.

### What a card must show

In the shared **Database annotations and sources** disclosure, show the name of
each database actually used, a link to the exact record or publication, and
what the source supports. Separate the source of the patient and clinician gene
descriptions from sources for variant effects, inheritance, classification or
drug guidance. A source that only confirmed identity is labelled as such.
Record the version or release when available and the date Scholion last
verified the specific record against the claim. Group repeated references
without hiding distinct submissions, conflicts or differences in scope.
The backend supplies this provenance for every presentation.

### When to offer a refresh

Evaluate freshness for each source and claim from the most recent documented
verification of the exact record and wording. The threshold is **more than
three calendar months**. Add three months to the verification date, using the
last day of the destination month if needed, and offer a refresh starting the
following day. For example, a record checked on 4 November is due for a
refresh on 5 February. An absent or invalid verification date calls for
verification as well. Publication, export and import dates are separate
metadata.

When a check is due, the development agent proposes a refresh and the card
should surface the same recommendation in its source disclosure. Name the
source, exact entry, affected claim and date last checked. Keep the recorded
version and its evidence scope available during the review. The procedure is
to retrieve the current public record, compare it with the retained evidence
and wording, review differences and conflicts, update the affected catalogue
entries and rerun the registered checks on synthetic data. Record the reviewed
version and new verification date after a successful check, including when the
wording is still valid. An unreachable source leaves the review pending.
Opening a card or offering a refresh performs no download or write. Use an
existing importer where the inventory confirms it covers the source and
review the resulting differences before accepting them.

## Repeatable gallery

Build the offline synthetic gallery with
`PYTHONPATH=src:tests python3 tests/ui_gallery.py --out /tmp/scholion-gallery`.
Install development-only browser tooling using `npm ci --prefix tests/browser`,
then `tests/browser/node_modules/.bin/playwright install chromium`.
Run `node tests/browser/check-gallery.cjs /tmp/scholion-gallery/index.html
/tmp/scholion-gallery-check`. An optional third argument points at a previous
check directory for exact HTML/computed-style/geometry comparison. A browser
check fails if its browser cannot start. It does not silently count as accepted.

The gallery imports the actual component, actual CSS and translation catalogues.
Synthetic services isolate the component contract; surrounding page adapters and
clinical support helpers retain their separate tests. The generated HTML can be
opened for visual review. It is not a product route and never reads a profile.

## Membership evidence in body systems

The system membership catalogue assigns evidence to each gene–system pair and scopes each listed position separately. An exact position needs a matching gene and compatible alleles in the available catalogues. A gene-level entry retains its source and has no position genotype. The membership list does not change the radar denominator or the genetic findings count. Single-variant comparisons use the same source-panel reading and laboratory rules in system insights and the visit handout. A visit includes a link when it matches a measured marker or a current reviewed prescription. The evidence level, collection restrictions and studied population travel with the comparison.

## Curated positions before region summaries

The system genetics layer reads the system memberships of the clinician's
variant review list from `gene_review_table.json`. All positions use the shared
card in the system's gene list and contribute to the gene-to-system navigation.
An exact gene–rsID already present in the system panel keeps that card and
shows the study comparison there. The reference rows do not feed clinical
findings, scores, coverage summaries or correction routes.

The same list includes gene-to-system links reviewed in
`system_gene_membership.json`. Each card explains the biological relationship
and links to its evidence. The core attaches a personal reading only for
positions reviewed for that system and still assigned to the gene. A position
reviewed for a different condition stays in its original thematic catalogue.
The review also retains the reasons for keeping a gene thematic only.

When a thematic gene has curated positions, pass those positions to the shared
position-card component first, including their exact reading or explicit refusal.
Do not prepend a gene-region reference card that appears to have no personal
reading. Clinical and research group headings remain separate. Attach the region
details once, after the final position group. Genes without curated positions
retain a gene-level summary and the actual VCF records in details; never select
an arbitrary variant as a genotype for the whole gene.

A gene's known curated positions are retained across thematic topics, including
positions first curated for another panel. The original annotation panel tags,
condition, sources and explicit refusal of automatic interpretation remain
unchanged. Reusing a factual genotype is not a new clinical association with the
current topic. The region summary is used only when that gene has no curated
position anywhere in the catalogue.

## Genotype-specific research meaning

`personal_meaning` is supplied by the shared core (`personal_meaning.py`). It
separates a sourced genotype hypothesis from study context and from an action
assessment. Every explanation uses “What this may mean for you”. It starts
with the sourced summary, including direction and comparison when established.
Mechanism, relevant personal observations and limitations follow when
available. The text describes the scope of a study or reference when it has
no genotype-specific interpretation. Source URLs stay in the source
disclosure. The component does not count research alleles or infer effects.

Authored genotype comparisons retain the exact allele frame and source witnesses
in `research_interpretations.json`. Existing quantitative associations are reused
from `genetic_lab_links.json`; they are not copied into a second rule catalogue.
A missing studied allele does not imply protection or the reverse effect.
Uncertain reading, identity conflict, an unstudied genotype or changed source
identity keeps the study visible without applying its personal comparison.
No hypothesis changes clinical findings, scores, prescriptions or eligibility.

## Genotype reference key

The shared core adds `reference_context.genotype_reference` for catalogued SNPs.
It lists explicit reference-homozygous, heterozygous and alternative-homozygous
examples in the retained forward genomic allele frame, with the assembly and
source verification date. GRCh37 is used only with its own verified sequence
passport; legacy coordinates alone do not supply its allele orientation.
Multiallelic positions retain all supported pairs, including two different
alternative alleles. Indels, repeats, compound haplotypes and unknown positions
are not reduced to a three-genotype SNP model. These diploid examples never
turn a one-copy reading into a homozygote.

This is a sequence reference, not a normal range, effect ranking or personal
reading. It cannot rescue an unread, conflicted or withheld genotype. The shared
component shows the key beside the actual reading in both registers; CLI text
and agent results retain the same core information. It performs no downloads.
Existing source-bound research descriptions may be displayed as explicitly
conditional genotype examples, with their evidence level, sources and limits,
only while their source witnesses still match. No inverse effect, normality,
maximal deviation or clinical eligibility is inferred from allele counts.


### Portable variant knowledge and source refresh (0.7.9)

The local Genome view also offers a **Gene review table** over a bounded
curated list. Filter by gene symbols or rsIDs, or leave the search empty to
review all rows. The same view is available through
`scholion gene-knowledge REVIEW --query "CBS, rs4880" --json` and the
`sch_gene_knowledge` tool with `gene: "REVIEW"`. A person can download Excel
locally from the web view or with `scholion gene-knowledge REVIEW --xlsx review.xlsx`.

Each row distinguishes the study's allele notation from the selected local
genotype and its reading quality. A checked study allele can be counted in a
matching technical reading. Copy count does not establish a personal effect.
The table uses reference context when a call or comparison is unavailable,
and keeps measured laboratory values dated and separate from the association.
The 31 reviewed rows provide clinical classification, molecular observations
and cohort associations at their individual scope. The table does not feed
system scoring, findings, screening priorities or treatment decisions.

The shared card exposes the retained genotype models and original reviewed
UniProt Natural variant annotations, including exact protein changes and source
publications. Experimental Mutagenesis has its own filter. A source description
is not a verified human genotype dose model: REF is not a clinical norm and two
copies do not imply maximal deviation. Missing source fields stay visible.
The core reader `gene-knowledge GENE --variant rsID` provides the same content;
paging, source-text search and whole-gene navigation preserve access to all rows.

The existing `sources` registry includes `gene_variant_knowledge`:

```
scholion sources --refresh --only gene_variant_knowledge
scholion sources --diff PREVIEW_TOKEN
scholion sources --accept PREVIEW_TOKEN
scholion sources --discard
scholion sources --schedule 3
scholion sources --check-due
scholion sources --schedule off
```

The Genome → Sources screen exposes these human controls. The agent tool reads
status only. Periodic checks are opt-in per container and run while the local
application is open; the CLI `--check-due` supports an external scheduler. The
calendar interval is configurable. Viewing a card never initiates a download.
Only public reference identifiers are requested, never personal readings.

A complete versioned UniProt download includes FUNCTION, Natural variant and
Mutagenesis. Exact linked HGNC, NCBI Gene, RefSeq, RefSNP, ClinVar, GenCC and CPIC
records and Europe PMC publication/correction metadata are compared in their own
scopes. GenCC includes submitter assertions such as ClinGen where supplied; it
is not a complete independent ClinGen importer. Unsupported complex ClinVar
records, absent records and unavailable sources remain explicit failures with
the previous witness retained. Publication metadata checks are not full-text
scientific reviews. Download dates never renew primary claim review dates.

A preview provides a paged diff and failed checks before acceptance. One atomic
snapshot includes accepted source records, dependent review flags and prepared
CPIC guidance; previous snapshots are retained locally. Changed supporting
records require review before dependent personal interpretations can be reused.
The saved reading is retained; no BAM analysis starts. Cancellation, incomplete
pages, offline mode, stale previews and another container cannot partially
replace the active base. New product-authored models remain visible after an
upgrade even when a later local source snapshot exists.


Retained models with unresolved gene identity remain accessible by their exact
variant identifier, including `gene-knowledge UNASSIGNED --variant rsID`. Raw
historical gene labels also retain their reference context. The card labels the
unresolved assignment explicitly; a query gene never becomes an inferred study
target. These rows do not increase confirmed HGNC gene-effect coverage.


### Minimum physician information and refresh scope

The reference knowledge object carries `gene_information` from the shared core.
It contains exact identity, complete source function descriptions, pathway,
tissue and cellular context, and gene–disease submissions with inheritance and
validity. A first function description is visible without expanding source
records; all additional source text and clinical submissions remain available
in the shared card and text/agent responses. The source language is retained.
A blank function is a content gap, not a completed informative card. Negative,
limited and disputed disease evidence is kept and never counted as an
established gene–disease relationship.

Variant meaning is a separate requirement: exact variant/allele frame, studied
endpoint, direction, comparator, applicability and source. Protein assays do
not establish human genotype dosage, and a sequence reference is not a clinical
norm. Catalogue review counts these dimensions separately, per HGNC identity;
raw annotation counts do not establish clinician-reviewed completeness.

The staged reference refresh requests the same UniProt context fields shown by
the card. Its linked-source pass is enabled in the shipped catalogue and
compares HGNC identity, NCBI function and GenCC submissions in addition to
variant and publication witnesses. Removed as well as changed protein contexts
appear in the comparison. Source dates and primary-study review dates remain
separate; a current empty GenCC response supersedes earlier submissions.
