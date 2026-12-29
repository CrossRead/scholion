# Data layout

The layout of personal data in Scholion. The same one for the project owner and
for a person who installed the package via `pip` — otherwise the instructions,
the scripts and the assistant's advice have to be translated onto someone else's
folder every time.

---

## Why this needs describing at all

Clutter in the project folder kept growing not because the folder was poorly
maintained, but because **the repository was also the data directory**. As long
as that holds, any cleanup lasts until the following week: caches, backups, logs,
intermediate files and incoming report forms appear in the same place as the
code, and at a glance they do not look different from code. A person opens the
folder and sees `src/`, `README.md`, `_to_delete/`, `inbox/`, a period-summary
PDF and `pharmcat.log` in one list — and cannot tell which of these is the
project and which is their own medical record.

Separation fixes this at the root: the code has its own root, the data has its
own.

---

## The data directory

Recorded goals retain their established files: `health_goals.json`,
`clinician_targets.json`, and `focus.json`. `scholion goal --json` reads them
as one `entities` list, also used by the web dashboard and `sch_goal`.
Each entity carries its record, measurement source, target and stated origin:
complaint, lab, genome, history, clinician or prevention. A measurement source
does not establish why a goal was chosen. Legacy missing origins are shown as
unspecified; reading does not rewrite them or replace their targets.

A person can record that reason in the goal card or with
`scholion target origin <goal-id> --origin <kind> --reason <stated-reason>`.
This only edits origin metadata. If the record changed since it was displayed,
refresh before editing. These files remain in the container and its export;
no new storage location or renamed agent tool is needed.

```
<data>/
  profile/                  what the application reads and the assistant edits
  genome/                   what the application reads from the genome
  raw/                      sources: arrived from outside, never modified
    lab/                      lab report forms, laboratory reports
    sequencing/               FASTQ, BAM and indexes
    wearables/                Garmin, Apple Health, CGM exports
    reference/                reference genome, ClinVar snapshots
  work/                     intermediate — all of it can be recomputed
  archive/                  retired versions of profile files
  reports/                  what was made for a person to read: summaries,
                            briefs for a doctor, generated documents
  container.json            the technical ID of this data directory as a
                            container (0.6.0), written at the first save
```

Where it lives:

| Who | Data directory |
|---|---|
| Installed via `pip` | `$XDG_DATA_HOME/scholion`, on macOS `~/Library/Application Support/Scholion`, otherwise `~/.scholion` |
| Run from the source tree | the root of the tree (historical behaviour, preserved) |
| Set explicitly | `SCHOLION_REPO_DIR` — overrides everything |

Individual directories are overridden one by one: `SCHOLION_PROFILE_DIR`,
`SCHOLION_GENOME_DIR`, `SCHOLION_CACHE_DIR`. They exist for tests and for someone
else's profile; in ordinary work a single root is enough.

### Several people on one machine (0.6.0)

A data directory is one person's **container**. On a clinician's machine there
are several, each a data directory of the shape above, and the machine keeps a
**workstation file**, `workstation.json` in the user data directory: the
folder new containers are made under, the containers by ID, and the active one.

| Command | What it does |
|---|---|
| `scholion init --patient [--id ID] [--label TEXT] [--root DIR]` | a new container; the first call makes the workstation, and the data directory used until then becomes container №1 where it lies |
| `scholion patients` | the containers and which one is active |
| `scholion use ID` | another container becomes the active one |
| `--patient ID` on any command | that command reads another container; the active one stays |

A container is named by a technical ID (`p-` and six characters, or the
clinic's own number); the table «ID ↔ person» is kept by the clinic, outside
the product. A label, if given, is printed only by the command line and the
local page. Without a workstation nothing changes: the data directory is the
one container and nothing talks about choosing. `SCHOLION_REPO_DIR` and
`SCHOLION_PROFILE_DIR` still override everything, the workstation included.

Every write checks that the container it writes to is the one the command
read at its start; if `use` switched the person meanwhile, the write is
refused and nothing is written.

---

## Five rules that everything follows from

**1. Every folder answers one question.**
`profile/` and `genome/` — what the application knows. `raw/` — what was sent to
me. `work/` — what can be recomputed. `archive/` — what used to be.
`reports/` — what was made to be read by a person. A file for
which the question cannot be chosen unambiguously is in the wrong place.

The last slot exists because its absence had a cost: with nowhere to put them,
six documents produced for the owner sat loose at the repository root for three
weeks, held out of git by a file-extension rule rather than by a decision.

**2. `work/` can be deleted whole.**
That is a definition, not a wish. If something in `work/` cannot be restored by a
command, it is in the wrong place and must move to `raw/` or `profile/`.

**PGS checkpoints.** The selected profile holds private, disposable preparation
and completed-score checkpoints (`.pgs-preparation.sqlite`, `.pgs-prepared-sites.json`,
`.pgs-completed-scores.json`). The first records exact model-position checks, the
second identifies a verified content-addressed scoring VCF and index, and the
third retains individually verified calculations for resuming the same input.
The published profile report is replaced only after the requested operation
completes. A changed genome, sample, model, reference row set or required
reading invalidates the relevant checkpoint. The scoring VCFs referenced by
saved results remain in the genome data directory.

**3. `raw/` is never modified, only added to.**
A report form that arrived, a device export, raw reads — these are sources.
Rewriting a source is not allowed: then there is no way to find out that the
interpretation was wrong.

**4. Code does not write into the code directory. Ever.**
No cache, no backups, no logs, no temporary files. This is checked automatically
— `tests/test_repo_hygiene.py` requires that, given a data root, **no** path
leads inside the code tree.

**5. There are no "I'll sort it out later" directories.**
`inbox/`, `_to_delete/`, `tmp/` are not created. A file that has done its job is
deleted immediately: once such a directory exists it accumulates, because there
is nobody whose job it is to empty it. By August the project had two of them,
5.5 MB, with files like `lock.pre.5`.

---

## External storage

The layout describes **logical places**, not necessarily one disk. A full BAM is
60 GB, raw reads are another 65 GB, the reference genome is 8 GB. Demanding that
this sit on the system disk next to the profile means demanding the impossible
from half the users.

**What can be moved out:** `raw/`, `work/`, and `genome/` if you want. They are
read rarely and on command.
**What cannot:** `profile/`. It is small, the application writes to it
constantly, and it is what makes the data directory a data directory.

**The mechanism already exists in the project** — `profile/sources.json`, a map
of "domain → folder". Today it defines `labs_docs`, `garmin` and `genome`; the
keys `raw` and `work` are being added. Empty = everything lives in the data
directory, and the overwhelming majority of users will never see this file.

```json
{ "folders": { "raw": "/Volumes/Genome/raw", "work": "/Volumes/Genome/work" } }
```

**Why a file and not an environment variable.** The application is launched by
double-clicking a shortcut, and `SCHOLION_*` from `.zshrc` does not reach there:
the terminal sees the variables and the GUI does not. A setting that only works
when launched from a terminal is worse than no setting at all — it works some of
the time and it is unclear why. Variables remain for tests and one-off runs, and
they override the file.

**What must happen when the disk is absent.** An external disk gets
disconnected — that is a normal state, not a failure. The application answers
"source not connected, expected `<path>`" and keeps working on what is
available. The answer for a missing genome database is already built this way;
the rule extends to `raw/` and `work/`. Silent zeros instead of an honest "not
connected" are the one genuinely bad outcome: a person draws conclusions about
their own health from them.

**Privacy.** `sources.json` contains absolute paths, and those contain the user
name. That is personal data, and it sits where it belongs: inside `profile/`,
that is, outside version control and outside the package by construction, rather
than by a separate rule that can be forgotten. The paths do not enter the context
sent to an external model.

This case arrives as soon as whole-genome data is on disk: a working directory
such as `~/genomic_work` (raw reads, BAM, the reference, intermediate
PharmCAT/HLA/PGx computations) stays where it is and is declared external storage
for `raw/` and `work/`. There is no need to move 125 GB anywhere — it is enough
to name them in one line of configuration.

---

## What sits where: now → where to

The migration has **not been done** — this is a map, not a log. By agreement the
genome is left alone for now.

| Now | Where to | Note |
|---|---|---|
| `<repository>/profile/` | `profile/` | the layout is already correct, only the root changes |
| `<repository>/genome/` | `genome/` | same |
| `<repository>/_backups/` (137 files) | `archive/` | thin it out while you are there: 11 versions of one `SKILL.md` |
| `<repository>/.cache/` | `work/cache/` | moves by itself, following the data root |
| `<repository>/pharmcat.log` | `work/` | |
| `<repository>/inbox/` | — | one-off patches, the work is done |
| `<repository>/_to_delete/` | — | delete |
| Top-level DOCX and PDF written by the assistant | `reports/` | done 17.08.2026 |
| Top-level DOCX and PDF that arrived from outside | `raw/lab/` | |
| Lab-results folder | `raw/lab/` | |
| `EvogenGenomeApp/*.pdf` | `raw/lab/` | laboratory reports |
| `EvogenGenomeApp/…/FASTQ` (65 GB) | `raw/sequencing/` | |
| `genomic_work/<SAMPLE>/*.bam` (60 GB) | stays in place | external storage for `raw/`; **must not be deleted**: diplotypes, coverage and PGS positions are computed from it |
| `genomic_work/reference/`, `clinvar/` | stays in place | external storage for `raw/` |
| `genomic_work/{hla,pgx,pharmcat,csq,callability}/` | stays in place | external storage for `work/`, all of it reproducible |
| `apple_health_export/`, `garmin_export/`, CGM screenshots | `raw/wearables/` | |

Duplicates that will disappear on their own: `<SAMPLE>.full.vcf.gz` sitting in two
places at 185 MB each. After the move one copy remains — in `genome/`.

---

### Polygenic preparation checkpoints

The private profile may contain `.pgs-preparation.sqlite`, a bounded cache of
completed missing-position scans. The key binds the exact scoring VCF digest,
sample, genome build, sex, model bytes, orientation review and applicable public
reference manifest. The cache stores missing coordinates only and never copies
a genome, score weight file or alignment. Identical inputs can reuse completed
scans after interruption; another input invalidates the old checkpoints.
The cache is limited to approximately 64 MiB and is reproducible from the
connected genome and public model sources.

## What is already fixed in the code

### Proposed marker recognition

The shipped dictionary may carry name-recognition proposals. They preserve a
deterministically read value without a norm judgement until a person confirms
the exact rule with `scholion marker --confirm <key>`. `scholion marker --list`
shows these proposals alongside local entries. Confirmation is stored only in
the active profile's marker overlay; an upgrade that changes the proposed rule
requires confirmation again and cannot borrow an old approval.

`unit_from_form` proposals have no assumed assay unit or conversion: recognised
unit spellings come from the existing unit-label table, with factor one. A
missing unit is refused, except for explicitly dimensionless INR. A later
different unit is refused rather than mixed into the marker's existing series.
Delimited exports use the same write gate. No standard code or reference range
is supplied by these proposals; a confirmed row uses the form's own corridor.

- **The data directory is separated from the code** — `core.repo_dir()`
  distinguishes a source tree from an installed package, and
  `SCHOLION_REPO_DIR` overrides it.
- **The cache follows the data directory** — `SCHOLION_CACHE_DIR` falling back to
  `<data>/.cache`, not to the folder with the code.
- **`tests/test_repo_hygiene.py`** — under version control there are no data
  directories and no "for later" directories, no files of personal types (PDF,
  DOCX, VCF, BAM, logs), and every data path leads into the data directory.
- **`scholion init` lays out the whole directory** — `profile/`, `genome/`,
  `raw/{lab,sequencing,wearables,reference}`, `work/`, `archive/`, each folder
  with a note saying what goes into it, all `0700`. A slot moved to another disk
  is not silently replaced with an empty stub.
- **The `raw` and `work` keys in `profile/sources.json`** — external storage; on
  the Assistant page (in the ☰ menu) a disconnected source is named out loud: "source not
  connected, expected <path>".
- **The cache is one function, `core.cache_dir()`**, instead of an expression
  written out in five files.

## What is not done yet

- The data migration itself.

## Explicit insight reviews

`insight_reviews.json` is an optional local review history. `scholion insight-snapshot`
previews the changes and returns a fingerprint; `--confirm <fingerprint>` saves
that exact review. A changed input requires a fresh preview. The file keeps
item identifiers, source/rule fingerprints and comparison metadata, not a
second copy of the measurement series. Reading Today or upgrading never writes
it. Keep it with its originating profile; a different profile is not a valid
comparison baseline.

`scholion overview --period 30` selects the summary window (30, 90 or 365 days).
Its `attention` field includes all items, reasons, source facts and the period
summary. `--visit-sheet --agenda-id <id>` selects agenda items, repeated for
multiple IDs; `--no-agenda` selects none. Omission retains all current items.
The MCP `sch_overview` tool accepts the same period and comma-separated
`agenda_ids` (an empty string selects none); `sch_insight_snapshot` implements
the same preview and confirmation protocol. Existing overview fields remain
available to integrations.

### Dated response observations

`focus_log.json` retains its existing `entries`. Its optional `responses` list
stores `{date, response: {system, medication, aspect, change}, note, source}`.
`source` is `patient_report`; `note` preserves the person's words. `aspect` is
`symptom`, `function` or `tolerability`; `change` is `better`, `worse`, `unchanged`
or `mixed`. A date/system/medication/aspect identifies one editable observation;
other observations and the ordinary journal are preserved. Use `focus-log` with
`--response-system`, `--response-medication`, `--response-aspect`,
`--response-change` and `--note`, the Today form, or `sch_focus_log` with the same
underscored parameter names. These observations feed system insights and the
visit brief even without laboratory measurements. They do not establish a
causal treatment effect. User-entered words retain their original language.


The shared attention feed evaluates three independent rolling windows: 365,
90 and 30 days. A comparison needs at least four comparable observations, at
least two in each calendar half, and a span of at least 180, 45 or 15 days,
respectively. These are descriptive display criteria, not clinical significance
thresholds. Recent directions remain forming; disagreement with the annual
direction stays visible. No points are interpolated and a monthly device mean
is never expanded into daily observations. Missing trend data do not create a
test recommendation. A single recent exact reading within its recorded bounds
can be displayed as within range without establishing a direction of change.

### System insight context

Attention highlights carry `context.genetics` and `context.lifestyle`, with
`causal: false`. Genetic context reuses the system panel's position reader and
its quality, evidence and clinical-support guards. `context_summary` highlights
only a supported common-variant association matching an exact recent laboratory
abnormality; one observation suffices for this comparison but never for a trend.
Normal and opposite-direction readings are preserved beside the association.
GenCC gene membership alone is not a personal predisposition.

Lifestyle entries retain their source, date and aggregation. Qualified wearable
changes are described alongside laboratory observations only when their periods
overlap. Reviewed profile notes are linked only by explicit watched markers and
are not reused when newer watched measurements have arrived. Missing diet or
habit information is not inferred. These context fields are shared by overview,
visit-sheet, CLI and MCP responses. No additional genotype calculation or
external identifier lookup is started to build an insight.

## Mitochondrial analysis from BAM

Open **Genome → Mitochondria** to see prerequisites and saved results. Select
a BAM from that section and keep its BAI or CSI index beside it. The
command line offers the same preview with `scholion mitochondria` and runs
and saves the analysis with `scholion mitochondria --yes`. In MCP and
plugins the matching tool is `sch_mitochondria`, with `confirm: true` after
the person approves. The report belongs to the selected profile and is saved
locally in `profile/mitochondria.json`. Changes to the BAM, index, reference,
tree, tools or analysis rules mark the earlier report as saved history. When
only the local ClinVar snapshot changes, a confirmed update annotates the
saved variants. View progress by reopening the report or running
`scholion mitochondria` in another terminal. Stop a running job from the web
view or with `scholion mitochondria --cancel`. Failure and cancellation preserve
the earlier report.

Install Java, samtools and the `scholion[genome]` extra. On Windows, use a Linux
environment for the analysis because pysam does not provide native Windows
wheels. In the Scholion data
directory create `mtDNA-tools`. Copy the JAR from
[Mutserve 2.0.3](https://github.com/seppinho/mutserve/releases/tag/v2.0.3) to
`mtDNA-tools/mutserve.jar` and the JAR from
[HaploGrep 3.3.2](https://github.com/genepi/haplogrep3/releases/tag/v3.3.2) to
`mtDNA-tools/haplogrep3.jar`. Unpack
[PhyloTree rCRS 17.3](https://github.com/genepi/phylotree-rcrs-17/releases/tag/17.3)
into `mtDNA-tools/tree/` so that `tree.yaml` and `rcrs.fasta` are directly
inside it alongside the rest of the tree files. Use `SCHOLION_MTDNA_TOOLS`
to point to a shared installation. With multiple profiles, explicitly choose
the BAM in each profile. For a single profile, `SCHOLION_GENOME_BAM` can
point to a file for a local run.

The screen uses mitochondrial alignments and filters on base and mapping
quality. A reported fraction is a fraction of usable reads from this sample.
The estimated maternal haplogroup uses well-read predominant alleles and
PhyloTree. A local indexed GRCh38 ClinVar snapshot can add the classification
of the exact alternate allele. It is optional and is never downloaded by this
analysis. Large rearrangements and mitochondrial DNA copy number require
different methods. See the [ClinGen mitochondrial interpretation
specifications](https://pubmed.ncbi.nlm.nih.gov/32906214/) for clinical use.

The mitochondrial record includes a specimen passport. Enter the sample material
and collection date in the Genome view or pass `--sample-material blood` and
`--sample-date YYYY-MM` (or `YYYY-MM-DD`). The corresponding MCP parameters are
`sample_material` and `sample_date`. Leave these unknown if the original sample
information is unavailable. The processing date, source identity, reference,
method and annotation version are recorded separately. Reprocessing adds a
versioned observation only when a scientific result or specimen information
changes. Comparisons use the same exact observed allele, compatible method,
reference, material and established collection dates. A missing call is never
counted as a reference genotype, and a change in read fraction is not a clinical
change. The report explicitly records unexcluded NUMTs, contamination and the
absence of independent specimen validation. A local ClinVar exact allele match
has its own clinical annotation scope. It is kept separate from biological
origin and research metrics.

## Paternal Y lineage

Genome → Mitochondria and ancestry → Paternal Y lineage uses a local indexed BAM or CRAM, the matching
indexed GRCh37/38 reference and the optional `scholion[genome]` extra. With a
person's explicit confirmation, download the pinned public reference using
`scholion y-lineage --prepare-data --yes` or the **Download** button. The source
reference is [YFull YTree](https://github.com/YFullTeam/YTree) 13.05.0 (CC BY 4.0) as
adapted by [ybyra](https://github.com/tpinotti/ybyra/tree/79315bdc02c77e6b719b39fc54f44c8b7b7b6e7a/trees/yfull).
The exact source commit, release, license and checksums are kept in the method
record. Assets are downloaded at runtime and SHA-256 verified. The download
requests only fixed public URLs. No genomic records are sent. Configure a
shared public-data folder with `SCHOLION_YDNA_DATA` if needed.

Run `scholion y-lineage --yes` with consent or use **Determine Y lineage** in
Genome. MCP exposes equivalent preview, preparation and analysis via
`sch_y_lineage`. Only non-pseudoautosomal SNPs of the verified reference are
used. Placement needs concordant adequately deep observations of marker alleles
with mapping and base quality of at least 30 and both read orientations. Missing
markers are unknown. Disconnected tree branches and unresolved conflicting
reads prevent a more specific placement. The result is stored in the current
profile as `y_lineage.json` and shown on Overview when available. A change to the
source or tree invalidates its currency until reanalysis. Cancel with
`scholion y-lineage --cancel`. For Windows, use a compatible Linux environment
for the optional genome dependencies. Y lineage describes one paternal line,
without a medical risk score or an estimate of overall ancestry.

The selected secondary-findings standard is stored in `secondary_findings.json` in the profile. It selects the corresponding screening table and its provenance; previous standards retain their independent results.
