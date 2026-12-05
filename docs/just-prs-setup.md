# Polygenic scores (PGS)

Scholion uses the local **just-prs-mcp** sidecar to obtain public model files and
reference calibration. Scholion counts the called effect alleles itself. The
sidecar's raw score and reliability flag do not establish a verified percentile.

## Privacy and dependencies

Scoring is local. The single-sample VCF path is passed to a local stdio process;
genotypes are not uploaded. Public model identifiers and trait names may be sent
to PGS Catalog, and public model files and reference data are downloaded. Model
weights remain in the user's runtime cache and are not distributed with Scholion.

Install `uv`/`uvx`; the sidecar runs in its own isolated Python environment. The
client pins the audited sidecar and reference-library versions. A custom dependency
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
only sites on primary chromosomes.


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
