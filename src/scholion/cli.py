"""The CLI entry point: one entry for the Claude skill (scripts) and for manual checks.

Examples:
  python -m scholion drug clopidogrel
  python -m scholion labs
  python -m scholion suggest-tests
  python -m scholion profile
  # JSON output for machine processing:
  python -m scholion drug statins --json
"""
from __future__ import annotations
import argparse
from functools import partial
import json
import os
import sys
from typing import Any
from pathlib import Path

from . import core as _core
from . import core, engine, format as fmt
from . import i18n as _i18n
from .i18n import t as _t


def _add_setup_commands(sub, common) -> None:
    """Setting the tool up and reading about it: init, demo, skill, doc."""
    # The initial set-up. It stands first for a reason: it is the only command needed
    # by a person who does not yet have a single file of their own.
    ini = sub.add_parser("init", parents=[common],
                         help="create the data directory and lay out the profile templates")
    ini.add_argument("--demo", action="store_true",
                     help="lay out a synthetic demo profile instead of empty templates")
    ini.add_argument("--force", action="store_true",
                     help="overwrite files that already exist")
    ini.add_argument("--dir", help="profile directory (the user's one by default)")
    ini.add_argument("--sex", choices=["male", "female"], default=None,
                     help="record the sex now: six reference intervals depend on it")
    ini.add_argument("--birth-year", type=int, default=None, help="record the year of birth now")
    ini.add_argument("--subject", choices=["reference"], default=None,
                     help="lay the profile out for a published reference sample (the demo genome), "
                          "not for you: every file says so, and the reference genome is read beside it")
    # The external tools are asked about at the end of `init` and nowhere else.
    # There is no post-install hook in a wheel — pip runs no code of ours after
    # unpacking — so «ask at install time» has to mean «ask at first run», and
    # `init` is the first run by definition.
    ini.add_argument("--yes", "-y", action="store_true",
                     help="answer yes to the question about external tools (install them)")
    ini.add_argument("--no-tools", action="store_true",
                     help="do not ask about external tools at all")
    # 0.6.0, task 192: `init --patient` makes a container for one more person.
    ini.add_argument("--id", dest="container_id", metavar="ID",
                     help="with --patient: the clinic's own ID for the new container "
                          "(3-32 letters, digits, hyphens; p-xxxxxx is made up otherwise)")
    ini.add_argument("--label", metavar="TEXT",
                     help="with --patient: a label printed only on this machine, never to a model")
    ini.add_argument("--root", metavar="DIR",
                     help="with the first --patient: the folder new containers are made under")

    sub.add_parser("patients", parents=[common],
                   help="the containers on this workstation, one per person, and the active one")
    us = sub.add_parser("use", parents=[common],
                        help="make another container the active one: every later command reads it")
    us.add_argument("id", metavar="ID", help="the container's ID (`patients` lists them)")

    ex = sub.add_parser("export", parents=[common],
                        help="export a registered container, including owned external storage")
    ex.add_argument("--to", required=True, metavar="ARCHIVE", help="new local .tar.gz archive")
    er = sub.add_parser("erase", parents=[common],
                        help="preview erasure of an inactive container; nothing removed by default")
    er.add_argument("--confirm", default="", metavar="ID", help="repeat the exact container ID")
    er.add_argument("--digest", default="", help="digest printed by the erasure preview")

    dm = sub.add_parser("demo", parents=[common],
                        help="build a synthetic demo profile (a fictional person)")
    dm.add_argument("--out", help="profile directory (<data>/demo/profile by default)")
    dm.add_argument("--force", action="store_true",
                    help="write even if the directory holds unmarked data")

    # The instruction for an external model. The command is needed precisely because after
    # `pip install` the file lies inside site-packages: naming that path to a person is
    # impossible, while the model needs it in full.
    sk = sub.add_parser("skill", parents=[common],
                        help="the instruction for an external model — the short entry by default, --full for all of it")
    sk.add_argument("--path", action="store_true", help="print only the path to the file")
    sk.add_argument("--full", action="store_true",
                    help="the FULL instruction (INSTRUCTION.md) instead of the short entry")
    sk.add_argument("--rules", action="store_true",
                    help="the canon of the assistant's rules instead of the instruction (ASSISTANT-RULES.md)")
    sk.add_argument("--install", nargs="?", const="", default=None, metavar="DIR",
                    help="copy the entry into a skills folder (default ~/.agents/skills/scholion/) "
                         "and record this build beside it, so selfcheck can tell a stale copy")

    # The same reason `skill` exists. A `pip install` gets `src/scholion` and
    # nothing else, while the output sends the reader to README nine times, to
    # PREPARING-THE-GENOME four and to DATA-LAYOUT twice — files that are not on
    # a PyPI user's disk, in a repository that is not open yet. `limits` was
    # advising people to read something they had no way to reach.
    dc = sub.add_parser("doc", parents=[common],
                        help="print a document the output refers to (no argument — the list)")
    dc.add_argument("name", nargs="?", help="which document; omit to list them")
    dc.add_argument("--path", action="store_true", help="print only the path to the file")


def _add_answers_commands(sub, common) -> None:
    """The questions a person asks of their data: a drug, labs, the profile, a gene, a system."""
    d = sub.add_parser("drug", parents=[common], help="check a drug against the pharmacogenetics")
    d.add_argument("name", help="the name of the drug (Russian/English)")

    l = sub.add_parser("labs", parents=[common], help="lab analysis: flags + trends")
    l.add_argument("markers", nargs="*", help="marker keys (all of them by default)")
    l.add_argument("--history", action="store_true", help="include readings older than one year")

    sub.add_parser("suggest-tests", parents=[common], help="which tests it makes sense to take")
    prf = sub.add_parser("profile", parents=[common],
                         help="a snapshot of the profile (what is loaded); also sets sex "
                              "and year of birth, which several reference intervals need")
    prf.add_argument("--sex", choices=["male", "female"], default=None,
                     help="six markers keep a sex-specific interval; without this the "
                          "corridor is not shown rather than guessed")
    prf.add_argument("--birth-year", type=int, default=None,
                     help="year of birth — age-banded rows on a lab form need it")
    # The choices come from the build, not from this line: a list typed here goes
    # stale the day a third reader is added, and then the command refuses a device
    # the application can read. `none` is a real answer — «I do not wear one» — and
    # not the same state as never having been asked.
    from . import core as _core
    from .wearables import KINDS as _KINDS
    prf.add_argument("--wearable", choices=[k["source"] for k in _KINDS] + [_core.NO_WEARABLE],
                     default=None,
                     help="which device answers where two of them measured the same thing; "
                          "without it such a metric is shown from both and enters no "
                          f"conclusion. `{_core.NO_WEARABLE}` records that there is no "
                          "wearable, so nothing asks again")
    prf.add_argument("--cgm-timezones", metavar="JSON_FILE",
                     help="record report SHA256 to explicit IANA timezone mappings from a local JSON file")
    prf.add_argument("--height-cm", type=float, default=None,
                     help="height in centimetres — the body-mass index is computed from it, "
                          "and without it nothing that needs a height is shown. The page has "
                          "always had this field; the command had not.")
    prf.add_argument("--ancestry", choices=list(_core.ANCESTRIES), default=None,
                     help="explicit override of the reference superpopulation for polygenic "
                          "scores; otherwise the population determined from the genome is "
                          "used automatically when available")

    g = sub.add_parser("genome", parents=[common], help="look a locus up in the full VCF (rsID or --gene)")
    g.add_argument("rsid", nargs="?", help="rsID (e.g. rs4149056)")
    g.add_argument("--gene", help="look for all the loci of a gene")
    knowledge = sub.add_parser("gene-knowledge", parents=[common],
                               help="retained variant effects, genotype meanings and exact sources; no genome lookup")
    knowledge.add_argument("gene", help="human gene symbol or HGNC identifier")
    knowledge.add_argument("--variant", default="", help="rsID, protein change or exact source feature")
    knowledge.add_argument("--query", default="", help="filter source descriptions and identifiers")
    knowledge.add_argument("--kind", choices=["natural", "experimental", "all"], default="natural")
    knowledge.add_argument("--offset", type=int, default=0)
    knowledge.add_argument("--limit", type=int, default=20)
    knowledge.add_argument("--xlsx", type=Path, help="save the REVIEW table to a new local Excel file")

    rx = sub.add_parser("prescription", parents=[common],
                        help="a second opinion on a NEW prescription: PGx + interactions + monitoring")
    rx.add_argument("name", help="the name of the drug (Russian/English)")

    sub.add_parser("metrics", parents=[common], help="personal health metrics (sleep/weight/BMI/trends)")
    sub.add_parser("focus", parents=[common],
                   help="the focus of attention: the current task, the live metric, the levers, the journal")
    sub.add_parser("brief", parents=[common],
                   help="the lifestyle brief: live numbers + curated wordings")
    life=sub.add_parser("lifestyle", parents=[common], help="lifestyle (wearables): monthly trends + body composition")
    life.add_argument('--cgm-report', default='', help='read a saved CGM PDF revision by source SHA-256')
    sub.add_parser("goal", parents=[common], help="your goal for the metrics, on live data")
    _gs = sub.add_parser("goal-suggest", parents=[common],
                         help="propose a goal from your own series and the published guidelines")
    _gs.add_argument("--write", action="store_true",
                     help="write the proposals into profile/health_goals.json (nothing is "
                          "written without this)")
    cv = sub.add_parser("clinvar", parents=[common],
                        help="clinically significant findings (ClinVar × VCF)")
    # The scan table carries no gene column, so a gene is matched by COORDINATE:
    # resolve the symbol to its region and ask which findings sit inside it. The
    # alternative — leaving the layer unaskable by gene — is what produced «there
    # is nothing to say about these genes» about a table holding 386 findings.
    cv.add_argument("--gene", help="only the findings that fall inside this gene")
    cv.add_argument("--limit", type=int, help="maximum findings to show; 0 shows all")
    sub.add_parser("acmg", parents=[common], help="secondary findings according to the selected standard")
    sf = sub.add_parser("secondary-standard", parents=[common],
                        help="select the secondary-findings standard for this profile")
    sf.add_argument("standard", nargs="?", choices=("acmg-sf-v3.3", "romg-2018-v2"))
    sc = sub.add_parser("screen", parents=[common],
                        help="screening by class of disease: what this build holds for a class, "
                             "gene by gene, and what it does not hold at all")
    sc.add_argument("disease_class", nargs="?",
                    help="the class (either language); omitted, the classes are listed")
    sy = sub.add_parser("system", parents=[common],
                        help="one body system of the radar as a card: laboratory now, movement, "
                             "the genetic half and how much of it was read, the prescriptions "
                             "acting on it, the clinician's target, what to test, and the "
                             "questions for the clinician — in three baskets, never silently empty")
    sy.add_argument("--all", action="store_true",
                    help="read every system card together in one fresh reading")
    sy.add_argument("key", nargs="?",
                    help="the system's key (thyroid, lipids, …); omitted, the systems are listed")
    pn = sub.add_parser("panel", parents=[common],
                        help="the genetic panel of one body system as the catalogue describes it — "
                             "every position, its sentence per genotype, the guideline or study it "
                             "rests on, what it expects of a marker, who signed it; no genome, no labs")
    pn.add_argument("key", nargs="?", help="the system's key; omitted, the panels are listed")
    sy.add_argument("--register", choices=["patient", "clinician"], default="patient",
                    help="the density of the same facts: the clinician's register adds rsID, "
                             "genotype, depth, classification, submitter and the gate's counts; "
                             "the verdict is the same in both")

    pg = sub.add_parser("prs", parents=[common], help="polygenic scores: read results or recalculate pinned models")
    pg.add_argument("--search", metavar="TEXT", help="search the public PGS snapshot without downloading weights")
    pg.add_argument("--offset", type=int, default=0, help="first catalogue result")
    pg.add_argument("--explore", metavar="ID", help="preview a separate exploratory PGS calculation")
    pg.add_argument("--bam", action="store_true", help="also allow targeted reading of missing sites from BAM")
    pg.add_argument("--remember", action="store_true", help="save a separate local run record")
    pg.add_argument("--history", action="store_true", help="show optional PGS history for this profile")
    pg.add_argument("--review-catalog", action="store_true", help="compare a staged public catalogue snapshot")
    pg.add_argument("--compare", metavar="PRIMARY_ID", help="preview a separate two-model comparison")
    pg.add_argument("--alternative", metavar="PGS_ID", help="choose a reviewed comparison model")
    pg.add_argument("--recalculate", action="store_true", help="preview an installed-package PGS recalculation")
    pg.add_argument("--yes", action="store_true", help="confirm --recalculate or --compare")
    pg.add_argument("--scoring-vcf", metavar="PATH", help="called scoring-site VCF; missing raw-VCF rows are never imputed")
    sub.add_parser("longevity", parents=[common], help="the longevity layer (LongevityMap): APOE ε + markers")
    sub.add_parser("lipid-genetics", parents=[common],
                   help="the inherited side of the lipid profile: PCSK9 carriage + Lp(a)")


def _add_ingest_commands(sub, common) -> None:
    """Reading folders in: forms, studies, wearables, and the checks over what was read."""
    ig = sub.add_parser("ingest-labs", parents=[common], help="extract markers from the PDFs in a folder → labs.json")
    ig.add_argument("folder", help="the folder with the laboratory PDFs")
    ig.add_argument("--force", action="store_true", help="reprocess every file (ignore the manifest)")
    archive = ig.add_mutually_exclusive_group()
    archive.add_argument("--dry-run", action="store_true", help="compare laboratory files with the profile without writing")
    archive.add_argument("--approve", default=None, metavar="TOKEN", help="apply the matching laboratory preview")
    archive.add_argument("--archive-preview", action="store_true",
                         help="preview self-contained forms in a PDF archive without writing")
    archive.add_argument("--approve-archive", default="", metavar="TOKEN",
                         help="apply only the still-matching reviewed archive preview")

    ist = sub.add_parser("ingest-studies", parents=[common],
                         help="extract doctors' CONCLUSIONS and instrumental studies "
                              "(ECG/ultrasound/MRI/consultations) from the PDFs in a folder → studies.json")
    ist.add_argument("folder", nargs="?", help="the folder with the PDFs (the studies folder by default)")
    ist.add_argument("--dry-run", action="store_true", help="preview studies/CGM import without writing")
    ist.add_argument("--approve", default="", help="apply only the matching studies import preview")
    ist.add_argument("--force", action="store_true", help="re-read every file")

    igw = sub.add_parser("ingest-wearable", parents=[common],
                         help="rebuild the lifestyle layer from a wearable export — Garmin or "
                              "WHOOP, recognised by what is inside it (with a backup)")
    igw.add_argument("folder", nargs="?",
                     help="the export folder or zip (looked for in raw/wearables/ by default)")
    igw.add_argument("--device", choices=["garmin", "whoop"], default=None,
                     help="read it only if it is this device; without it the file itself decides")

    igg = sub.add_parser("ingest-garmin", parents=[common],
                         help="rebuild the lifestyle layer from a Garmin export → profile/wearable_trends.json (with a backup)")
    igg.add_argument("folder", nargs="?", help="the garmin_export folder (found automatically next to the project by default)")

    rc = sub.add_parser("reconcile", parents=[common],
                        help="a completeness audit: check every PDF form against labs.json (gaps/discrepancies/unreadable)")
    rc.add_argument("--lab-dir", help="the folder with the forms (../Лабораторные исследования or SCHOLION_LABS_DIR by default)")
    rc.add_argument("--ocr", action="store_true", help="OCR for scans with no text layer (needs pdftoppm+tesseract)")

    sc = sub.add_parser("selfcheck", parents=[common],
                        help="a quick self-check of the labs' integrity (a banner: unreadable/gaps) — runs at start-up")
    sc.add_argument("--lab-dir", help="the folder with the forms (../Лабораторные исследования or SCHOLION_LABS_DIR by default)")

    pa = sub.add_parser("phenoage", parents=[common],
                        help="biological age (PhenoAge, Levine 2018) — STRICTLY from a single panel")
    pa.add_argument("panel", nargs="?", default="latest",
                    help="the panel's month YYYY-MM or latest (latest by default)")
    pa.add_argument("--panels", action="store_true", help="an overview of every panel and its completeness")
    pa.add_argument("--track", action="store_true",
                    help="append the result to profile/biological_age_history.md (a complete panel only)")

    pv = sub.add_parser("provenance", parents=[common],
                        help="the REVERSE check: every point of the profile → its source form (catches typos and wrong indices)")
    pv.add_argument("--refresh", action="store_true", help="rebuild the provenance (run reconcile) before the check")
    pv.add_argument("--marker", help="check a single marker only")
    pv.add_argument("--lab-dir", help="the folder with the forms (for --refresh)")

    ac = sub.add_parser("acmg-scan", parents=[common],
                        help="run the ACMG secondary-findings screen over your VCF and write "
                             "the table `acmg` reads (needs the published ClinVar VCF for YOUR "
                             "build; no bcftools, no index)")
    ac.add_argument("--clinvar", help="the published ClinVar VCF (also SCHOLION_CLINVAR_VCF); "
                                      "without it the command prints the one download it needs")
    ac.add_argument("--out-dir", help="where to write the table (the genome folder by default)")
    ac.add_argument("--verify-only", action="store_true",
                    help="verify saved content after a move without repeating the clinical scan")

    sub.add_parser("capabilities", parents=[common],
                   help="what this build can do — every command, what it does, "
                        "whether it writes, and which entry points carry it")
    sub.add_parser("flag-rate", parents=[common],
                   help="on what share of objects each flag fired — the cheap check this "
                        "project asks for before any interpretation")
    sub.add_parser("array", parents=[common],
                   help="a consumer genotyping array: which catalogue loci it carries, "
                        "which failed to call, and which it does not carry at all")


def _add_curation_commands(sub, common) -> None:
    """Teaching the dictionaries what a form printed, and how two draws of one day relate."""
    mkp = sub.add_parser("marker", parents=[common],
                         help="locally added marker entries: list, propose, confirm, drop. "
                              "A proposal describes what a row is CALLED — never a value")
    mkp.add_argument("--propose", metavar="KEY", default="",
                     help="canonical key for a new entry")
    mkp.add_argument("--names", default="",
                     help="printed names that recognise the row, separated by «;»")
    mkp.add_argument("--names-en", default="", help="the same in English, if the form is English")
    mkp.add_argument("--unit", default="", help="the unit as printed on the form")
    mkp.add_argument("--direction", default="", choices=["", "higher_better", "lower_better"])
    mkp.add_argument("--loinc", default="", help="LOINC code, if one is known")
    mkp.add_argument("--confirm", metavar="KEY", default="",
                     help="vouch for an entry — from here it may flag")
    mkp.add_argument("--drop", metavar="KEY", default="", help="remove a local entry")
    mkp.add_argument("--propose-unit", nargs=2, metavar=("MARKER", "UNIT"), default=None,
                     help="propose that a printed unit form belongs to a marker; add "
                          "--factor or --refuse-reason")
    mkp.add_argument("--factor", type=float, default=None,
                     help="conversion factor to the canonical unit — NOT applied until confirmed")
    mkp.add_argument("--refuse-reason", default="",
                     help="propose instead that this form cannot be converted at all")
    mkp.add_argument("--propose-row-rule", metavar="PATTERN", default="",
                     help="propose a rule for a multi-line reference block")
    mkp.add_argument("--rule-kind", choices=["alien", "label"], default="alien")
    mkp.add_argument("--example", default="",
                     help="the SHAPE of the row that produced the pattern (required)")
    ldp = sub.add_parser("lab-draw", parents=[common],
                         help="explain a day that holds two draws: why the repeat, and what "
                              "happened between them")
    ldp.add_argument("--day", required=True, help="the day, YYYY-MM-DD")
    ldp.add_argument("--reason", default="", help="why the test was repeated that day")
    ldp.add_argument("--between", default="", help="what happened between the two draws — "
                                                   "a procedure, a dose, a load")
    ldp.add_argument("--marker", default="", help="apply to one marker only (default: all "
                                                  "markers measured twice that day)")


def _add_maintenance_commands(sub, common) -> None:
    """The build itself: its version, updating it, recomputing after it, its sources, its limits."""
    vr = sub.add_parser("version", parents=[common],
                        help="this build and its age, the version your data was last used with, "
                             "and what the releases in between ask you to recompute")
    vr.add_argument("--since", default=None,
                    help="list what every release after this version asks (e.g. 0.4.8)")
    vr.add_argument("--seen", action="store_true",
                    help="record that your data is now used with this build")
    vr.add_argument("--check", action="store_true",
                    help="ask PyPI whether a newer version exists (one request, only now)")
    upd = sub.add_parser("update", parents=[common],
                         help="is a newer build out (PyPI at most once a day, never offline), and how it "
                              "installs in this environment; --yes installs it")
    upd.add_argument("--yes", action="store_true",
                     help="install the newer build now — only after the person said yes")
    rcp = sub.add_parser("recompute", parents=[common],
                         help="what the releases since your data's version ask to recompute, and the "
                              "genome steps your data lacks; runs them with visible progress after --yes")
    rcp.add_argument("--yes", action="store_true",
                     help="run every step that is ready, one after another, printing how far each is")
    rcp.add_argument("--status", action="store_true", help="how far the running or last recompute is")
    rcp.add_argument("--stop", action="store_true",
                     help="stop a running recompute after the item it is reading")
    rcp.add_argument("--since", default=None,
                     help="plan from this version instead of the one your data recorded (e.g. 0.4.8)")
    sub.add_parser("coverage", parents=[common],
                   help="measure, from your alignment (BAM) with samtools, how well every gene the "
                        "panels read was read, so «nothing found» over a gene stops being a "
                        "statement about the file")
    sub.add_parser("genotype-sites", parents=[common],
                   help="genotype every catalogue position from your alignment (BAM) with bcftools, so "
                        "a position missing from the VCF reads as the reference instead of as not read")
    srcp = sub.add_parser("sources", parents=[common],
                          help="the external reference sources this build mirrors, "
                               "when each was last imported, and what has to be done by hand")
    srcp.add_argument("--refresh", action="store_true",
                      help="import the sources that can be automated (reaches the network)")
    srcp.add_argument("--only", default="", help="refresh one source by id (e.g. cpic)")
    srcp.add_argument("--accept", default="", metavar="TOKEN", help="accept a staged gene/variant source comparison")
    srcp.add_argument("--diff", default="", metavar="TOKEN", help="read all changes through paged source comparisons")
    srcp.add_argument("--offset", type=int, default=0)
    srcp.add_argument("--limit", type=int, default=20)
    srcp.add_argument("--status", action="store_true", help="show reference update progress and schedule")
    srcp.add_argument("--stop", action="store_true", help="cancel the running reference check")
    srcp.add_argument("--discard", action="store_true", help="discard a staged reference comparison")
    srcp.add_argument("--schedule", choices=["off", "1", "2", "3", "6", "12"],
                      help="opt in to calendar-month checks while the app is open, or turn them off")
    srcp.add_argument("--check-due", action="store_true", help="run an opted-in reference check if due")
    asi = sub.add_parser("assistant", parents=[common],
                         help="what the application does by itself, what the assistant adds and how to connect it")
    asi.add_argument("--context", action="store_true",
                     help="build the text to paste into ANY model (contains personal data)")
    asi.add_argument("--out", help="save the context to a file instead of printing it")

    # --- parity with the web interface: what used to be available only in the tabs ----
    # No new computations appear here: these are entry points to the same engine functions
    # that the web calls. The project's rule — a capability lands in the engine, the CLI and
    # the web at the same time; a divergence is caught by tests/test_parity.py.
    ov = sub.add_parser("overview", parents=[common],
                        help="the main screen summary: red flags, gaps, counters")
    ov.add_argument("--visit-sheet", action="store_true", help="prepare a source-bound visit handout")
    ov.add_argument("--reference-appendix", action="store_true",
                    help="include a separate reference appendix with the visit handout")
    ov.add_argument("--period", type=int, choices=(30, 90, 365), default=365,
                    help="observation window for the shared attention summary")
    ov.add_argument("--agenda-id", action="append", help="include this feed item in the visit sheet; repeat to select more")
    ov.add_argument("--no-agenda", action="store_true", help="prepare the handout without attention items")
    ov.add_argument("--compact", action="store_true", help="prepare a short visit-specific handout")
    ov.add_argument("--visit-system", action="append", help="system in this visit; repeat to select more")
    ov.add_argument("--visit-panel", action="append", help="thematic gene panel selected for this visit")
    ov.add_argument("--visit-focus", default="", help="the patient or clinician's question for this visit")
    rev = sub.add_parser("insight-snapshot", parents=[common],
                         help="preview a local review snapshot; save only with its confirmation fingerprint")
    rev.add_argument("--confirm", default="", help="fingerprint from the preview")
    sub.add_parser("second-opinion", parents=[common],
                   help="a second look before a visit: deviations + the PGx watchlist + what to take")
    sub.add_parser("radar", parents=[common],
                   help="the health index by body system (0–100) and how it moves")
    sub.add_parser("medications", parents=[common], help="the current treatment scheme (a list)")
    mt = sub.add_parser("mitochondria", parents=[common],
                        help="read or run the local mitochondrial BAM analysis")
    mt.add_argument("--yes", action="store_true", help="run and save the analysis")
    mt.add_argument("--cancel", action="store_true", help="stop the running analysis and retain the saved result")
    mt.add_argument("--sample-material", choices=("unknown", "blood", "saliva", "buccal", "muscle", "urine", "other"),
                    help="explicitly recorded material of the selected alignment specimen")
    mt.add_argument("--sample-date", help="collection date (YYYY-MM or YYYY-MM-DD; empty means unknown)")
    y = sub.add_parser("y-lineage", parents=[common], help="read or run local Y chromosome lineage analysis")
    y.add_argument("--yes", action="store_true", help="confirm the requested operation")
    y.add_argument("--prepare-data", action="store_true", help="download the pinned, licensed public YFull reference data")
    y.add_argument("--cancel", action="store_true", help="cancel the running analysis")
    sub.add_parser("genome-status", parents=[common],
                   help="the state of the genome base: is the VCF connected, is there an index, gaps")
    sub.add_parser("genome-updates", parents=[common],
                   help="what the latest check against a fresh ClinVar has brought")
    lp = sub.add_parser("limits", parents=[common],
                        help="what cannot be said from this data, why, and what would close it")
    # Task 5. The weak list existed as a BED since 0.4.8 and no door reached it.
    lp.add_argument("--bed", action="store_true",
                    help="the genes a «nothing found» cannot rest on, as a BED a laboratory can re-read")
    lp.add_argument("--exact", action="store_true",
                    help="with --bed, measure precise low-depth intervals in the selected alignment")
    lp.add_argument("--panel", action="append", default=[],
                    help="only genes of this panel (ACMG, ROMG, PGX, HLA …); repeatable, or comma-separated")
    lp.add_argument("--out", default="",
                    help="write the BED to this file instead of printing it")
    sub.add_parser("evidence-levels", parents=[common],
                   help="the legend of evidence levels A–E carried by every genetic statement")
    sub.add_parser("markers", parents=[common],
                   help="the catalogue of the profile's markers: key, name, units, reference range")


def _add_records_commands(sub, common) -> None:
    """Writing a value somebody typed: a lab point, a metric, a prescription, a target, a folder."""
    al = sub.add_parser("add-lab", parents=[common], help="add a marker point to the profile")
    al.add_argument("marker", help="the marker key (see markers)")
    al.add_argument("date", help="the date of the point: YYYY-MM or YYYY-MM-DD")
    al.add_argument("value", type=float)
    al.add_argument("--name")
    # Required for a marker that is not yet in the profile: a number whose unit is
    # unknown cannot be compared with a threshold, and the thresholds do not name
    # their unit. An unrecognised unit is refused with the list of accepted ones.
    al.add_argument("--unit", help="the unit of the value — required for a new marker; "
                                   "a non-canonical unit is converted (e.g. mg/dL → mmol/L)")
    al.add_argument("--confirm-exact", action="store_true", help="replace a limit at this value with an exact result")
    al.add_argument("--ref-low", type=float); al.add_argument("--ref-high", type=float)
    al.add_argument("--direction", help="higher_worse | lower_worse (if it is known)")
    al.add_argument("--new", action="store_true",
                    help="create a marker the dictionary does not know (a unit is required). "
                         "Without this flag an unrecognised name is refused with suggestions, "
                         "so that a typo cannot open a second series of the same test")

    red = sub.add_parser("redact", parents=[common],
                         help="strip your identifiers out of text before you publish it")
    red.add_argument("path", nargs="?", default="-",
                     help="a file, or - to read standard input")
    red.add_argument("--write", default="",
                     help="write the cleaned text to this file instead of printing it")

    imp = sub.add_parser("import-labs", parents=[common],
                         help="import a panel of results from a CSV/TSV file")
    imp.add_argument("path", help="the file: columns marker,date,value,unit[,ref_low,ref_high,note]. "
                                  "A filled-in example ships as templates/panel-template.csv")
    imp.add_argument("--dry-run", action="store_true",
                     help="check and report, write nothing")

    sub.add_parser("mcp", parents=[common],
                   help="speak the Model Context Protocol over stdin/stdout, so a model can "
                        "call the same tools the plugin registers")

    fhi = sub.add_parser("import-fhir", parents=[common],
                         help="import laboratory results from a FHIR R4 Bundle (a portal export, "
                              "Apple Health clinical records, an EHR download)")
    fhi.add_argument("path", help="the bundle: a .json file whose resourceType is Bundle")
    fhi.add_argument("--dry-run", action="store_true",
                     help="say what it would take and write nothing")

    amt = sub.add_parser("add-metric", parents=[common],
                         help="add a point of a personal metric (weight, sleep, blood pressure…)")
    amt.add_argument("metric", help="the metric key")
    amt.add_argument("date", help="YYYY-MM or YYYY-MM-DD")
    amt.add_argument("value", type=float)
    amt.add_argument("--name"); amt.add_argument("--unit")

    am = sub.add_parser("add-med", parents=[common],
                        help="add a drug to the scheme; a name already there is updated, "
                             "keeping its status unless --status says otherwise")
    am.add_argument("name"); am.add_argument("--dose", default=""); am.add_argument("--note", default="")
    am.add_argument("--start-date", help="recorded start, YYYY-MM-DD or YYYY-MM; never inferred")
    am.add_argument("--control-marker", help="marker key of an explicitly prescribed control")
    am.add_argument("--control-from", help="first acceptable draw date, YYYY-MM-DD")
    am.add_argument("--control-due", help="recorded control deadline, YYYY-MM-DD")
    am.add_argument("--control-source", help="source of this dated plan; all four control flags are required")
    am.add_argument("--status", default=None,
                    help="active / paused / stopped, or a word of your own; only entries "
                         "whose status begins with `active` or `course` take part in the "
                         "checks, and an entry with none recorded is counted as current "
                         "and said to be")

    rm = sub.add_parser("remove-med", parents=[common], help="remove a drug from the scheme")
    rm.add_argument("name")

    fl = sub.add_parser("focus-log", parents=[common],
                        help="mark an episode for the focus of attention (alcohol, a drug, a late dinner)")
    fl.add_argument("date", help="YYYY-MM-DD")
    fl.add_argument("--alcohol", default="")
    # The yes/no factors are the journal's own, declared in profile/focus.json
    # (task 176). `--atenolol` named one person's prescription in a public command;
    # it stays as a synonym of `--factor atenolol` and is no longer listed.
    fl.add_argument("--factor", action="append", default=[], metavar="NAME",
                    help="a yes/no factor of the journal, as profile/focus.json names it; repeat for several")
    fl.add_argument("--atenolol", action="store_true", help=argparse.SUPPRESS)
    fl.add_argument("--late-meal", action="store_true"); fl.add_argument("--note", default="")

    for field in ("system", "medication", "aspect", "change"):
        fl.add_argument("--response-" + field, default="", help="patient-reported response: " + field)

    # A target the treating clinician set, kept beside the laboratory corridor
    # (task 170). Sub-subcommands rather than flags, because `set` and `remove`
    # write and `list` reads, and a person should not discover which by trying.
    # The shared flags are attached to each leaf as well: `--json` is typed
    # after the word it belongs to, and the leaf is what parses it.
    tg = sub.add_parser("target", parents=[common],
                        help="a target your clinician set for a marker, kept beside the "
                             "laboratory corridor: list, set, remove. Entered from the "
                             "clinician's word with who and when — never derived here")
    tgs = tg.add_subparsers(dest="target_cmd")
    tgs.add_parser("list", parents=[common],
                   help="every recorded target beside the marker's current value")
    tset = tgs.add_parser("set", parents=[common],
                          help="record (or replace) the target for one marker")
    tset.add_argument("marker", help="the marker key or name (see markers)")
    tset.add_argument("--low", type=float, help="lower bound of the target")
    tset.add_argument("--high", type=float, help="upper bound of the target")
    tset.add_argument("--value", type=float,
                      help="a single figure, when that is what was said (free T3 5.0)")
    tset.add_argument("--unit", help="the unit the figure was given in; converted to the "
                                     "marker's canonical unit, refused if unrecognised")
    tset.add_argument("--set-by", required=True, dest="set_by",
                      help="who set it — the clinician, as you would name them")
    tset.add_argument("--set-on", required=True, dest="set_on",
                      help="when it was set, YYYY-MM-DD")
    tset.add_argument("--note", default="", help="what was said about it, if anything")
    trm = tgs.add_parser("remove", parents=[common],
                         help="withdraw the target recorded for a marker")
    trm.add_argument("marker")
    torigin = tgs.add_parser("origin", parents=[common], help="record the stated origin of an existing goal")
    torigin.add_argument("goal_id", help="the ID returned by goal --json")
    from .goal_entities import ORIGINS
    torigin.add_argument("--origin", required=True, choices=ORIGINS)
    torigin.add_argument("--reason", required=True, help="the reason stated by the person, not an inferred diagnosis")

    brv = sub.add_parser("brief-review", parents=[common],
                         help="what arrived since a block of the lifestyle brief was last read, and a "
                              "request for the assistant built from it (every block due for a review "
                              "when none is named)")
    brv.add_argument("block", nargs="?", default=None, help="the block id, as `brief` prints it")
    br = sub.add_parser("brief-reviewed", parents=[common],
                        help="record that a block of the lifestyle brief was read against "
                             "today's data and its wording still holds")
    br.add_argument("block", help="the block id, as `brief` prints it")

    cg = sub.add_parser("choose-genome", parents=[common],
                        help="say which file in the genome folder is your own reads "
                             "(needed only when the folder holds more than one)")
    cg.add_argument("path", nargs="?", default="",
                    help="path to the .vcf.gz; empty clears the choice")
    cg.add_argument("--bam", default=None,
                    help="path to the alignment your reads were called from; empty clears it")
    cg.add_argument("--reference", default=None,
                    help="path to the reference FASTA (its .fai must be beside it); empty clears it")

    sf = sub.add_parser("set-folder", parents=[common],
                        help="point at a source folder for the data (in the web — the native macOS dialog)")
    sf.add_argument("domain", help="labs_docs | garmin | apple_health | … "
                                   "(or any name of your own for a personal source)")
    sf.add_argument("path")


def _add_service_commands(sub, common) -> None:
    """The external tools and the local web page."""
    tl = sub.add_parser("tools", parents=[common],
                        help="external command-line tools: what is missing and how to install it")
    tl.add_argument("--install", action="store_true",
                    help="install what is missing (the flag IS the confirmation)")
    tl.add_argument("--set", dest="set_", default="base",
                    help="which set --install acts on: base (default), all, or a name from the report")
    tl.add_argument("--manager", choices=("brew", "mamba", "conda", "pip"),
                    help="force a package manager instead of choosing one")

    s = sub.add_parser("serve", help="start the local web interface")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=1521)


def build_parser() -> argparse.ArgumentParser:
    """The parser is pulled out of main() into a separate function so that the parity test
    can ask it for the list of commands instead of parsing the source with regexes."""
    # the shared --json flag works both before and after the subcommand (via a parent parser)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", help="print raw JSON instead of markdown")
    # The output language. The flag is on EVERY command rather than one global flag: a global
    # one would have to be placed before the subcommand, while the habit is to write flags after it.
    common.add_argument("--lang", choices=_i18n.available(),
                        help=f"output language (default {_i18n.DEFAULT}; "
                             f"also the SCHOLION_LANG variable)")
    # Which file and whose column, as flags. Both have worked as environment
    # variables since task 63, and both were documented — and the first outside
    # reviewer found them by reading the source, because a variable is not where
    # anybody looks for an option. The variable stays: a flag is for one command,
    # a variable is for a session.
    common.add_argument("--vcf", metavar="PATH",
                        help="the genome file to use for this command "
                             "(also the SCHOLION_GENOME_VCF variable)")
    common.add_argument("--sample", metavar="NAME",
                        help="which sample column inside a multi-sample VCF is yours "
                             "(also the SCHOLION_GENOME_SAMPLE variable)")
    # Task 192 (R3): one command reads another person's container; the active
    # one stays. On `init` the bare flag means «make a container for one more
    # person» instead.
    common.add_argument("--patient", nargs="?", const=True, default=None, metavar="ID",
                        help="read this container for this one command (`patients` lists them); "
                             "on init, make a new one")

    # prog is taken from whatever the command was called by: through the wrapper it is
    # `crossread`, through the module — `python3 -m scholion`. Otherwise the help teaches
    # a command the person has not been using.
    import os as _os
    _prog = _os.path.basename(_os.environ.get("SCHOLION_PROG") or sys.argv[0] or "scholion")
    if _prog in ("__main__.py", "-m", "", "cli.py"):
        _prog = "python3 -m scholion"
    p = argparse.ArgumentParser(prog=_prog,
                                description="Assistant: genome + labs + prescriptions (put --json after the subcommand)")
    from . import __version__ as _ver
    p.add_argument("--version", action="version", version=f"scholion {_ver}")
    # NOT required. With `required=True` a bare `scholion` answers with a usage
    # dump of all forty-four commands and the line «error: the following arguments
    # are required: cmd» — to somebody who has just installed it and typed the
    # name to see what happens, that is an error message and a wall of names.
    # It is the first thing a curious person types.
    sub = p.add_subparsers(dest="cmd")
    # One function per family of commands, in the order `--help` lists them.
    _add_setup_commands(sub, common)
    _add_answers_commands(sub, common)
    _add_ingest_commands(sub, common)
    _add_curation_commands(sub, common)
    _add_maintenance_commands(sub, common)
    _add_records_commands(sub, common)
    _add_service_commands(sub, common)
    return p


def _hint_if_empty(cmd) -> None:
    """The new user's first minute: there is no data yet.

    An empty profile is not an error, so the command runs as usual while the hint goes
    to stderr: it spoils neither the JSON nor the text report, but it answers the
    question «and what now». Without it the installed package silently shows zeros, and
    the person concludes that the application is broken.
    """
    # `skill` does not read the profile at all: it prints a file that lies inside the package.
    # A hint about an empty profile next to it is misleading — the person decides that the
    # instruction has to be filled with something too.
    # `tools` says nothing about a profile either: it reports on the machine.
    if cmd in ("init", "demo", "skill", "tools", "patients", "use", "export", "erase"):
        return
    try:
        d = core.profile_dir()
        if any(d.glob("*.json")):
            return
    except OSError:
        return
    print(_t("init.empty_profile", path=d), _t("init.empty_hint_files"),
          _t("init.empty_hint_demo"), sep="\n", file=sys.stderr)


def _can_ask() -> bool:
    """Whether there is somebody who can answer, not merely a terminal.

    `isatty()` answers the wrong question for automation. A Makefile, a
    provisioning script, a CI job with a pseudo-terminal allocated — all of them
    have a terminal and none of them has a person, and a command that stops to
    ask in one of those hangs a pipeline with no output to explain why. Both
    signals are the conventional ones: `CI` is set by every hosted runner, and
    `SCHOLION_NONINTERACTIVE` is for everyone else. The answers can still be
    given outright with `--sex` and `--birth-year`, which is what a script should
    do when it knows them.
    """
    if os.environ.get("SCHOLION_NONINTERACTIVE") or os.environ.get("CI"):
        return False
    try:
        return bool(sys.stdin) and sys.stdin.isatty()
    except (ValueError, AttributeError):     # a closed or replaced stream
        return False


def _progress_to_stderr(line: str) -> None:
    """One line of progress: rewritten in place on a terminal, appended in a log."""
    if sys.stderr.isatty():
        sys.stderr.write("\r" + line[:220] + "\x1b[K")
    else:
        sys.stderr.write(line + "\n")
    sys.stderr.flush()


def _recompute_echo(job, i):
    from . import format as _fmt
    _progress_to_stderr(_fmt.recompute_progress_line(job, i))
    if ((job.get("steps") or [{}])[i].get("state") in ("done", "failed", "stopped")
            and sys.stderr.isatty()):
        sys.stderr.write("\n")


def _coverage_echo(done, total, item=None):
    _progress_to_stderr(_t("coverage.progress", i=min(done + 1, total), n=total, gene=item)
                        if item else _t("coverage.progress_write"))


def _sites_echo(done, total, item=None):
    _progress_to_stderr(_t("sites.progress", i=min(done + 1, total), n=total, chrom=item or "—")
                        if item else _t("sites.progress_merge"))


#: Commands whose whole job is one value a person typed; see the exit rule in main().
_VALUE_WRITES = ("add-lab", "add-med", "remove-med", "add-metric", "target", "lab-draw")


def main(argv=None) -> int:
    """The command line, with one class of failure caught before it reaches a person.

    A profile file written by a newer build cannot be read by this one, and the
    refusal is deliberate (`core.ProfileFromTheFuture`). What must not happen is
    that the refusal arrives as a Python traceback: the first thing somebody sees
    about their own medical history should not look like a crash. The message
    already says which file, which two versions, and what to do — it only needed
    somewhere to be printed instead of raised.
    """
    # Before anything is rendered: a report full of arrows and dashes printed to
    # a stream that cannot carry them dies halfway through, having already
    # written part of the file. See `console.speak_utf8`.
    from . import console as _console
    from .visit_focus import VisitFocusInvalid
    from . import container as _container
    _console.speak_utf8()
    try:
        result = _main(argv)
        sys.stdout.flush()
        return result
    except BrokenPipeError:
        # A terminal consumer may stop reading (for example `skill | head`).
        # Do not change process-wide SIGPIPE: this interpreter may also host an
        # HTTP server. Redirect only the closed output stream before shutdown.
        try:
            with open(os.devnull, "wb") as sink:
                os.dup2(sink.fileno(), sys.stdout.fileno())
        except (OSError, ValueError):
            pass  # A captured/in-memory stream has no descriptor to redirect.
        return 1
    except VisitFocusInvalid as e:
        print(str(e), file=sys.stderr)
        return 2
    except _core.ProfileFromTheFuture as e:
        print(f"⚠️  {e}", file=sys.stderr)
        return 3
    except _core.ProfileBusy as e:
        # The same reasoning: a refusal a person can act on, not a traceback. The
        # code is its own, so a script can tell «somebody else is writing» from
        # «this profile cannot be read at all».
        print(f"⚠️  {e}", file=sys.stderr)
        return 4
    except _container.ContainerError as e:
        # Which person's data: an unknown ID, a folder that is gone, a patient
        # who changed while the command ran. Its own code, as above.
        print(f"⚠️  {e}", file=sys.stderr)
        return 6
    except _core.SourcesUnreadable as e:
        # profile/sources.json is present and does not read. Every answer after
        # this point would be about the wrong files (labs as «none», another
        # genome file in the person's place), so nothing is answered; the code is
        # its own for a script, as above.
        print(f"⚠️  {e}", file=sys.stderr)
        return 5


# ── one handler per command ─────────────────────────────────────────────────
# `_main` used to be one function of six hundred lines: a chain of `elif
# args.cmd == ...` that every new command lengthened. Each branch is now its own
# function, moved line for line. The ones in `_ACTIONS` own their output and
# answer with an exit code; the ones in `_QUERIES` answer with the structure and
# the function that renders it — or with an exit code, when the command has a
# reason to stop before the shared printing below. The order of both tables is
# the order of the old chain, and it matters where two entries share a command.


def _init_patient(args) -> int:
    """`init --patient`: one more person on this workstation (task 192)."""
    from . import container as _container, store as _st
    if isinstance(args.patient, str):
        print(f"✗ {_t('cli.init_patient_id')}", file=sys.stderr)
        return 2
    r = _container.create(args.container_id, args.label, args.root,
                          surface='cli-tty' if sys.stdin.isatty() else 'cli-script')
    fields = {k: v for k, v in (("sex", args.sex), ("birth_year", args.birth_year)) if v}
    # The whole layout of 0.5 — templates, genome/, raw/, work/, archive/ with
    # their notes — laid into the new container, whichever one is active.
    _container.for_one_command(r["id"])
    try:
        _st.init_profile()
        if fields:
            _st.update_metric_profile(fields)
    finally:
        _container.for_one_command(None)
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return 0
    if r["first"]:
        print(_t("init.patient_root", root=Path(r["path"]).parent))
    if r["adopted"]:
        print(_t("init.patient_adopted", id=r["adopted"]))
    print(_t("init.patient_made", id=r["id"], path=r["path"]))
    if r["own_id"]:
        print(_t("init.patient_own_id"))
    print(_t("init.patient_active") if r["active"] == r["id"]
          else _t("init.patient_next", id=r["id"]))
    return 0


def _cmd_lifecycle(args) -> int:
    from . import lifecycle
    if not isinstance(args.patient, str):
        print(_t('lifecycle.patient_required'), file=sys.stderr)
        return 2
    surface = 'cli-tty' if sys.stdin.isatty() else 'cli-script'
    try:
        if args.cmd == 'export':
            result = lifecycle.export(args.patient, args.to, surface=surface)
        else:
            result = lifecycle.erase(args.patient, confirm=args.confirm,
                                     digest=args.digest, surface=surface)
    except OSError as exc:
        print(_t('lifecycle.io_error', error=type(exc).__name__), file=sys.stderr)
        return 1
    # The inventory is deliberately identical on the CLI and web. It is local
    # personal information and there is no agent tool for these operations.
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get('ok') else 1


def _cmd_patients(args) -> int:
    from . import container as _container
    r = _container.listing()
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return 0
    rows = r["containers"]
    if not r["workstation"]:
        me = rows[0]
        print(_t("patients.alone", path=me["path"],
                 id=me["id"] or _t("patients.no_id")))
        print(_t("patients.add_hint"))
        return 0
    print(_t("patients.h", n=len(rows), root=r["root"]))
    for row in rows:
        mark = _t("patients.active_mark") if row["active"] else ""
        label = f" · {row['label']}" if row.get("label") else ""
        state = row["modified"] or _t("patients.empty")
        if not row["exists"]:
            state = _t("patients.gone")
        print(f"  {row['id']}{label} — {state} · {row['engine'] or '—'}{mark}")
    return 0


def _cmd_use(args) -> int:
    from . import container as _container
    r = _container.use(args.id, surface='cli-tty' if sys.stdin.isatty() else 'cli-script')
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return 0
    label = f" · {r['label']}" if r.get("label") else ""
    print(_t("use.done", id=r["id"], label=label))
    return 0


def _cmd_init(args) -> int:
    if getattr(args, "patient", None):
        return _init_patient(args)
    from . import store as _st
    r = _st.init_profile(target=args.dir, force=args.force, demo=args.demo,
                         subject=getattr(args, "subject", None))
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return 0 if r.get("ok") else 1
    if not r.get("ok"):
        print(f"✗ {r.get('error')}", file=sys.stderr)
        return 1
    print(_t("init.dir_created", path=r['dir']))
    if r["written"]:
        print(_t("init.written", files=', '.join(r['written'])))
    if r["skipped"]:
        print(_t("init.skipped", files=', '.join(r['skipped'])))
    print()
    if r.get("mode") == "demo":
        print(_t("init.demo_notice"))
        print(_t("init.demo_next"))
    else:
        print(_t("init.next_steps"))
    # Setting the tool up includes knowing what reference data it carries and
    # how that data is refreshed. Printed for both modes and before the tool
    # check, because it is true of every install: the catalogues are mirrors
    # of sources that move, and a mirror without a named import path is the
    # defect this line exists to prevent. Nothing is fetched here — the line
    # names the command, the person runs it.
    # Sex and year of birth, at the one moment the person is already setting
    # the tool up. Task 72: without them six reference intervals fall back to
    # the male range and every age-banded row on a lab form is unreachable —
    # one unasked question is the precondition for a whole family of wrong
    # flags. Asked only for a real profile (the demo has its own person), only
    # when there is a terminal to answer from, and never blocking: a person
    # who presses Enter twice gets the same honest «not recorded» as before,
    # now with the command that fixes it.
    if r.get("mode") != "demo":
        from . import store as _st
        fields = {}
        if args.sex:
            fields["sex"] = args.sex
        if args.birth_year:
            fields["birth_year"] = args.birth_year
        if not fields and _can_ask():
            print()
            print(_t("init.why_sex_asked"))
            try:
                a = input(_t("init.ask_sex")).strip().lower()
                if a in ("m", "male", "м", "мужской"):
                    fields["sex"] = "male"
                elif a in ("f", "female", "ж", "женский"):
                    fields["sex"] = "female"
                b = input(_t("init.ask_birth_year")).strip()
                if b.isdigit() and 1900 < int(b) <= 2026:
                    fields["birth_year"] = int(b)
            except (EOFError, KeyboardInterrupt):
                fields = {}
        if fields:
            _st.update_metric_profile(fields)
            print(_t("profile.recorded",
                     fields=", ".join(f"{k} = {v}" for k, v in sorted(fields.items()))))
        else:
            print()
            print(_t("init.sex_not_recorded"))
    print()
    print(_t("sources.init_hint"))
    # Last, deliberately. Whatever happens with brew, the profile is already
    # created and the person has already been told what to do next: a failed
    # installation must not be able to make a successful init look failed.
    from . import tools as _tools
    # Not after a demo. The demo needs none of these — it is synthetic data
    # already on disk — and four ✗ printed directly under «Have a look» read
    # as «installed halfway», which is the wrong thing to tell somebody in
    # the first thirty seconds. For a real profile the offer stays: there the
    # genome layer does not work without them, and the moment to say so is
    # before the person goes looking for a VCF.
    if r.get("mode") == "demo":
        print(_t("tools.see_later"))
    else:
        # One line before the four crosses. Without it the list reads as «this
        # is not installed yet», which is false for everything most people
        # arrive with — lab PDFs, a prescription list, a consumer-array file.
        # These four are the genome track alone.
        print(_t("tools.only_for_genome"))
        _tools.offer_after_init(assume_yes=args.yes, skip=args.no_tools)
    return 0


def _cmd_tools(args) -> int:
    from . import tools as _tools
    st = _tools.status(args.manager)
    if not args.install:
        if args.json:
            print(json.dumps(st, ensure_ascii=False, indent=2))
            return 0
        print(_tools.report(st), end="")
        return 0
    names = _tools.set_names(st) if args.set_ == "all" else [args.set_]
    unknown = [x for x in names if x not in _tools.set_names(st)]
    if unknown:
        print(f"✗ unknown set: {', '.join(unknown)} "
              f"(available: {', '.join(_tools.set_names(st))})", file=sys.stderr)
        return 2
    missing = _tools.tools_of(names, st)
    if not missing:
        if args.json:
            print(json.dumps({"ok": True, "installed": [], "still_missing": [],
                              "sets": names, "message": _t("tools.all_present")},
                             ensure_ascii=False, indent=2))
        else:
            print(_t("tools.all_present"))
        return 0
    # --install is the answer to the question, so confirm=True here is not a
    # rubber stamp: the person typed the flag. Everywhere else the flag is
    # absent and tools.install refuses.
    r = _tools.install(missing, st["manager"], confirm=True)
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return 0 if r.get("ok") else 1
    if r.get("message"):
        print(r["message"], file=sys.stderr)
    if r.get("installed"):
        print(_t("tools.installed_ok", tools=", ".join(r["installed"])))
    if r.get("still_missing"):
        print(_t("tools.install_failed", tools=", ".join(r["still_missing"])), file=sys.stderr)
    return 0 if r.get("ok") else 1


def _cmd_demo(args) -> int:
    from . import demo as _demo
    argv2 = []
    if args.out:
        argv2 += ["--out", args.out]
    if args.force:
        argv2 += ["--force"]
    # --json must give a parseable object for EVERY command: the assistant picks a
    # command from the list, not by which of them happens to be «the textual one».
    if args.json:
        argv2 += ["--quiet"]
    code = _demo.main(argv2)
    if args.json:
        out = Path(args.out).expanduser().resolve() if args.out else _demo._default_out()
        files = sorted(f.name for f in out.glob("*") if f.is_file()) if code == 0 else []
        print(json.dumps({"ok": code == 0, "dir": str(out), "seed": _demo.SEED,
                          "written": files, "synthetic": True},
                         ensure_ascii=False, indent=2))
    return code


def _cmd_doc(args) -> int:
    from . import docs as _docs
    if not args.name:
        avail = _docs.available()
        if args.json:
            print(json.dumps({"documents": [{"name": k, "bytes": b} for k, b in avail]},
                             ensure_ascii=False, indent=2))
            return 0
        print(_t("doc.list_header"))
        for k, b in avail:
            print(f"  {k:24} {b // 1024} KB")
        print()
        print(_t("doc.list_hint"))
        return 0
    path = _docs.path_of(args.name)
    if path is None:
        print(_t("doc.unknown", name=args.name,
                 known=", ".join(k for k, _ in _docs.available())), file=sys.stderr)
        return 1
    text = _docs.read(args.name) or ""
    if args.json:
        print(json.dumps({"name": args.name, "path": str(path),
                          "bytes": len(text.encode()),
                          "text": None if args.path else text},
                         ensure_ascii=False, indent=2))
        return 0
    print(str(path) if args.path else text, end="" if not args.path else "\n")
    return 0


def _cmd_skill_install(args) -> int:
    from . import updates as _upd
    res = _upd.install_skill(args.install or None)
    print(json.dumps(res, ensure_ascii=False, indent=2) if args.json else fmt.skill_install_report(res))
    return 0 if res.get("ok") else 1


def _cmd_skill(args) -> int:
    # SKILL.md is the entry a model loads first; INSTRUCTION.md is the long text.
    # Printing seventy kilobytes at somebody who typed `scholion skill` to see what
    # this is was the old behaviour, and it was the wrong default.
    name = ("ASSISTANT-RULES.md" if args.rules
            else "INSTRUCTION.md" if args.full else "SKILL.md")
    path = Path(__file__).resolve().parent / "skill" / name
    if not path.exists():
        # The build is incomplete. Staying silent is not an option: a command that
        # prints emptiness here reads as «the project has no instruction».
        print(_t("skill.file_missing", path=path), file=sys.stderr)
        return 1
    text = path.read_text(encoding="utf-8")
    if args.json:
        print(json.dumps({"file": name, "path": str(path), "bytes": len(text.encode()),
                          "text": None if args.path else text},
                         ensure_ascii=False, indent=2))
        return 0
    print(str(path) if args.path else text)
    return 0


def _cmd_serve(args) -> int:
    from .server import serve
    serve(args.host, args.port)
    return 0


def _cmd_assistant(args) -> Any:
    from . import assistant as _as
    if args.context:
        txt = _as.context_bundle()
        if args.out:
            Path(args.out).expanduser().write_text(txt, encoding="utf-8")
            print(_t("assistant.context_saved", path=args.out, chars=len(txt)))
            print(_t("assistant.context_personal"))
            return 0
        print(txt)
        return 0
    res, render = _as.status(), _as.format_status
    return res, render


def _cmd_insight_snapshot(args) -> Any:
    from .insight_history import review_snapshot
    from .format_insights import review_report
    return review_snapshot(args.confirm), review_report


def _cmd_overview(args) -> Any:
    if args.visit_sheet or args.reference_appendix or args.compact or args.visit_system or args.visit_panel or args.visit_focus:
        options = ({"compact": args.compact, "visit_systems": args.visit_system,
                    "visit_panels": args.visit_panel, "visit_focus": args.visit_focus}
                   if args.compact or args.visit_system or args.visit_panel or args.visit_focus else {})
        return engine.visit_sheet(args.reference_appendix, [] if args.no_agenda else args.agenda_id, **options), fmt.visit_report
    res, render = engine.overview(args.period), fmt.overview_report
    return res, render


def _cmd_second_opinion(args) -> Any:
    res, render = engine.second_opinion(), fmt.second_opinion_report
    return res, render


def _cmd_radar(args) -> Any:
    res, render = engine.health_radar(), fmt.radar_report
    return res, render


def _cmd_medications(args) -> Any:
    res, render = engine.medications_view(), fmt.medications_report
    return res, render


def _cmd_genome_status(args) -> Any:
    res = {**engine.genome_status(), "gaps": core.genome_gaps()}
    render = fmt.genome_status_report
    return res, render


def _cmd_genome_updates(args) -> Any:
    res, render = engine.genome_updates(), fmt.genome_updates_report
    return res, render


def _cmd_limits(args) -> Any:
    from . import limits as _lim
    if args.bed:
        panels = [x.strip() for v in args.panel for x in v.split(",") if x.strip()]
        res = _lim.weak_regions_bed(panels, exact=args.exact)
        if res.get("ok") and res.get("bed") and args.out:
            out = Path(args.out).expanduser()
            out.write_text(res["bed"], encoding="utf-8")
            res = {**res, "written": str(out)}
        render = fmt.weak_bed_report
    else:
        res, render = _lim.report(), fmt.limits_report
    return res, render


def _cmd_evidence_levels(args) -> Any:
    from .engine import panel_gate as _pg
    res, render = _pg.legend(), fmt.evidence_levels_report
    return res, render


def _cmd_markers(args) -> Any:
    res, render = {"markers": core.marker_catalog()}, fmt.markers_report
    return res, render


def _cmd_add_lab(args) -> Any:
    from . import store as _st
    res = _st.add_lab_point(args.marker, args.date, args.value, name=args.name, new=args.new,
                            unit=args.unit, ref_low=args.ref_low, ref_high=args.ref_high,
                            direction=args.direction, date_source="manual", confirm_exact=getattr(args, "confirm_exact", False),
                            subject="owner")
    render = fmt.write_result
    return res, render


def _cmd_redact(args) -> Any:
    from . import redact as _red
    res, render = _red.run(args.path, write=args.write), fmt.redact_report
    return res, render


def _cmd_import_labs(args) -> Any:
    from . import import_csv as _imp
    res, render = _imp.run(args.path, dry_run=args.dry_run), fmt.import_report
    return res, render


def _cmd_mcp(args) -> Any:
    # A protocol dialogue, not a report: it owns stdout for its whole run, so
    # it returns straight from here rather than going through the renderer.
    from . import mcp_server as _mcp
    raise SystemExit(_mcp.serve())


def _cmd_import_fhir(args) -> Any:
    from . import ingest_fhir as _fhir
    res, render = _fhir.ingest(args.path, dry_run=args.dry_run), fmt.fhir_report
    return res, render


def _cmd_add_metric(args) -> Any:
    from . import store as _st
    res = _st.add_metric_point(args.metric, args.date, args.value,
                               name=args.name, unit=args.unit, subject="owner")
    render = fmt.write_result
    return res, render


def _cmd_add_med(args) -> Any:
    from . import store as _st
    fields = (args.control_marker, args.control_from, args.control_due, args.control_source)
    control = dict(zip(("marker", "from", "due", "source"), fields)) if any(v is not None for v in fields) else None
    res, render = (_st.add_medication(args.name, args.dose, args.note,
                                      status=args.status, start_date=args.start_date,
                                      control=control, subject="owner"),
                   fmt.write_result)
    return res, render


def _cmd_remove_med(args) -> Any:
    from . import store as _st
    res, render = _st.remove_medication(args.name), fmt.write_result
    return res, render


def _cmd_focus_log(args) -> Any:
    from . import store as _st
    res = _st.add_focus_entry(args.date, alcohol=args.alcohol, atenolol=args.atenolol,
                              late_meal=args.late_meal, note=args.note, factors=args.factor,
                              response=({k: getattr(args, "response_" + k) for k in
                                  ("system", "medication", "aspect", "change")}
                                  if any(getattr(args, "response_" + k) for k in
                                      ("system", "medication", "aspect", "change")) else None))
    render = fmt.write_result
    return res, render


def _cmd_target(args) -> Any:
    from . import store as _st
    if args.target_cmd == "set":
        res = _st.set_clinician_target(args.marker, low=args.low, high=args.high,
                                       value=args.value, unit=args.unit,
                                       set_by=args.set_by, set_on=args.set_on,
                                       note=args.note, subject="owner")
        render = fmt.write_result
    elif args.target_cmd == "remove":
        res, render = _st.remove_clinician_target(args.marker), fmt.write_result
    elif args.target_cmd == "origin":
        res, render = _st.set_goal_origin(args.goal_id, args.origin, args.reason), fmt.write_result
    else:
        # A bare `target` lists, as a bare `marker` does: the reading form
        # is the safe default and the one a person reaches for first.
        res, render = engine.targets.clinician_targets_view(), fmt.targets_report
    return res, render


def _cmd_set_folder(args) -> Any:
    from . import store as _st
    res, render = _st.set_source_folder(args.domain, args.path), fmt.write_result
    return res, render


def _cmd_brief_reviewed(args) -> Any:
    from . import store as _st
    res, render = _st.mark_brief_reviewed(args.block), fmt.write_result
    return res, render


def _cmd_choose_genome(args) -> Any:
    from . import store as _st
    path = args.path if args.path or (args.bam is None and args.reference is None) else None
    res = _st.connect_genome(path, bam=args.bam, reference=args.reference)
    render = fmt.write_result
    return res, render


def _cmd_drug(args) -> Any:
    res, render = engine.check_drug_gene(args.name), fmt.drug_check
    return res, render


def _cmd_labs(args) -> Any:
    res = engine.analyze_labs(args.markers or None)
    render = partial(fmt.labs_report, include_history=args.history or bool(args.markers))
    return res, render


def _cmd_suggest_tests(args) -> Any:
    res, render = engine.suggest_tests(), fmt.tests_report
    return res, render


def _cmd_genome(args) -> Any:
    res, render = engine.genome_lookup(rsid=args.rsid, gene=args.gene), fmt.genome_report
    return res, render


def _cmd_gene_knowledge(args) -> Any:
    from . import variant_annotations
    from .gene_review_table import TITLE
    if args.xlsx and args.gene.upper() != TITLE:
        raise ValueError("--xlsx requires gene-knowledge REVIEW")
    result = variant_annotations.reference(args.gene, args.variant, offset=args.offset,
                                           limit=args.limit, kind=args.kind, query=args.query)
    if args.xlsx:
        from . import container, gene_review_xlsx
        content = gene_review_xlsx.workbook(result)
        container.gate()
        with os.fdopen(os.open(args.xlsx, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as output:
            output.write(content)
        print(args.xlsx)
        return 0
    return result, variant_annotations.report


def _cmd_prescription(args) -> Any:
    res, render = engine.check_new_prescription(args.name), fmt.prescription_check
    return res, render


def _cmd_metrics(args) -> Any:
    res, render = engine.metrics_summary(), fmt.metrics_report
    return res, render


def _cmd_focus(args) -> Any:
    res, render = engine.focus_dashboard(), fmt.render_focus
    return res, render


def _cmd_brief(args) -> Any:
    res, render = engine.lifestyle_brief(), fmt.render_brief
    return res, render


def _cmd_brief_review(args) -> Any:
    res, render = engine.brief_review(args.block), fmt.brief_review_report
    return res, render


def _cmd_lifestyle(args) -> Any:
    res, render = engine.lifestyle(getattr(args, 'cgm_report', '')), fmt.lifestyle_report
    return res, render


def _cmd_goal(args) -> Any:
    res, render = engine.goal_dashboard(), fmt.goal_report
    return res, render


def _cmd_goal_suggest(args) -> Any:
    res = engine.suggest_goal_targets()
    if args.write:
        from . import store as _st
        res = {**res, "written": _st.write_goal_targets(res["proposals"])}
    render = fmt.goal_suggest_report
    return res, render


def _cmd_clinvar(args) -> Any:
    limit = getattr(args, "limit", None)
    res, render = ((engine.clinvar_for_gene(args.gene, 2000 if limit is None else limit), fmt.clinvar_gene_report)
                   if getattr(args, "gene", None)
                   else (engine.clinvar_findings(200 if limit is None else limit), fmt.clinvar_report))
    return res, render


def _cmd_secondary_standard(args) -> Any:
    from .secondary_findings import choose, selection
    if args.standard is None:
        return selection(), lambda result: result["active"]
    return choose(args.standard), fmt.write_result


def _cmd_acmg(args) -> Any:
    res, render = engine.acmg_findings(), fmt.acmg_report
    return res, render


def _cmd_prs(args) -> Any:
    if any(getattr(args, key, None) is not None for key in ("compare", "search", "explore")) or any(
            getattr(args, key, False) for key in ("history", "review_catalog", "bam", "remember", "alternative", "offset")):
        from .pgs_runs import dispatch
        if args.recalculate or args.scoring_vcf:
            raise ValueError("Separate PGS actions cannot recalculate the panel or change its input")
        body = {key: getattr(args, key) for key in ("search", "offset", "explore", "alternative", "bam",
                "remember", "history", "review_catalog") if hasattr(args, key)}
        body.update(primary=getattr(args, "compare", None), confirm=args.yes)
        return dispatch(body), fmt.prs_report
    if getattr(args, "recalculate", False):
        from . import recompute as rc
        if getattr(args, "scoring_vcf", None):
            os.environ["SCHOLION_PRS_VCF"] = str(args.scoring_vcf)
        if args.yes:
            res = rc.run(confirm=True, prs_only=True, force_prs=True,
                         echo=None if args.json else _recompute_echo)
            return res, fmt.recompute_run_report
        return rc.plan(prs_only=True, force_prs=True), fmt.recompute_plan_report
    if getattr(args, "yes", False) or getattr(args, "scoring_vcf", None):
        raise ValueError("--yes and --scoring-vcf require --recalculate")
    res, render = engine.prs_findings(), fmt.prs_report
    return res, render


def _cmd_longevity(args) -> Any:
    res, render = engine.longevity_findings(), fmt.longevity_report
    return res, render


def _cmd_acmg_scan(args) -> Any:
    from . import acmg_scan as _as
    if args.verify_only:
        from .acmg_identity import verify
        res = verify(out_dir=args.out_dir)
    else:
        res = _as.scan(clinvar_vcf=args.clinvar, out_dir=args.out_dir)
    # A refusal is a result here — «the ClinVar file is not here, fetch this
    # one» is printed in full, in both shapes — and the exit code still says
    # whether the TABLE WAS WRITTEN. The first version returned 0 on every
    # status, reasoning that the command had worked; but `acmg-scan &&
    # acmg` then ran the second command over a table the first had refused
    # to write, and the shell had no way to tell that from a scan that
    # finished. Same rule as `ingest-labs` with errors (task 124): a script
    # must be able to tell the two apart without parsing the text.
    #
    # The codes are the source-tree wrapper's, which the quarterly script
    # branches on: 0 written, 2 refused, and 1 is what a crash leaves —
    # one outcome, one code, whichever door it came through. `--json`
    # carries the same code as `init` does with its payload: the status
    # is in the structure for whoever parses it, and the code is there for
    # the `&&` that does not. An empty table is not a refusal — `ok` with
    # nothing found exits 0.
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(res.get("message") or "")
    return 0 if res.get("status") == "ok" else 2


def _cmd_capabilities(args) -> Any:
    from . import contract as _c
    res, render = _c.capabilities(), fmt.capabilities_report
    return res, render


def _cmd_flag_rate(args) -> Any:
    from . import prevalence as _pv
    res, render = _pv.report(), fmt.prevalence_report
    return res, render


def _cmd_array(args) -> Any:
    from . import array_genome as _arr
    res, render = _arr.catalogue_coverage(), fmt.array_report
    return res, render


def _cmd_marker(args) -> Any:
    from . import markers_local as _ml
    if args.propose_unit:
        res = _ml.propose_unit(args.propose_unit[0], args.propose_unit[1],
                               factor=args.factor, refuse_reason=args.refuse_reason,
                               by="person")
    elif args.propose_row_rule:
        res = _ml.propose_row_rule(args.propose_row_rule, kind=args.rule_kind,
                                   example=args.example, by="person")
    elif args.propose:
        res = _ml.propose(args.propose, unit=args.unit,
                          names_ru=[x for x in args.names.split(";") if x.strip()],
                          names_en=[x for x in args.names_en.split(";") if x.strip()],
                          direction=args.direction, loinc=args.loinc, by="person")
    elif args.confirm:
        res = _ml.confirm(args.confirm)
    elif args.drop:
        res = _ml.drop(args.drop)
    else:
        res = _ml.listing()
    render = fmt.markers_local_report
    return res, render


def _cmd_lab_draw(args) -> Any:
    from . import store as _st
    res = _st.set_draw_context(args.day, args.reason, args.between,
                               marker=args.marker or None)
    render = fmt.draw_context_report
    return res, render


def _cmd_version(args) -> Any:
    from . import updates as _upd
    if getattr(args, "seen", False):
        res, render = _upd.mark_seen(), fmt.version_seen_report
    elif getattr(args, "check", False):
        res, render = _upd.check_registry(), fmt.version_check_report
    else:
        res, render = _upd.status(since=getattr(args, "since", None)), fmt.version_report
    return res, render


def _cmd_update(args) -> Any:
    from . import upgrade as _upg
    if getattr(args, "yes", False):
        res, render = _upg.install(confirm=True), fmt.update_install_report
    else:
        res, render = _upg.notice(), fmt.update_report
    return res, render


def _cmd_recompute(args) -> Any:
    from . import recompute as _rc
    if getattr(args, "stop", False):
        res, render = _rc.stop(), fmt.recompute_stop_report
    elif getattr(args, "status", False):
        res, render = _rc.status(), fmt.recompute_status_report
    elif getattr(args, "yes", False):
        res = _rc.run(confirm=True, since=args.since, echo=None if args.json else _recompute_echo)
        render = fmt.recompute_run_report
    else:
        res, render = _rc.plan(since=args.since), fmt.recompute_plan_report
        for step in res.get("steps", []):
            if step.get("key") == "scholion ingest-labs" and step.get("state") == "ready":
                from . import ingest_labs
                review = ingest_labs.ingest(step["folder"], force=bool(step.get("force")), dry_run=True)
                step["lab_preview"] = review.get("change_counts") if not review.get("errors") else None
    return res, render


def _cmd_y_lineage(args) -> Any:
    from . import y_lineage
    return y_lineage.analyze(args.yes, args.cancel, args.prepare_data), y_lineage.markdown


def _cmd_mitochondria(args) -> Any:
    from . import mitochondria
    return mitochondria.analyze(args.yes, args.cancel, sample_material=args.sample_material,
                                 sample_date=args.sample_date), mitochondria.markdown


def _cmd_coverage(args) -> Any:
    from . import coverage as _cov
    res = _cov.measure(progress=None if args.json else _coverage_echo)
    render = fmt.coverage_report
    return res, render


def _cmd_genotype_sites(args) -> Any:
    from . import sites as _sites
    res = _sites.genotype(progress=None if args.json else _sites_echo)
    render = fmt.genotype_sites_report
    return res, render


def _cmd_sources(args) -> Any:
    from . import sources as _src
    from . import reference_updates as _ref
    results = []
    if args.accept:
        results = [_ref.accept(args.accept)]
    elif args.diff:
        results = [_ref.diff(args.diff, args.offset, args.limit)]
    elif args.stop or args.discard:
        results = [_ref.cancel(discard=args.discard)]
    elif args.schedule is not None:
        results = [_ref.configure(args.schedule != "off", 3 if args.schedule == "off" else int(args.schedule))]
    elif args.check_due:
        results = [_ref.check_due()]
    elif getattr(args, "refresh", False):
        try:
            results = [_src.refresh(args.only)] if args.only else _src.refresh_all()
        except _src.SourceUnavailable as e:
            results = [{"source": args.only or "all", "skipped": True, "reason": str(e)}]
        except KeyError:
            results = [{"source": args.only, "skipped": True,
                        "reason": f"no such source: {args.only}"}]
    res = {"sources": _src.state(), "results": results,
           "reference_updates": _ref.status(),
           # Where each domain of the profile comes from — the block the
           # web's source badges read from `/api/sources` (parity, 12.09.2026).
           "data_sources": engine.provenance()}
    render = fmt.sources_report
    return res, render


def _cmd_screen(args) -> Any:
    res, render = engine.screen(args.disease_class), fmt.screen_report
    return res, render


def _cmd_system(args) -> Any:
    if args.all:
        if args.key:
            raise ValueError("system --all cannot be combined with a system key")
        res, render = engine.systems(args.register), fmt.systems_report
    elif args.key:
        res, render = engine.system(args.key, args.register), fmt.system_report
    else:
        res, render = engine.systems(), fmt.systems_report
    return res, render


def _cmd_panel(args) -> Any:
    res, render = engine.panel_description(args.key), fmt.panel_report
    return res, render


def _cmd_lipid_genetics(args) -> Any:
    res, render = engine.lipid_genetics(), fmt.lipid_genetics_report
    return res, render


def _cmd_ingest_labs(args) -> Any:
    from . import ingest_labs
    if getattr(args, "approve", None) == "":
        return {"ok": False, "error": _t("archive.changed")}, fmt.ingest_labs_report
    if getattr(args, "archive_preview", False) or getattr(args, "approve_archive", ""):
        from . import lab_archive
        res = lab_archive.run(args.folder, approval=getattr(args, "approve_archive", ""))
    else:
        res = ingest_labs.ingest(args.folder, force=args.force, dry_run=getattr(args, "dry_run", False),
                                 approval=getattr(args, "approve", "") or "")
    render = fmt.ingest_labs_report
    return res, render


def _cmd_ingest_studies(args) -> Any:
    from . import ingest_studies
    folder = args.folder or core.source_config().get("labs_docs")
    if not folder:
        res, render = ({"ok": False, "error": _t("ingest.no_folder")},
                       lambda r: f"⚠️ {r['error']}")
    else:
        res = ingest_studies.ingest(folder, force=args.force, dry_run=args.dry_run, approval=args.approve)
        render = fmt.ingest_studies_report
    return res, render


def _cmd_ingest_wearable(args) -> Any:
    from . import wearables as _wear
    res = _wear.reingest(args.folder, source=getattr(args, "device", None))
    render = fmt.wearable_ingest_report
    return res, render


def _cmd_ingest_garmin(args) -> Any:
    from . import garmin
    res = garmin.reingest(args.folder)
    render = lambda r: (_t("ingest.garmin_done", metrics=r.get('metrics'),
                           range=r.get('range'), out=r.get('out'))
                        + (_t("ingest.garmin_backup", path=r.get('backup')) if r.get('backup') else "")
                        if r.get("ok") else f"⚠️ {r.get('error')}")
    return res, render


def _cmd_reconcile(args) -> Any:
    from . import reconcile as _rec
    res, render = _rec.reconcile(args.lab_dir, ocr=args.ocr), fmt.reconcile_report
    return res, render


def _cmd_selfcheck(args) -> Any:
    from . import reconcile as _rec, updates as _upd
    res = _rec.reconcile(args.lab_dir)
    if isinstance(res, dict):
        # A skill copied into a skills folder does not update itself; the
        # session-start banner is where a stale copy is worth one line.
        res["skill_copies"] = _upd.skill_copies()
    render = lambda r: _rec.selfcheck_summary(r) + fmt.skill_copies_lines(r.get("skill_copies"))
    return res, render


def _cmd_phenoage(args) -> Any:
    from . import phenoage as _pa
    if args.panels:
        res, render = _pa.panels_overview(), _pa.format_panels
    else:
        res = _pa.compute_panel(args.panel, track=args.track)
        render = _pa.format_result
    return res, render


def _cmd_provenance(args) -> Any:
    from . import provenance as _pv
    res = _pv.audit(refresh=args.refresh, lab_dir=args.lab_dir, marker=args.marker)
    render = _pv.format_report
    return res, render


def _cmd_profile_with_fields(args) -> Any:
    from . import store as _st
    fields = {}
    if getattr(args, "cgm_timezones", None):
        fields["cgm_timezones"] = json.loads(Path(args.cgm_timezones).read_text(encoding="utf-8"))
    if args.sex:
        fields["sex"] = args.sex
    if args.birth_year:
        fields["birth_year"] = args.birth_year
    if getattr(args, "height_cm", None):
        fields["height_cm"] = args.height_cm
    if getattr(args, "wearable", None):
        fields["wearable_primary"] = args.wearable
    if getattr(args, "ancestry", None):
        fields["ancestry"] = args.ancestry
    res = _st.update_metric_profile(fields)
    render = fmt.profile_set_report
    return res, render


def _cmd_profile(args) -> Any:
    res, render = engine.load_profile(), lambda r: json.dumps(r, ensure_ascii=False, indent=2)
    return res, render


def _is(cmd: str):
    return lambda args: args.cmd == cmd


_ACTIONS = [
    (_is("init"), _cmd_init),
    (_is("patients"), _cmd_patients),
    (_is("use"), _cmd_use),
    (_is("export"), _cmd_lifecycle),
    (_is("erase"), _cmd_lifecycle),
    (_is("tools"), _cmd_tools),
    (_is("demo"), _cmd_demo),
    (_is("doc"), _cmd_doc),
    (lambda args: args.cmd == 'skill' and getattr(args, 'install', None) is not None, _cmd_skill_install),
    (_is("skill"), _cmd_skill),
    (_is("serve"), _cmd_serve),
]


_QUERIES = [
    (_is("insight-snapshot"), _cmd_insight_snapshot),
    (_is("assistant"), _cmd_assistant),
    (_is("overview"), _cmd_overview),
    (_is("second-opinion"), _cmd_second_opinion),
    (_is("radar"), _cmd_radar),
    (_is("medications"), _cmd_medications),
    (_is("genome-status"), _cmd_genome_status),
    (_is("mitochondria"), _cmd_mitochondria),
    (_is("y-lineage"), _cmd_y_lineage),
    (_is("genome-updates"), _cmd_genome_updates),
    (_is("limits"), _cmd_limits),
    (_is("evidence-levels"), _cmd_evidence_levels),
    (_is("markers"), _cmd_markers),
    (_is("add-lab"), _cmd_add_lab),
    (_is("redact"), _cmd_redact),
    (_is("import-labs"), _cmd_import_labs),
    (_is("mcp"), _cmd_mcp),
    (_is("import-fhir"), _cmd_import_fhir),
    (_is("add-metric"), _cmd_add_metric),
    (_is("add-med"), _cmd_add_med),
    (_is("remove-med"), _cmd_remove_med),
    (_is("focus-log"), _cmd_focus_log),
    (_is("target"), _cmd_target),
    (_is("set-folder"), _cmd_set_folder),
    (_is("brief-reviewed"), _cmd_brief_reviewed),
    (_is("choose-genome"), _cmd_choose_genome),
    (_is("drug"), _cmd_drug),
    (_is("labs"), _cmd_labs),
    (_is("suggest-tests"), _cmd_suggest_tests),
    (_is("genome"), _cmd_genome),
    (_is("gene-knowledge"), _cmd_gene_knowledge),
    (_is("prescription"), _cmd_prescription),
    (_is("metrics"), _cmd_metrics),
    (_is("focus"), _cmd_focus),
    (_is("brief"), _cmd_brief),
    (_is("brief-review"), _cmd_brief_review),
    (_is("lifestyle"), _cmd_lifestyle),
    (_is("goal"), _cmd_goal),
    (_is("goal-suggest"), _cmd_goal_suggest),
    (_is("clinvar"), _cmd_clinvar),
    (_is("acmg"), _cmd_acmg),
    (_is("secondary-standard"), _cmd_secondary_standard),
    (_is("prs"), _cmd_prs),
    (_is("longevity"), _cmd_longevity),
    (_is("acmg-scan"), _cmd_acmg_scan),
    (_is("capabilities"), _cmd_capabilities),
    (_is("flag-rate"), _cmd_flag_rate),
    (_is("array"), _cmd_array),
    (_is("marker"), _cmd_marker),
    (_is("lab-draw"), _cmd_lab_draw),
    (_is("version"), _cmd_version),
    (_is("update"), _cmd_update),
    (_is("recompute"), _cmd_recompute),
    (_is("coverage"), _cmd_coverage),
    (_is("genotype-sites"), _cmd_genotype_sites),
    (_is("sources"), _cmd_sources),
    (_is("screen"), _cmd_screen),
    (_is("system"), _cmd_system),
    (_is("panel"), _cmd_panel),
    (_is("lipid-genetics"), _cmd_lipid_genetics),
    (_is("ingest-labs"), _cmd_ingest_labs),
    (_is("ingest-studies"), _cmd_ingest_studies),
    (_is("ingest-wearable"), _cmd_ingest_wearable),
    (_is("ingest-garmin"), _cmd_ingest_garmin),
    (_is("reconcile"), _cmd_reconcile),
    (_is("selfcheck"), _cmd_selfcheck),
    (_is("phenoage"), _cmd_phenoage),
    (_is("provenance"), _cmd_provenance),
    (lambda args: args.cmd == 'profile' and (getattr(args, 'sex', None) or getattr(args, 'birth_year', None) or getattr(args, 'height_cm', None) or getattr(args, 'wearable', None) or getattr(args, 'ancestry', None) or getattr(args, 'cgm_timezones', None)), _cmd_profile_with_fields),
    (_is("profile"), _cmd_profile),
]


def _main(argv=None) -> int:
    p = build_parser()
    args = p.parse_args(argv)
    if not getattr(args, "cmd", None):
        # Three lines and a way in, not a catalogue. `--help` is one keystroke
        # away and lists everything; what a bare `scholion` owes the reader is a
        # first move.
        print(_t("cli.bare_hint"))
        return 0
    # An explicit flag beats the environment, the environment beats the default.
    if getattr(args, "lang", None):
        _i18n.set_lang(args.lang)
    patient = getattr(args, "patient", None)
    if patient is True and args.cmd != "init":
        print(f"✗ {_t('cli.patient_needs_id')}", file=sys.stderr)
        return 2
    from . import container as _container
    if isinstance(patient, str) and args.cmd not in ("init", "export", "erase"):
        _container.for_one_command(patient)
    try:
        if args.cmd in ("use", "export", "erase") or (args.cmd == "init" and patient):
            # The two commands whose job IS to change which container is read.
            return _dispatch(p, args)
        # Whatever this command writes goes into the container it read (task 192).
        from . import core
        with _container.pinned(), core.command_genome_input(getattr(args, "vcf", None), getattr(args, "sample", None)):
            from . import lifecycle, contract
            writes = args.cmd in contract.WRITES and not (args.cmd == 'secondary-standard' and args.standard is None)
            lifecycle.record_current('write' if writes or
                                     (args.cmd == 'prs' and getattr(args, 'recalculate', False) and getattr(args, 'yes', False)) else 'read',
                                     'cli-tty' if sys.stdin.isatty() else 'cli-script')
            return _dispatch(p, args)
    finally:
        _container.for_one_command(None)


def _dispatch(p, args) -> int:
    _hint_if_empty(getattr(args, "cmd", None))

    for when, run in _ACTIONS:
        if when(args):
            return run(args)
    for when, run in _QUERIES:
        if when(args):
            out = run(args)
            if isinstance(out, int):
                return out
            res, render = out
            break
    else:
        p.print_help()
        return 2

    if args.json and isinstance(res, dict) and "container" not in res:
        # Whose answer this is (task 192): a skill reading the command line sees
        # the ID in every answer, as a tool's answer carries it. Never the label.
        from . import container as _container
        res = {**res, "container": _container.named()}
    output = json.dumps(res, ensure_ascii=False, indent=2) if args.json else render(res)
    from . import container as _container
    _container.gate()
    print(output)
    if args.cmd == "ingest-labs" and (res.get("errors") or (args.approve is not None and not res.get("ok"))):
        # A file that raised inside the reader is named in the report and the
        # rest of the folder was still processed — but a partial result is not
        # a clean one, and a script that chains on this command must be able to
        # tell the two apart without parsing the text (task 124).
        return 1
    if args.cmd == "mitochondria" and args.yes and res.get("status") != "analyzed":
        return 1
    if args.cmd in ("genotype-sites", "coverage") and not res.get("ok"):
        return 1
    # A value that was REFUSED — a unit not accepted, a marker name unknown, a date
    # that is not a date — printed its reason and exited 0, so a script adding a
    # column of values could not tell which of them never arrived. For the commands
    # that write a value somebody typed, a refusal is a failure of the command.
    # Folder and ingest commands keep answering 0 on «nothing there»: an absence
    # of data is an answer, and their reports already say what was not read.
    if (args.cmd in _VALUE_WRITES or (args.cmd == "profile" and getattr(args, "cgm_timezones", None))) and isinstance(res, dict) and res.get("ok") is False:
        return 1
    if args.cmd == "limits" and args.bed and not res.get("ok"):
        # `scholion limits --bed > weak.bed` must not leave a refusal sentence
        # in a file a laboratory will read as intervals.
        return 1
    if args.cmd == "prs" and (getattr(args, "compare", None) is not None or (getattr(args, "recalculate", False) and getattr(args, "yes", False))) and not res.get("ok"):
        return 1
    if args.cmd == "recompute" and getattr(args, "yes", False) and res.get("started") and not res.get("ok"):
        return 1
    if args.cmd == "selfcheck" and isinstance(res, dict) and any(
            c.get("severity") == "error" for c in res.get("skill_copies") or []):
        # A skill copy that differs from this build fails the check: a session
        # that starts with `selfcheck` must not go on under stale instructions.
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
