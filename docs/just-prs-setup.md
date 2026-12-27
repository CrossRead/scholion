# Polygenic scores (PGS)

Scholion uses the local **just-prs-mcp** sidecar to obtain public model files and
reference calibration. Scholion counts the called effect alleles itself. The
sidecar's raw score and reliability flag do not establish a verified percentile.

## Privacy and dependencies

Scoring is local. The single-sample VCF path is passed to a local stdio process;
genotypes are not uploaded. Public model identifiers and trait names may be sent
to PGS Catalog, and public model files and reference data are downloaded. Model
weights remain in the user's runtime cache and are not distributed with Scholion.

Install `uv`/`uvx`; the sidecar runs in its own isolated Python 3.13 environment,
even when Scholion itself runs on Python 3.10 or 3.11. The
client pins the audited sidecar and reference-library versions. Initial dependency
downloads use bounded concurrency and retries while respecting explicitly set
uv network options. A custom dependency
resolution cannot silently establish reference-quality provenance.

## Inputs and matching

Use a **scoring-site VCF**, including called reference homozygotes. An ordinary
variants-only VCF is insufficient: absent positions are not reference genotypes.
The input must contain exactly one sample and have a verified GRCh37 or GRCh38
coordinate build. The effective harmonized model build must match that input;
a model's original publication build can differ.

Scholion reads GT by its FORMAT name, counts the actual alleles at multi-allelic
sites and accepts lower-case reference bases. Partial calls, conflicting records,
symbolic alleles and unresolved representations reduce coverage. Missing sites
are never imputed as zero dose. Strand matching requires a resolved,
non-palindromic SNP pair. A/T and C/G homozygous contributions require a reviewed forward-orientation witness tied to the exact model digest and coordinate build. Coordinate harmonisation alone is not that witness. Heterozygous dosage is invariant under either strand. Unresolved contributions are named and prevent a verified percentile; indels require an exact allele representation.

When a homozygous A/T or C/G contribution has unresolved orientation, its trait
keeps the partial score and the count of excluded rows for review. Other traits
can still be saved. A checked percentile requires its own orientation and
reference evidence. Repeating genotyping cannot settle the model's strand.
Positions on alternate contigs stay in each model's coverage denominator and
appear as `non_primary_contig` in its scoring counts. BAM preparation requests
only sites on primary chromosomes. Reference PAR1/PAR2 labels must match exact
chromosome X pseudoautosomal coordinates. Targeted BAM reading uses the selected
sample and explicit profile sex to call supported haploid or diploid regions;
existing conflicting heterozygous calls in expected haploid regions are retained
for review. Duplicated diploid homozygous calls in haploid regions remain unread;
their possible contributions are included in the score bounds. A sex-specific
percentile requires explicit calls for that ploidy and the corresponding checked
curve.


## Model and population selection

The precomputed trait list is a manually assembled starting panel, not a complete
catalogue or a ranking of the best scores. Its historical composition has gaps,
including female-specific cancer traits. Additional endpoints require their own
model assessment; the number of listed traits is not a software limit.

Recalculation prefers the model pinned for the trait. If it yields no checked
percentile, it can use a reviewed model for the same outcome and population.
Each model uses its own weights, genome calls and calibration. A saved, still
valid alternative keeps its place until the primary model yields a checked
percentile. The result names both models, explains the primary refusal and keeps
the earlier percentile in the history. Percentiles from different models are
separate results.

The reference population is determined from available genome evidence. An unresolved
assignment stops scoring; there is no silent EUR default. An explicit panel override
is retained as such. Reference calibration, genome/model coordinates, position
coverage and absolute-weight coverage are checked separately. AUROC-only and
unverified fallbacks remain diagnostic values. A verified percentile is a population
position, not a probability of disease; model transfer across populations still
requires care.

## Optional comparison

In Genome, **Risks (PGS)** shows the expanded panel and its calculation plan. Applicable models appear here even before their first calculation. Saved rows show their own evidence level and offer comparisons when available. **PGS research** opens the catalogue search and the history of optional runs.

Open **Compare models** on an eligible score. Previewing checks the active
profile and lists eligible alternatives without starting just-prs or fetching
weights. Select one model and confirm. The equivalent CLI steps are

```sh
scholion prs --compare PGS000061
scholion prs --compare PGS000061 --alternative PGS000065 --yes
```

The example requires a supported reference group and a prepared scoring-site
VCF. A missing input produces an explanation. The preview lists the first
eligible pair and all other eligible IDs. The confirmed call runs only that
pair, including when a primary percentile is already available. The saved panel and Radar remain unchanged. Reading missing sites from BAM
and saving a separate local history each require their own opt-in.
The two ranks use separate reference distributions. Variant sets, weights
and reference samples can differ. These ranks cannot be averaged or treated
as independent confirmation or disease probabilities.

The web endpoint is `POST /api/prs/compare` with `primary`, optional
`alternative` and boolean `confirm`. MCP and Ouroboros expose the same operation
through `sch_prs` using `compare` for the primary ID. Omit arguments for the
existing saved report. Ask for explicit consent before sending `confirm=true`.
A result with status `incomplete` preserves the explanation for each model.
It cannot establish agreement. The comparison uses a separate review of
eligible pairs, since fallback models can differ in endpoint definition.

## Explore a single model

The local search snapshot is dated 2026-11-24. It includes public identifiers,
trait labels, study populations and terms from the [PGS Catalog](https://www.pgscatalog.org/downloads/).
Consult the linked score and original publication for author-specific terms
before use. Scoring files are fetched only after confirmation.

```sh
scholion prs --search ApoB
scholion prs --search EFO:0004615 --offset 0 --json
scholion prs --explore PGS001889
scholion prs --explore PGS001889 --yes --remember
scholion prs --history
```

Search returns up to 25 entries. Only one mapped outcome, supported additive
weights and zero interaction terms qualify for exploratory preflight. A
matching model header, assembly, sample, coverage, orientation and usable
reference are checked at calculation. Missing data can still prevent a rank.
Use `--bam` only with separate consent for targeted local reading of missing
sites. A raw variant list alone cannot substitute for called reference sites.
Use `--remember` for an optional local record in the active work directory.
Without it, the saved report and run history remain untouched. After a successful
online calculation, keep the same harmonised model, checked just-prs scale and
reference files for offline use with `SCHOLION_OFFLINE=1`. Replacing the
weights or reference invalidates reuse. The local called-allele scorer recomputes
the sum for each sample. No personal score is cached as a reference parameter.

The same endpoint and tool accept one of `search` (with optional `offset`),
`explore`, `history=true` or `review_catalog=true`. For calculation send
`confirm=true` and optional `bam` and `remember`. On a persistent server,
`background=true` returns a job token. Poll with `job` alone or add `stop=true`
to request cancellation. Tokens belong to the starting profile and process.

## Review a snapshot

Use `scholion prs --review-catalog --json` on a separately prepared
`pgs-review` directory under the active work directory. Supply the official
`scores.csv`, a tab-separated `reference-screen.tsv` (one row per score with
`pgs_id`, `reference_state`, reference summary fields and `distribution_sha256`
over the sorted group parameters and quality flags), and a `manifest.json`
with `released` (ISO date), integer `count`, `scores_sha256` and
`references_sha256` obtained from trusted inputs. The manifest checks consistency,
not publisher authenticity. The comparison lists added and missing identifiers,
changed metadata and changed scale records. It refuses older dates and
inconsistent files. The reviewed installation stays frozen until a later
release. No update, model promotion or recalculation happens automatically.

The additional 18 scores use held-out UK Biobank associations from
[Privé et al.](https://pubmed.ncbi.nlm.nih.gov/34995502/). An internal
holdout documents association within that cohort. It cannot establish
independent clinical utility. PGS003103 is available only for an optional
comparison with PGS000031 in EUR. Both must pass their own quality checks.

## Recheck after a scoring correction

A UI-only update does not require PGS recalculation. The application proposes a
check when stored scores lack the corrected allele-scoring witness or a newly
available reviewed alternative has yet to be tried. An already checked report
does not get the same proposal merely because a version changes.
The update never starts a BAM operation automatically.

The installed package provides the complete operation:

```sh
scholion prs --recalculate
scholion prs --recalculate --yes
scholion recompute --status
scholion recompute --stop
```

A supplied scoring-site VCF can be selected with `--scoring-vcf /path/to/calls.vcf.gz`
on `prs --recalculate`. Otherwise the selected profile's accessible recorded input
or connected genome is used. The operation downloads public files for the pinned
and reviewed alternative models, reuses called genotypes and reads BAM only for
missing model positions.
A variant-only VCF does not supply missing reference homozygotes. Without BAM,
coverage remains as actually measured; a percentile failing coverage or calibration
remains unverified. With BAM, matching assembly, an indexed reference FASTA,
BAM index and bcftools are required. A copied report without its local input is
readable history and cannot reconstruct those inputs.

The operation validates the flat result schema, preserves a unique backup and
replaces the saved report atomically only after the complete calculation succeeds.
Failure or cancellation preserves the original report. No source checkout or
source-only helper is needed; no model or personal decision is written into
installed package knowledge. Missing references remain unavailable after scoring;
repeating BAM cannot repair calibration. CLI, web and `sch_recompute` use this
same runner, confirmation boundary and progress file.

Inspect the saved results with `scholion prs --json`, or Genome → PGS. The CLI,
web and assistant read the same validation result and recalculation proposal.

## Exact matched-row reference revision

The reference registry identifies the public 1000 Genomes v4 distribution and
matched-row manifest for each supported model. The personal score checks the
SHA-256 of the harmonized score file and its individual manifest. The manifest
identifies scoring rows, the forward panel alleles, reverse-strand decisions,
additional ALT subtraction and the exact population reference generation.
Only the needed manifest is fetched and verified. Parquet decoding uses the
local Python environment or an isolated `uv` environment with PyArrow.

For GRCh37, the two official harmonized score files must agree on every
original scoring row. The individual mapping follows the GRCh37 positions
and requires matching reference allele representations. A manifest cannot
settle a genuinely ambiguous published direction; an unresolved orientation,
changed weight or incompatible representation continues to require review.
For non-PAR sex chromosomes, a sex-specific copies reference requires recorded
sex and matching explicit genotype ploidy. A diploid-looking male call does
not establish a haploid dose. Different population, source or manifest hashes
invalidate reuse of the earlier calibration.

Missing calls reduce the measured coverage. The possible rank range from
unread contributions is recorded; when this range crosses a screening
boundary, the common classification is held while the uncertainty is shown.
Earlier per-model ranks, including alternatives that become unavailable,
remain in the history. No calculation runs merely by opening the panel.

## Independently checked calibration

Scholion can calibrate PGS000646 using a separately checked aggregate from the
fixed IGSR 1000 Genomes Phase 3 EUR cohort (503 samples). All 32 original GRCh37
scoring positions were directly called for every reference sample with exact
forward alleles, without absence imputation. The original sites, alleles and
weights agree between the supported GRCh37 and GRCh38 harmonized model files.
The Cancer PRSweb authors specify forward alleles for their GRCh37 score files
and identify the files for PGS000646, PGS000445 and PGS000376 in their
[release catalog](https://csg.sph.umich.edu/larsf/cancerprsweb/downloads/).
All 32 sites in PGS000646 and all 19 in PGS000445 also mapped uniquely on
the forward strand to the recorded GRCh38 coordinates. The PGS000376
review covers the complete GRCh37 file. Of its 1,111,490 scoring rows,
1,110,343 have a verified forward projection to their reported GRCh38
coordinate. The other 1,147 retain ordinary genotype-specific checks.

Every model uses the same decision for each measured genotype. A strand
review can identify the entire file or specific rows by score ID, build,
file digest and one-based data row. Without a review the scorer compares
the contributions under both plausible orientations, including dosage-specific
weights. A difference withholds the percentile for that person and model.
A matching contribution still needs sufficient coverage and a checked population
reference before the percentile can be used. The scoring witness records
decision counts and the first 25 unresolved rows in the exact public weight file.
When possible, the report shows how many copies the two orientations would
count at an example site and bounds the sum over the measured rows. The
bounds include both interpretations of each ambiguous contribution. They do
not impute missing sites or estimate a probability. A comparison with the
population mean needs complete rows and an accepted matching reference.

After upgrading, open Genome → PGS to see which traits need recalculation.
A previous full-file forward review can be reused for calls that already
respected it. Other saved results remain historical until checked. Updating
evidence for one model only affects traits using that evidence.

Only aggregate statistics, hashes and provenance ship; weights and individual
reference genotypes or scores do not.

This reference is accepted only with a corrected called-allele scoring witness,
the exact checked model-file hash, matching effective coordinate builds and the
EUR population. Position and weight coverage remain independent checks.
Changing a file, model or population does not inherit that calibration.
Other upstream-quarantined references are not restored by this exception.
The percentile uses the reference mean and sample standard deviation and is an
approximation, not an empirical rank or a validated absolute-risk estimate.
Its clinical predictive accuracy remains a separate model property. Stored
results retain their old calibration in the backup; a calibration change alone
does not justify another BAM operation.

A host that exits after each tool call starts confirmed PGS recalculation in a
separate installed worker. The worker retains the captured container and checks
its identity before writes; progress and cancellation use the same job files.
It does not require a source checkout or a persistent chat process.

### Approximate research rank for PGS000319

The research card can compare a partial score with 233 men of European ancestry
from 1000 Genomes Phase 3. It uses the exact scored rows of the person's GRCh38
model file, including repeated components and recessive weights. The full model
percentile still requires every row. The approximate rank stays in the research
panel and does not contribute to screening.

During an explicit calculation the first run retrieves the public reference
archive (about 290 MB), cohort labels and three supplementary Ensembl records.
All users request the same public files. The reference is verified against its
frozen digest and cached locally. Subsequent masks reuse that cache. The method
requires a male profile, an established EUR group, reviewed alleles and at least
95% coverage of both rows and absolute weight.

For each eligible mask Scholion scores the reference twice. Full and masked
ranks must have Spearman correlation of at least 0.98, with the 95th percentile
of absolute paired rank shifts at most eight percentile points. At least ten
reference participants must be within five points of the person's masked rank.
Their full ranks and all five leave-one-population-out estimates must remain
in the person's band (at or below P20, between P20 and P80, or at or above P80).
Each leave-one-out estimate must also stay within five points of the estimate
for the whole reference. These are engineering criteria for rank stability.
Clinical prediction of a person's mortality or lifespan has not been validated
by this check.

Model and reference provenance are available in the
[PGS Catalog](https://www.pgscatalog.org/score/PGS000319/) and the
[public Phase 3 reference archive](https://zenodo.org/records/8292725).
