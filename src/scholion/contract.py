"""contract.py — the project's public contract and the entry-point parity rule.

Why. One core has three faces: the web interface, the CLI and the Ouroboros
plugin. As long as a capability is added to the web «quickly», it sticks to that
interface: the assistant does not see it, a script cannot call it, and a user
without a browser does not get it. This is not a hypothesis — that is what
happened: «Second opinion», the summary and the health index by body system
lived only in the tabs for half a year.

The rule: **a capability appears in the core and gets an entry point in the CLI
and in the web at the same time**. So that the rule does not rest on memory, the
«API route → CLI command» map lives here, and `tests/test_parity.py` fails if a
route appeared in the server that is neither in the map nor in the exception list.

Exceptions are listed by name and with a reason. There are no silent exceptions:
if a route cannot be reproduced in the CLI, the reason has to be written down.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

PKG = Path(__file__).resolve().parent

# --- «METHOD /route» → the CLI command that gives THE SAME result -----------
# The method in the key is not a formality: on /api/labs GET reads the analysis and
# POST adds a data point — two different capabilities, and covering one does not
# close the other.
PARITY: Dict[str, str] = {
    # reading
    "GET /api/overview": "overview",
    "GET /api/insight-snapshot": "insight-snapshot",
    "POST /api/insight-snapshot": "insight-snapshot",
    "GET /api/visit-sheet": "overview",
    "GET /api/goal": "goal",
    "GET /api/goal-suggest": "goal-suggest",
    "GET /api/labs": "labs",
    "GET /api/drug": "drug",
    "GET /api/suggest-tests": "suggest-tests",
    "GET /api/genome": "genome",
    "GET /api/gene-knowledge": "gene-knowledge",
    "GET /api/genome-status": "genome-status",
    "GET /api/mitochondria": "mitochondria",
    "GET /api/y-lineage": "y-lineage",
    "POST /api/y-lineage": "y-lineage",
    "POST /api/mitochondria": "mitochondria",
    "GET /api/genome-updates": "genome-updates",
    "GET /api/version": "version",
    "GET /api/version/check": "version",
    "GET /api/recompute": "recompute",
    "GET /api/recompute/status": "recompute",
    "GET /api/second-opinion": "second-opinion",
    "GET /api/radar": "radar",
    "GET /api/prescription-check": "prescription",
    "GET /api/medications": "medications",
    "GET /api/limits": "limits",
    # `limits --bed`: the genes a negative cannot rest on, as a BED (task 5).
    "GET /api/limits/bed": "limits",
    "GET /api/evidence-levels": "evidence-levels",
    "GET /api/markers": "markers",
    "GET /api/metrics": "metrics",
    "GET /api/focus": "focus",
    "GET /api/lifestyle-brief": "brief",
    "GET /api/brief-review": "brief-review",
    "GET /api/panel": "panel",
    "GET /api/lifestyle": "lifestyle",
    "GET /api/clinvar": "clinvar",
    "GET /api/acmg": "acmg",
    "GET /api/screen": "screen",
    # One command, two doors: `system` lists, `system KEY` is the card. The map
    # names commands, not invocations (see `goal-suggest` below).
    "GET /api/systems": "system",
    "GET /api/system": "system",
    "GET /api/prs": "prs",
    "POST /api/prs/compare": "prs",
    "GET /api/longevity": "longevity",
    "GET /api/lipid-genetics": "lipid-genetics",
    # Where each domain of the profile comes from: the same block the
    # command prints under `data_sources` (it was mapped to `provenance`,
    # a different function, until 12.09.2026).
    "GET /api/sources": "sources",
    "GET /api/reference-updates": "sources",
    "GET /api/assistant": "assistant",
    # 0.6.0, task 192: which people this workstation holds, and whose data is read.
    "GET /api/patients": "patients",
    # One command, three doors: `target list`, `target set`, `target remove`.
    # The map names commands, not invocations (see `goal-suggest` below).
    "GET /api/targets": "target",
    # writing
    "POST /api/labs": "add-lab",
    "POST /api/targets": "target",
    "POST /api/version/seen": "version",
    "POST /api/reference-updates": "sources",
    "POST /api/update": "update",
    "POST /api/recompute": "recompute",
    "POST /api/recompute/stop": "recompute",
    "POST /api/targets/remove": "target",
    # The same command; `--write` is its flag. The map names commands, not
    # invocations — a route whose CLI twin needs an argument is still covered.
    "POST /api/goal": "goal-suggest",
    "POST /api/medications": "add-med",
    "POST /api/medications/remove": "remove-med",
    "POST /api/metrics": "add-metric",
    "POST /api/focus/log": "focus-log",
    "POST /api/pick-folder": "set-folder",
    "POST /api/choose-genome": "choose-genome",
    "POST /api/secondary-standard": "secondary-standard",
    "POST /api/brief-reviewed": "brief-reviewed",
    "POST /api/wearable-primary": "profile",
    "POST /api/ingest-wearable": "ingest-wearable",
    "POST /api/ingest-garmin": "ingest-garmin",
    "POST /api/ingest-studies": "ingest-studies",
    "POST /api/ingest-labs": "ingest-labs",
    "POST /api/assistant/context": "assistant",      # the --context flag
    "POST /api/use": "use",
    "POST /api/export": "export",
    "POST /api/erase": "erase",
}

# --- routes that have no command and should not have one ------------------
# The reasons below are written for whoever edits this file, and they reach nobody else:
# they surface only in the failure message of tests/test_parity.py. Like the comments and
# the docstrings around them, they are kept in English rather than in the catalogue —
# a phrase no reader of the product can ever see is not a message, it is documentation.
NO_CLI: Dict[str, str] = {
    "GET /api/ping": "a liveness check of the server; there is no server in the CLI",
    "GET /api/i18n": "the catalogue of phrases for the web page's labels; in the CLI the "
                     "process prints its own labels, so there is nobody to hand them to",
    "GET /api/diag": "diagnostics of the browser's network access to the server",
    "GET /api/update-status": "the state of a BACKGROUND server task; in the CLI the task is "
                              "synchronous",
    "POST /api/run-update": "starts the same update_check.sh that the CLI calls directly",
    "GET /api/source-config": "reads the interface settings; in the CLI the path is an argument",
    "POST /api/clear-folder": "resets an interface setting; the inverse of set-folder",
    "POST /api/metrics/profile": "the fields of a web form (sex, height, date of birth)",
}

# CLI commands that have no route and should not have one: this is not a gap in the web.
CLI_ONLY: Dict[str, str] = {
    "coverage": "as `genotype-sites`: the page runs it inside the recompute panel, beside the "
                "other steps, and a button of its own would be a second door onto one long job",
    "genotype-sites": "the page runs this step inside the recompute panel, where its progress is "
                      "shown beside the other steps; a button of its own would be a second door "
                      "onto one job, and two doors onto one long job are how it gets started twice",
    "provenance": "the reverse audit — every profile point traced back to a printed form or "
                  "a correct derivation — runs for minutes over the laboratory folder and "
                  "answers a maintainer's question. The web's source badges read "
                  "`/api/sources`, which is `sources`; until 12.09.2026 that route was "
                  "mapped here, to a different function, and the parity test could not tell.",
    "flag-rate": "how often each flag fires. The web shows the flags themselves; the share "
                 "they fire on is a question about the RULES rather than about this person, "
                 "which is a maintainer's screen and belongs where the other manifests live.",
    "array": "the coverage of a consumer genotyping array against the locus catalogue. The "
             "web already answers the question a reader has — every locus it shows carries its "
             "own three-valued status — and a second, aggregate screen would be a place to "
             "read a percentage without the ceiling that has to travel with it.",
    "marker": "the local marker dictionary — listing, proposing and confirming entries. "
              "Confirming an entry is the act that turns a value into a claim, and the web "
              "interface reads the profile rather than authoring it; the proposal itself is "
              "offered to a model as a tool, which is where an unrecognised row is actually "
              "met.",
    "lab-draw": "recording why a day holds two draws and what stood between them. The web "
                "interface is a reader of the profile, not an author of it: every command that "
                "writes lives on the command line, and this one writes a sentence the person "
                "composes about their own care. It belongs where the ingest that produced the "
                "pair already lives.",
    "acmg-scan": "the pass that produces the table `acmg` reads: it matches the personal "
                 "variant file against the published ClinVar file and writes a table into the "
                 "genome folder. It WRITES, and every command that writes lives on the command "
                 "line; it also takes as long as one pass over two large files, which is not a "
                 "thing a button should start by accident. The web already shows the result — "
                 "and, when the table is absent, says which command produces it.",
    "capabilities": "the manifest of this build. In the web the tab bar IS the manifest — a "
                    "person sees what exists by looking at it — so a page listing commands "
                    "nobody types would answer a question the interface has already answered",
    "serve": "the command that starts the server itself",
    "doc": "a document the output refers to, printed from inside the package: after "
           "`pip install` README, PREPARING-THE-GENOME and DATA-LAYOUT are not on disk, "
           "and advice to open a file somebody cannot open reads as a broken install",
    "skill": "the instruction for an external model: after `pip install` the file lies inside "
             "site-packages and its path cannot be named to a person. Not needed in the web — "
             "no model works there",
    "profile": "a snapshot of the profile for the skill; in the web that state is on the screens",
    "phenoage": "biological age: computed from a panel; in the web it is a block of the overview",
    "reconcile": "the PDF → profile audit, a long maintenance operation",
    "selfcheck": "a short integrity banner for the start of an assistant's session",
    "add-lab": "manual entry of a point; in the web it is a form on the «Labs» tab",
    "redact": "strips a person's identifiers out of text they are about to publish. There is "
              "deliberately no route: a web form that accepts a pasted medical log would "
              "create one more place for that log to exist, and the whole point of the "
              "command is that the text stops existing in fewer places, not more",
    "mcp": "not a report and not a page: it is a PROTOCOL spoken over stdin/stdout for the "
           "length of a session. A web route would mean a second server with its own lifetime "
           "inside the one this command replaces, and a model that wants these answers in a "
           "browser already has the web interface itself",
    "import-fhir": "the direct-file form of FHIR import. The configured-folder ingest-labs route "
                   "and sch_ingest_labs tool import the same bundles through the same core; no "
                   "additional web route accepts arbitrary file paths",
    "import-labs": "a CSV/TSV panel imported from a path on disk. The web has no route because "
                   "a page reachable from a browser must not be able to read an arbitrary file "
                   "by name — that is a file picker's job, and the picker is the next step, not "
                   "this command",
    "add-med": "manual entry of a drug; in the web it is a form on the «Medicines» tab",
    "remove-med": "withdrawing a drug; in the web it is a button on the «Medicines» tab",
    "init": "the first run on an empty machine: it creates the profile's files. The web does "
            "not even start without a profile — this command can have no route",
    "demo": "unfolds a synthetic profile for demonstrations and tests; a maintenance "
            "operation, not a capability of the product",
    "tools": "external command-line tools (bcftools, htslib, mosdepth…): what is missing and "
             "installing it. A statement about the machine, not about the person — and it runs "
             "a package manager, which is the one thing a web page reachable from a browser "
             "must never be able to start",
}

_ROUTE_RE = re.compile(r"""(?:p|u\.path)\s*(?:==|in)\s*\(?["']([^"']+)["']""")


def server_routes() -> List[str]:
    """Routes of the form «GET /api/…» declared in the server.

    The source is read instead of starting the server: the parity test has to work
    where the port is taken or the network is unavailable too. The method is
    determined by which handler body (do_GET / do_POST) the route string occurs in.
    """
    txt = (PKG / "server.py").read_text(encoding="utf-8")
    blocks = []
    for method in ("GET", "POST"):
        start = txt.find(f"def do_{method}(")
        if start < 0:
            continue
        rest = txt[start + 1:]
        nxt = min([i for i in (rest.find("\n    def do_"), rest.find("\nclass ")) if i > 0]
                  or [len(rest)])
        blocks.append((method, rest[:nxt]))
    found = set()
    for method, block in blocks:
        for m in _ROUTE_RE.findall(block):
            if m.startswith("/api/"):
                found.add(f"{method} {m}")
        for tup in re.findall(r"(?:p|u\.path)\s+in\s+\(([^)]*)\)", block):
            for s in re.findall(r"['\"]([^'\"]+)['\"]", tup):
                if s.startswith("/api/"):
                    found.add(f"{method} {s}")
    return sorted(found)


def cli_commands() -> List[str]:
    """The list of CLI commands — from the parser itself, not by a regex over the source."""
    from . import cli
    parser = cli.build_parser()
    for action in parser._subparsers._group_actions:      # noqa: SLF001 — argparse gives no public path
        if action.choices:
            return sorted(action.choices)
    return []


# --- the third face: the Ouroboros plugin ---------------------------------
# The docstring at the top of this file names three faces of one core, and until
# v0.3.1 the map covered two. The plugin drifted exactly the way the web had
# before the map existed: nine capabilities — including `limits`, the answer to
# «what can this data NOT tell you» — had a CLI command and a route and no tool,
# so a model connected through Ouroboros could not ask for them. The model is the
# reader who needs `limits` most, and it was the one that could not call it.
#
# The map below is CLI command → tool name. Everything a CLI read command
# produces is expected to have a tool unless a reason is written down.
PLUGIN: Dict[str, str] = {
    # `skill --rules` and `sch_rules` are one capability with two doors. It was
    # excused from the plugin face on the reasoning that a model calling for its
    # own instruction reads itself — true while the only door carried the
    # instruction with it. The tool interface does not: a model arriving there is
    # handed a list of tools and nothing about what it must not say, so asking for
    # the canon is not a loop, it is the only way to get it.
    "skill": "sch_rules",
    "drug": "sch_check_drug_gene",
    "labs": "sch_analyze_labs",
    "suggest-tests": "sch_suggest_tests",
    "genome": "sch_genome_lookup",
    "gene-knowledge": "sch_gene_knowledge",
    "prescription": "sch_check_prescription",
    "metrics": "sch_health_metrics",
    "lifestyle": "sch_lifestyle",
    "clinvar": "sch_clinvar_findings",
    "prs": "sch_prs",
    "longevity": "sch_longevity",
    "goal": "sch_goal",
    "phenoage": "sch_phenoage",
    "provenance": "sch_provenance",
    "ingest-labs": "sch_ingest_labs",
    "ingest-studies": "sch_ingest_labs",
    "overview": "sch_overview",
    "insight-snapshot": "sch_insight_snapshot",
    "second-opinion": "sch_second_opinion",
    "limits": "sch_limits",
    "sources": "sch_sources",
    "lab-draw": "sch_lab_draw",
    "marker": "sch_marker_propose",
    "array": "sch_array",
    "flag-rate": "sch_flag_rate",
    "radar": "sch_radar",
    "focus": "sch_focus",
    "brief": "sch_brief",
    "acmg": "sch_acmg",
    "goal-suggest": "sch_goal_suggest",
    "lipid-genetics": "sch_lipid_genetics",
    "screen": "sch_screen",
    "system": "sch_system",
    # The version and the update (owner, 14.09.2026): a person using the product
    # through an assistant never sees the page's update note, so the assistant is
    # told. `sch_version` reads; `sch_update` installs only with confirm=true,
    # which its description reserves for the person's own yes.
    "version": "sch_version",
    "update": "sch_update",
    # The recompute (owner, 18.09.2026: «надо упростить путь CLI и MCP»). Until
    # 0.5.4 this was in NO_PLUGIN, for a reason that has since stopped being true:
    # «a tool call that times out would leave a model reporting on a job it can no
    # longer see». The progress is a file now, and the tool never blocks on the
    # job — without `confirm` it only reads the plan, with `confirm` it starts the
    # steps in the background and returns, and the next call reads the same file
    # the page and the terminal read. A person whose only face is an assistant had
    # no way at all to be told what their data needs recomputing.
    "recompute": "sch_recompute",
    # The one write a model may hold, and the reason is in DICTATED: the person
    # says what happened, the assistant writes it down and invents nothing.
    "focus-log": "sch_focus_log",
    # Reads the canon sends a model to, and reads whose absence was excused by a
    # sentence that was not true (an outside report against 0.4.11). «The list is
    # already inside overview» — the overview carries a count; «already inside
    # overview» of the genome status — it carries the word «connected»; «the
    # legend travels inside every answer that carries a level» — the laboratory
    # report prints the letter alone. Every one of them is a read, so the rule
    # that exactly the named tools write is untouched. Where a reading belongs to
    # a subject a tool already covers it is that tool's second reading, behind
    # the flag PLUGIN_ARGS names, so that the door stays short.
    "medications": "sch_medications",
    "genome-status": "sch_genome_status",
    "mitochondria": "sch_mitochondria",
    "y-lineage": "sch_y_lineage",
    "genome-updates": "sch_genome_status",
    "selfcheck": "sch_selfcheck",
    "reconcile": "sch_selfcheck",
    "capabilities": "sch_capabilities",
    "markers": "sch_analyze_labs",
    "evidence-levels": "sch_rules",
    "profile": "sch_overview",
}

#: The arguments that make a tool answer for THIS command, where one tool answers
#: for more than one. A command absent from here is its tool's plain call.
PLUGIN_ARGS: Dict[str, Dict[str, Any]] = {
    "ingest-studies": {"kind": "studies"},
    "genome-updates": {"updates": True},
    "reconcile": {"full": True},
    "markers": {"catalogue": True},
    "evidence-levels": {"levels": True},
    "profile": {"snapshot": True},
}

# Commands with no tool, and why. The bar is deliberately higher than for the web:
# a model that cannot see a capability does not know it is missing, and will
# answer from what it has instead of saying it cannot.
NO_PLUGIN: Dict[str, str] = {
    "export": "carries a person's entire data outside the container; only a person authorizes it",
    "erase": "permanently removes a person's originals and derived data; only a person authorizes it",
    "coverage": "runs samtools over an alignment of tens of gigabytes and replaces the coverage "
                "table beside the profile; a person starts it, for the same reason as `recompute`",
    "genotype-sites": "runs bcftools over an alignment of tens of gigabytes and replaces a file in "
                      "the genome folder; a person starts it, for the same reason as `recompute`",
    "acmg-scan": "writes the table the ACMG screen reads, out of the person's variant file "
                 "and a reference file they downloaded, and runs for as long as a pass over "
                 "both: a job on the person's machine, started with their yes. A model is not "
                 "left without it — `sch_acmg` answers «this has not been run», which is not a "
                 "clean result, and `sch_recompute` offers the scan as a step whenever a "
                 "genome is connected and no table of it exists.",
    "serve": "starts a server; a model has no browser to point at it",
    "init": "creates the profile directory — the person's decision, not a model's",
    "demo": "lays out a fictional profile; a model asking for one is a model about to "
            "confuse it with the person's own",
    "doc": "prints a document that ships with the package; the model is handed the "
           "instruction directly and does not read the product's manuals",
    "assistant": "describes how to connect a model — addressed to the person doing the "
                 "connecting",
    "redact": "strips identifiers out of text a person is about to publish — the one "
              "command whose entire purpose is that the text reaches FEWER places",
    "tools": "checks for external programs and offers to install them — a package "
             "manager is not a thing a model should be reaching for",
    # writes: a model does not change the profile. The canon it is handed says so, and
    # the absence of a tool is what makes that more than a promise.
    "add-lab": "a write", "add-med": "a write", "remove-med": "a write",
    "add-metric": "a write", "set-folder": "a write",
    # The one question about the genome a program may not answer. Every file in
    # that folder is the person's, called from the person's own reads; which of
    # them is the genome and which an extraction from it is a fact only they
    # hold, and a model picking for them would be picking what everything else
    # is then read out of.
    "choose-genome": "a write, and the choice is the person's own",
    "secondary-standard": "a write, the person chooses the secondary-findings standard",
    # A model may write the wording of a brief; it may not certify that the
    # wording still holds against numbers that arrived after it. That sentence is
    # the person's, and a tool that let a model sign it would put the assistant's
    # own text beyond the one check there is on it.
    "panel": "the catalogue's description of a panel — its sentences, sources and studies. A "
             "model reads the same rows, each with its source, through `sch_system` in the "
             "clinician's register; a second tool over the same file would be a second door",
    "brief-review": "builds a request that a person hands to a model; a model in a tool session "
                    "reads the same facts through `sch_brief` and `sch_analyze_labs` and needs no "
                    "request addressed to itself",
    "brief-reviewed": "a write, and the statement it records is the person's own",
    "import-labs": "a write", "ingest-garmin": "a write",
    "ingest-wearable": "a write",
    "import-fhir": "a write",
    # Dictated, like `focus-log`, and unlike it not a tool. What the journal
    # records is an event; what a target records is a NUMBER that from then on
    # stands beside every value of a marker and shapes a question for the
    # clinician. A model writing such a number on the person's word is a
    # narrower act than inventing one and a wider one than noting a glass of
    # wine, and which side of the line it falls on is the owner's decision to
    # record here — not this task's to assume. The model is not left silent:
    # the instruction names the command, and `sch_analyze_labs` already shows
    # the target beside the corridor once a person has entered it.
    "target": "a write of a figure the person relays from their clinician; whether "
              "a model may hold that pen is a decision the owner records, and the "
              "reading half already reaches the model through sch_analyze_labs",
    # 0.6.0, task 192 (§4.5 of the brief): the workstation is the person's.
    "patients": "lists the other people this workstation holds; a model working for one of "
                "them has no use for the others' IDs, and a list of them widens the "
                "conversation to people who are not in it",
    "use": "switches whose data every answer after it is about — a person's act, never a "
           "model's (P4)",
    "mcp": "it IS the tool surface — a tool that starts the tool server would be a loop, and the "
           "model calling it is already talking to the thing this command would start",
}


def plugin_tools() -> List[str]:
    """The tool names the plugin actually registers — asked of the module, not a regex."""
    from . import ouroboros_tools
    return sorted(t.name for t in ouroboros_tools.get_tools())


def check_plugin_parity() -> List[str]:
    """Discrepancies between the CLI and the plugin. Empty list = parity is upheld."""
    problems: List[str] = []
    cmds, tools = set(cli_commands()), set(plugin_tools())
    for cmd in sorted(cmds):
        if cmd in PLUGIN:
            if PLUGIN[cmd] not in tools:
                problems.append(f"«{cmd}» → the map names the tool «{PLUGIN[cmd]}», "
                                f"and the plugin does not register it")
        elif cmd not in NO_PLUGIN:
            problems.append(
                f"«{cmd}»: the command exists and no tool answers to it. Add one and a line "
                f"to PLUGIN, or write the reason into NO_PLUGIN — there are no silent "
                f"exceptions, and a model cannot notice a capability it was never shown")
    for cmd, tool in PLUGIN.items():
        if cmd not in cmds:
            problems.append(f"the map binds «{cmd}» to «{tool}», and the CLI has no such command")
    for tool in sorted(tools):
        if tool not in set(PLUGIN.values()):
            problems.append(f"tool «{tool}» answers to no command: either it is a capability "
                            f"the other two faces lack, or the map is stale")
    return problems


# --- what a client is told about each tool before it calls it ---------------
# MCP lets a server say, per tool, whether it only reads, whether a write
# replaces something rather than adding to it, and whether it reaches outside
# the machine. A client uses the three to decide what to ask the person before a
# call, and a catalogue reviewer reads them as promises. Written by hand beside
# 39 tools they would drift from WRITES the way the reasons in NO_PLUGIN drifted
# from the build, so they are derived:
#
#   readOnlyHint      no command answered by the tool is in WRITES.
#   destructiveHint   the tool replaces what was there. Two do: `sch_update`
#                     replaces the installed program, `sch_recompute` replaces
#                     the derived files. Every other write adds a line.
#   openWorldHint     the tool may send a request off the machine. The hosts are
#                     named, and a test runs every tool with the network cut at
#                     `net._open` and compares what was asked for with this map.
#
# One network request is outside the map on purpose: the once-a-day question to
# the package registry about a newer build (`upgrade.session_note`) rides on
# whichever tool is called first. It is the product's, not the tool's, and the
# plugin README says so in words instead.

#: Tool → the hosts it may ask, and why. A tool absent from here asks nothing.
OPEN_WORLD: Dict[str, Dict[str, Any]] = {
    "sch_check_drug_gene": {
        "hosts": ("rxnav.nlm.nih.gov", "mor.nlm.nih.gov", "api.cpicpgx.org",
                  "api.mymemory.translated.net"),
        "why": "resolves the drug name to its class and the gene–drug pair; only the drug name leaves"},
    "sch_check_prescription": {
        "hosts": ("rxnav.nlm.nih.gov", "mor.nlm.nih.gov", "api.cpicpgx.org",
                  "api.mymemory.translated.net"),
        "why": "resolves the drug name to its class and the gene–drug pair; only the drug name leaves"},
    "sch_genome_lookup": {
        "hosts": ("rest.ensembl.org",),
        "why": "resolves an rsID to its position; only the rsID leaves"},
    "sch_version": {
        "hosts": ("pypi.org",),
        "why": "asks the package registry for the newest version; nothing about the person leaves"},
    "sch_update": {
        "hosts": ("pypi.org",),
        "why": "fetches the newer build, and only with confirm=true"},
}

#: The writes that replace rather than add.
DESTRUCTIVE = frozenset({"sch_update", "sch_recompute", "sch_mitochondria", "sch_y_lineage"})


def tool_commands(tool: str) -> List[str]:
    """The CLI commands a tool answers for."""
    return sorted(c for c, t in PLUGIN.items() if t == tool)


def tool_writes(tool: str) -> bool:
    return any(c in WRITES for c in tool_commands(tool))


def tool_annotations(tool: str) -> Dict[str, Any]:
    """The MCP `annotations` of one tool, without its title (that one is a phrase)."""
    writes = tool_writes(tool)
    out: Dict[str, Any] = {"readOnlyHint": not writes,
                           "openWorldHint": tool in OPEN_WORLD}
    if writes:
        out["destructiveHint"] = tool in DESTRUCTIVE
    return out


# --- why a command has no tool, in a form that can be checked ---------------
# NO_PLUGIN holds sentences, and a sentence is for a reader: nothing could hold
# it to what the build does. Two of them were false for months — «the list is
# already inside overview», of a list the overview only counts — and three more
# excused a command because it writes while the manifest, computed from another
# table, called the same command a read. Nobody lied; two statements about one
# thing were kept in two places and nothing compared them.
#
# So beside every sentence stands a KIND, from a closed list, and what each kind
# promises is checked:
#
#   writes            it changes the record, and a model does not hold that pen.
#                     The command is in WRITES — the manifest says the same.
#   person_starts     a long job on the person's machine, in WRITES as well. The
#                     tools named are how a model starts it with the person's
#                     yes, and the job is one of the steps that tool runs.
#   reached_through   what it prints reaches a model through the tools named. A
#                     PROBE runs both on a profile and compares — the claim is
#                     measured, the way «already inside overview» never was.
#   for_the_person    about connecting, serving or installing the product, or a
#                     text addressed to the person. It holds no fact about them
#                     that a model would otherwise have to guess.
#
# A reason may name a tool only when that tool is listed beside it.
TOOLLESS_KINDS = ("writes", "person_starts", "reached_through", "for_the_person")

TOOLLESS: Dict[str, Any] = {
    "add-lab": ("writes", ()), "add-med": ("writes", ()), "remove-med": ("writes", ()),
    "add-metric": ("writes", ()), "set-folder": ("writes", ()), "init": ("writes", ()),
    "demo": ("writes", ()), "choose-genome": ("writes", ()), "secondary-standard": ("writes", ()), "redact": ("writes", ()),
    "brief-reviewed": ("writes", ()), "import-labs": ("writes", ()),
    "import-fhir": ("writes", ()),
    "ingest-garmin": ("writes", ()), "ingest-wearable": ("writes", ()),
    # The reading half is a tool: the target stands beside the corridor there.
    "target": ("writes", ("sch_analyze_labs",)),
    "coverage": ("person_starts", ("sch_recompute",)),
    "genotype-sites": ("person_starts", ("sch_recompute",)),
    "acmg-scan": ("person_starts", ("sch_recompute", "sch_acmg")),
    "panel": ("reached_through", ("sch_system",)),
    "brief-review": ("for_the_person", ("sch_brief", "sch_analyze_labs")),
    "serve": ("for_the_person", ()), "mcp": ("for_the_person", ()),
    "doc": ("for_the_person", ()), "assistant": ("for_the_person", ()),
    "tools": ("for_the_person", ()),
    "patients": ("for_the_person", ()), "use": ("for_the_person", ()),
    "export": ("writes", ()), "erase": ("writes", ()),
}

#: Where the canon lives inside a build. The source tree keeps the original at
#: the top; `sync_rules` holds this copy equal to it, and this one ships.
CANON = "skill/ASSISTANT-RULES.md"


def canon_text() -> str:
    from pathlib import Path as _P
    return (_P(__file__).resolve().parent / CANON).read_text(encoding="utf-8")


def commands_named_in(text: str) -> List[str]:
    """The commands a text names in code spans, in the order it names them.

    `selfcheck`, `scholion selfcheck` and `python3 -m scholion selfcheck --lab-dir X`
    all name one command. A word that merely equals a command — «the profile»,
    «a marker» — is not in a code span and is not a naming.
    """
    import re as _re
    known = set(cli_commands())
    out: List[str] = []
    for span in _re.findall(r"`([^`\n]+)`", text or ""):
        words = span.strip().split()
        while words and words[0] in ("python3", "python", "-m", "scholion"):
            words = words[1:]
        if words and words[0] in known and words[0] not in out:
            out.append(words[0])
    return out


def tool_call(cmd: str) -> Optional[str]:
    """The call that answers for a command at the tool door — `sch_x`, or
    `sch_x with full=true` — or None when no tool does."""
    tool = PLUGIN.get(cmd)
    if not tool:
        return None
    args = PLUGIN_ARGS.get(cmd) or {}
    if not args:
        return tool
    said = ", ".join(f"{k}={str(v).lower() if isinstance(v, bool) else v}"
                     for k, v in sorted(args.items()))
    return f"{tool} with {said}"


def check_door_claims() -> List[str]:
    """What is SAID about the tool door against what the build does. Empty = they agree."""
    import re as _re
    from . import ouroboros_tools
    problems: List[str] = []
    schemas = {t.name: t.schema for t in ouroboros_tools.get_tools()}
    # 1. every excuse has a kind, and every kind an excuse
    for cmd in sorted(set(NO_PLUGIN) | set(TOOLLESS)):
        if cmd not in TOOLLESS:
            problems.append(f"«{cmd}» is excused from the tool door by a sentence and no kind: "
                            f"add it to TOOLLESS, so that what the sentence claims can be held")
            continue
        if cmd not in NO_PLUGIN:
            problems.append(f"«{cmd}» has a kind in TOOLLESS and no sentence in NO_PLUGIN")
            continue
        kind, through = TOOLLESS[cmd]
        if kind not in TOOLLESS_KINDS:
            problems.append(f"«{cmd}»: «{kind}» is not one of {TOOLLESS_KINDS}")
        # 2. what is excused as a write is a write in the manifest, and the reverse
        writes = kind in ("writes", "person_starts")
        if writes and cmd not in WRITES:
            problems.append(f"«{cmd}» has no tool because it writes, and WRITES does not list it: "
                            f"the manifest tells a model it is safe to call to answer a question")
        if cmd in WRITES and not writes:
            problems.append(f"«{cmd}» is in WRITES and is excused from the tool door as «{kind}»")
        # 3. a route that is promised exists
        for tool in through:
            if tool not in schemas:
                problems.append(f"«{cmd}» is said to be reached through «{tool}», and no such "
                                f"tool is registered")
        if kind in ("person_starts", "reached_through") and not through:
            problems.append(f"«{cmd}» is «{kind}» and names no tool it is reached through")
        # 4. a sentence names only the tools listed beside it
        for tool in sorted(set(_re.findall(r"\bsch_[a-z_]+", NO_PLUGIN[cmd]))):
            if tool not in through:
                problems.append(f"the reason for «{cmd}» names «{tool}», which is not listed "
                                f"beside it in TOOLLESS — a claim nothing checks")
    # 5. the steps a model is told it can start are steps the recompute runs
    runners: Dict[str, Any] = {}
    try:
        from . import recompute as _recompute
        runners = dict(_recompute.RUNNERS)
    except Exception as exc:                                         # noqa: BLE001
        problems.append(f"the recompute steps could not be read: {type(exc).__name__}")
    for cmd, (kind, through) in sorted(TOOLLESS.items()):
        if kind == "person_starts" and "sch_recompute" in through \
                and f"scholion {cmd}" not in runners:
            problems.append(f"«{cmd}» is said to be started through sch_recompute, and the "
                            f"recompute has no such step")
    # 6. the arguments of a second reading are parameters of the tool
    for cmd, args in sorted(PLUGIN_ARGS.items()):
        tool = PLUGIN.get(cmd)
        if not tool:
            problems.append(f"PLUGIN_ARGS names «{cmd}», which has no tool")
            continue
        props = ((schemas.get(tool) or {}).get("parameters") or {}).get("properties") or {}
        for name in args:
            if name not in props:
                problems.append(f"«{cmd}» is answered by {tool} with «{name}», and the tool "
                                f"takes no such parameter")
    # 7. two commands behind one tool are two different calls
    calls: Dict[str, str] = {}
    for cmd in sorted(PLUGIN):
        call = tool_call(cmd) or ""
        if call in calls and PLUGIN_ARGS.get(cmd) is None and PLUGIN_ARGS.get(calls[call]) is None \
                and (cmd, calls[call]) not in _ONE_CALL_TWO_NAMES \
                and (calls[call], cmd) not in _ONE_CALL_TWO_NAMES:
            problems.append(f"«{cmd}» and «{calls[call]}» are both answered by the plain call "
                            f"{call}: one of them needs its arguments in PLUGIN_ARGS")
        calls.setdefault(call, cmd)
    # 8. a command the canon names is a command this door answers
    try:
        named = commands_named_in(canon_text())
    except OSError as exc:
        named = []
        problems.append(f"the canon could not be read: {type(exc).__name__}")
    for cmd in named:
        if cmd not in PLUGIN and cmd not in CANON_FORBIDS:
            problems.append(f"the canon names «{cmd}», and no tool answers for it: a model "
                            f"that reads the rule through the tool door cannot follow it")
    return problems


#: Commands the canon names only to say when a model may NOT start them (task
#: 192, rule 18): listing, switching, exporting and erasing containers are
#: the person's acts, so there are no tools for them on purpose.
CANON_FORBIDS = frozenset({"use", "patients", "export", "erase"})

#: Commands that really are one call under two names.
_ONE_CALL_TWO_NAMES: Tuple[Tuple[str, str], ...] = ()


# --- the fourth face: what the model is TOLD exists -------------------------
# A capability the instruction does not name is, from a model's side, a
# capability that does not exist. It will answer from what it knows about
# instead — which is the failure this whole layer is built to prevent, arriving
# through the one door nobody was watching.
#
# Measured before this list was written: the shared instruction named 40 of 47
# commands. Three of the seven missing were real capabilities — `acmg`,
# `goal-suggest`, `lipid-genetics` — and two of those three had been added the
# same week. The other four are meta and are recorded below.
#
# Deliberately a CHECK and not a generator. The block in the instruction carries
# curated invocations — `genome rs0000000`, `phenoage --panels`, `tools --set
# NAME` — which are worth more to a reader than a line per bare command, and a
# generator would flatten them. What must not happen is silent absence.
INSTRUCTION_DOC = "share/skill/INSTRUCTION.md"

NO_INSTRUCTION: Dict[str, str] = {
    "export": "exports private records; not offered to a model",
    "erase": "erases originals and derived files; not offered to a model",
    # Task 192: which person the workstation reads is chosen by a person (P4).
    # The canon's one rule about them — act only on an ID the person named in
    # that turn — travels with the agent faces, not as an invitation here.
    "patients": "lists the other people on this workstation; a model working for one of them "
                "has no business with the others",
    "use": "switches the person every answer is about; that is the person's act (P4)",
    "demo": "lays out a fictional profile — offering it to a model invites the one confusion "
            "this project cannot afford, between the demo and the person",
    # `doc` was excused here on the reasoning that a model is handed its
    # instruction directly and has no use for the manuals. One of them turned out
    # to be addressed to the model itself: `connecting-an-agent` is how an
    # assistant reaches this product at all, and an assistant that cannot find it
    # invents what it needs instead. The excuse is removed rather than amended —
    # the instruction names the command now, and the four faces agree again.
    "skill": "prints this very instruction to a person. A model calling it reads itself",
    # `redact` used to be excused here on the reasoning that it is addressed to
    # the person. The instruction names it as of 24.08.2026, and the guard below
    # is what noticed the two statements had come apart. Naming it is the better
    # of the two: an assistant asked «can I show this fragment to my doctor»
    # should know the command exists — recommending it is not the same act as
    # running it, and the tool list still does not carry it (see NO_PLUGIN).
}


def instruction_text() -> str:
    """The shared instruction, wherever this build keeps it.

    The source repository keeps it at INSTRUCTION_DOC; the built package does
    not carry share/ and keeps the identical copy (sync_rules holds them equal)
    beside this module. The first version of this function knew only the first
    address — and passed every test in the repository it was written in, then
    failed inside the package on the owner's publish run: a check agreeing with
    the single environment its author sat in, the same class again.
    """
    from pathlib import Path as _P
    here = _P(__file__).resolve()
    for candidate in (here.parents[2] / INSTRUCTION_DOC,
                      here.parent / "skill" / "INSTRUCTION.md"):
        if candidate.is_file():
            return candidate.read_text(encoding="utf-8")
    raise FileNotFoundError(
        "the shared instruction is in neither of its two homes: "
        f"{INSTRUCTION_DOC} (source repository) or skill/INSTRUCTION.md "
        "(inside the package)")


def check_instruction_parity() -> List[str]:
    """Every command is either named in the instruction or excused by name."""
    import re as _re
    problems: List[str] = []
    try:
        text = instruction_text()
    except OSError:
        return []            # the shared source does not travel inside the package
    for cmd in sorted(cli_commands()):
        named = bool(_re.search(r"\bscholion %s\b" % _re.escape(cmd), text))
        if named and cmd in NO_INSTRUCTION:
            problems.append(f"«{cmd}» is excused in NO_INSTRUCTION and named anyway — "
                            f"decide which is true")
        elif not named and cmd not in NO_INSTRUCTION:
            problems.append(f"«{cmd}»: the instruction does not name it, so no model knows "
                            f"it exists. Add a line, or a reason to NO_INSTRUCTION")
    return problems


# --- the interface can render every phrase it reaches for -------------------
def check_i18n_keys() -> List[str]:
    """Literal keys used by the page exist in BOTH catalogues.

    A missing key does not crash: the page prints ⟦web.some.key⟧ where a sentence
    should be. Which means it fails in front of the reader and nowhere else — no
    exception, no log, no test — and only in the language that lacks it, so it is
    invisible to whoever wrote the other one.

    Only literal keys are checked. `t('goalgen.skip.' + reason)` is composed at
    run time and no static check can resolve it; those families are covered by
    the tests that own the value sets instead, which is the honest division.
    """
    import re as _re
    from pathlib import Path as _P
    from .i18n import en as _en, ru as _ru
    html = (_P(__file__).resolve().parent / "web" / "index.html").read_text(encoding="utf-8")
    used = set(_re.findall(r"""\bt\(\s*['"]([a-zA-Z0-9_.]+)['"]""", html))
    plural = set(_re.findall(r"""\bplural\([^,]+,\s*['"]([a-zA-Z0-9_.]+)['"]""", html))
    problems: List[str] = []
    for lang, cat in (("en", _en.MESSAGES), ("ru", _ru.MESSAGES)):
        for k in sorted(used):
            if k.endswith(".") or k in cat:
                continue        # a composed prefix, or present
            problems.append(f"{lang}: the page asks for «{k}» and the catalogue has no such "
                            f"key — it will print ⟦{k}⟧ to the reader")
        for k in sorted(plural):
            missing = [f for f in ("one", "few", "many") if f"{k}.{f}" not in cat]
            if missing:
                problems.append(f"{lang}: «{k}» is used as a plural and lacks the "
                                f"{', '.join(missing)} form(s)")
    return problems


# --- commands that change something, and the line inside that set -----------
# Every one of these writes. They do not all write the same KIND of thing, and
# the difference decides which of them a model may be handed.
#
# The distinction was forced by a test rather than chosen: an assertion that «no
# tool writes to the profile» went red on `sch_ingest_labs`, which has been in
# the plugin from the beginning. The claim was false and had been for months —
# the earlier version of that test checked a hand-written list that happened not
# to contain it, which is the shape of a check that agrees with its author.
#
# So the honest split. AUTHORS creates a value that exists nowhere else: somebody
# decides a number and it becomes part of the person's record. TRANSCRIBES moves
# what is already in the person's own documents — a folder of laboratory PDFs
# they pointed at, a device export they downloaded — into the profile, and
# invents nothing. A model transcribing a form the person put in a folder is a
# different act from a model typing a value it settled on itself, and only the
# second is the one the canon forbids.
WRITES = {
    "insight-snapshot",
    "export", "erase",
    "init", "demo", "add-lab", "add-med", "remove-med", "add-metric", "focus-log",
    "set-folder", "import-labs", "import-fhir", "ingest-labs", "ingest-studies", "ingest-garmin",
    "ingest-wearable",
    "redact",
    "target",
    # Found by the audit of 12.09.2026: both write and neither was listed, so
    # the partition below did not know them and the capability manifest called
    # them reads. `lab-draw` writes the reason a day holds two draws; `marker`
    # files a proposal for a marker name (and a person's confirmation of one).
    "lab-draw", "marker",
    # Task 183: both rebuild what the person's own documents and alignment
    # already hold; neither decides a value.
    "recompute", "genotype-sites", "coverage", "mitochondria", "y-lineage",
    # 0.5.2: installs a newer build into the environment — the program, not the data.
    "update",
    # Found when the reasons for a missing tool became checkable: each of the
    # three was excused from the tool door BECAUSE it writes, and none was listed
    # here — so the manifest told a model «reads only, safe to call to answer a
    # question» about a command that records which file is the person's genome.
    # `acmg-scan` writes the table the screen reads; `choose-genome` writes the
    # choice; `brief-reviewed` writes the person's statement that a brief holds.
    "acmg-scan", "choose-genome", "secondary-standard", "brief-reviewed",
}

# Creates a value that came from nobody's document. None of these is a tool, and
# a test keeps it that way.
AUTHORS = {
    # Human-only disposition of records, like remove-med, not transcription
    # or a model-authored medical fact. Neither has a tool entry point.
    "export", "erase",
    "add-lab", "add-med", "remove-med", "add-metric",
    "init", "demo", "set-folder",
    # Which file is the genome is a fact only the person holds; the command
    # records their answer, and no document states it.
    "choose-genome", "secondary-standard",
}

# The third kind, and it was forced by a person rather than by a test. The owner
# asked to be able to say «note that yesterday had a glass of wine» and have it
# recorded — and `focus-log` sat in AUTHORS, so no tool could.
#
# Reading it as authoring was wrong, but so would reading it as transcription:
# there is no document. What there is, is the person's own testimony, given in
# the turn, and the assistant writing it down verbatim. That is a third act and
# it deserves its own name rather than being smuggled into one of the two.
#
# The boundary that makes it safe is not the command, it is what may go in: an
# entry records THAT there was wine, a late meal, a dose taken. It never records
# what any of that did — no number that later reads as a measurement, no
# conclusion the model reached. The journal is evidence to be analysed later,
# not an analysis. The instruction says this in the same words.
#
# Decision of the owner, 24.08.2026.
#
# `target` is the second of this kind (task 170, 12.09.2026). The person
# relays what the treating clinician set — «TSH 1–2, set on the 12th» — and it
# is written down with who said it and when. Nobody's document (the figure was
# spoken at an appointment), and not the product's own value either: the writer
# refuses a target that names no author. Being dictated does not make it a
# tool; that half of the decision is recorded in NO_PLUGIN.
#
# `lab-draw` and `marker` are the third and fourth (audit of 12.09.2026, which
# found both writing while listed nowhere). `lab-draw` is testimony in the
# same sense as the journal: the person says what stood between two draws,
# and it is written down verbatim beside the measurements it explains — never
# a value. `marker` records a NAME the person's forms use for a marker the
# dictionary does not know, and it is stored as a proposal until a person
# confirms it; a model may propose (the tool says so in its description) and
# may not confirm. Both ARE tools, because what they write is what was said
# and the engine reads a proposal as nothing until it is confirmed.
#
# `brief-reviewed` is the fifth: the person says the wording of a brief still
# holds against the numbers that arrived after it, and that sentence is written
# down as theirs. Not a tool — a model may not certify its own text.
DICTATED = {"focus-log", "target", "lab-draw", "marker", "brief-reviewed"}

# Moves the person's own documents into the profile. `ingest-labs` IS a tool, on
# purpose and recorded here rather than by omission: a model that has just been
# handed a folder of new results should be able to load them, and the values it
# writes are the laboratory's, read off the form.
TRANSCRIBES = {"ingest-labs", "ingest-studies", "ingest-garmin", "ingest-wearable",
               "insight-snapshot",  # saves existing deterministic facts, never authors measurements
               "import-labs", "import-fhir",
               "redact", "recompute", "genotype-sites", "coverage", "mitochondria", "y-lineage",
               # Rebuilds a table out of the person's own variant file, like the
               # two beside it; decides no value.
               "acmg-scan"}

# The fourth kind (owner, 14.09.2026): neither data nor testimony — the program
# itself. `update` installs a newer build into the environment it runs from. A
# model may hold it, and only this way: the tool installs nothing without
# confirm=true, and its description reserves that for the person's own yes.
INSTALLS = {"update"}


def capabilities() -> Dict[str, Any]:
    """What this build can do, for a reader that is not a person.

    THE COMMAND LINE IS A MODEL-FACING SURFACE FIRST. That is not how this file
    read until now — it spoke of «a person typing, and every script» — and the
    correction matters more than the wording. A model reaching Scholion through
    a shell learns what to run from its INSTRUCTION, not by exploring: it will
    not try `--help` on a hunch, it will answer from what it already believes.
    So the instruction being complete is not a nicety of documentation, it is the
    discovery mechanism of the main surface, and the day it falls behind, the
    surface silently shrinks to whatever the instruction remembers.
    
    This function is the second route to the same truth, and it exists because
    the first one is a hand-written document. Generated from the parser and from
    the maps above, it cannot fall behind them; a model with a stale instruction
    and a current binary can ask the binary. `scholion capabilities --json`.
    """
    out = []
    from . import cli as _cli
    parser = _cli.build_parser()
    helps: Dict[str, str] = {}
    for action in parser._subparsers._group_actions:      # noqa: SLF001
        if action.choices:
            for sub in action._get_subactions():          # noqa: SLF001
                helps[sub.dest] = (sub.help or "").strip()
    routes = {cmd: r for r, cmd in PARITY.items()}
    try:
        named = instruction_text()
    except OSError:
        named = ""
    import re as _re
    for cmd in sorted(cli_commands()):
        out.append({
            "command": cmd,
            "does": helps.get(cmd, ""),
            "writes": cmd in WRITES,
            "kind": ("authors" if cmd in AUTHORS
                     else "transcribes" if cmd in TRANSCRIBES
                     else "dictates" if cmd in DICTATED
                     else "installs" if cmd in INSTALLS else "reads"),
            "faces": {
                "cli": True,
                "web": routes.get(cmd),
                "plugin": PLUGIN.get(cmd),
                "plugin_call": tool_call(cmd),
                "plugin_absent": ({"kind": TOOLLESS[cmd][0], "through": list(TOOLLESS[cmd][1]),
                                   "why": NO_PLUGIN.get(cmd, "")}
                                  if cmd in TOOLLESS and cmd not in PLUGIN else None),
                "instruction": bool(named and _re.search(
                    r"\bscholion %s\b" % _re.escape(cmd), named)),
            },
        })
    from . import __version__
    return {"version": __version__, "count": len(out), "commands": out,
            "access": access(),
            "reads_only": sorted(c["command"] for c in out if not c["writes"]),
            "writes": sorted(c["command"] for c in out if c["writes"])}


#: Environment variables whose NAME would suggest a secret. There are none, and
#: this is how that is said to a machine rather than promised in prose: the list
#: below is matched against the variables the tree actually reads, so the claim
#: cannot outlive the code.
_SECRET_LOOKING = ("TOKEN", "KEY", "SECRET", "PASSWORD", "CREDENTIAL", "AUTH")


def access() -> Dict[str, Any]:
    """How to reach this build, and what it needs in order to answer — for a machine.

    Written because of what happened without it. An assistant was asked to send
    something to Scholion, had no Scholion tool in front of it, and — finding no
    way to say «I cannot reach it from here» — asked its user for a «Scholion
    credential», a thing that does not exist and never has. It admitted in the
    same breath that it did not know the name of what it was asking for.

    A product that cannot be asked what it needs will have the answer invented
    for it. So it answers: these are the doors, this is what each one costs, and
    there is no key to any of them. Everything here is derived — the tool count
    from the tool list, the protocol version from the server, the commands from
    the parser — so the answer cannot drift from the build.
    """
    from . import mcp_server as _mcp
    from . import ouroboros_tools as _ot

    tools = [e.name for e in _ot.get_tools()]
    # What the build CAN read, scanned out of its own source — not what happens
    # to be set in this process. The difference matters here more than usual: the
    # question this answers is «what does it want from me», and a list that
    # depends on the asker's shell answers a different one.
    import re as _re2
    from pathlib import Path as _Path
    pkg = _Path(__file__).resolve().parent
    env: set = set()
    for f in sorted(pkg.rglob("*.py")):
        try:
            env |= set(_re2.findall(r"SCHOLION_[A-Z0-9_]+", f.read_text(encoding="utf-8")))
        except OSError:
            continue
    env_read = sorted(env)
    return {
        # The first field, because it is the one that gets invented.
        "auth": {
            "required": False,
            "kinds_accepted": [],
            "note": "Scholion has no account, key, token or credential of any "
                    "kind, and no service to authenticate against: the analysis "
                    "runs on the machine that holds the data. Anything asking "
                    "for a Scholion credential is not Scholion — most often it "
                    "is a host that assumes every tool server is remote.",
        },
        "runs": "locally, on the machine that holds the data",
        "doors": {
            "cli": {"how": "scholion <command>", "commands": len(cli_commands()),
                    "for": "a person, and an agent that has a shell", "agent_surface": True},
            "mcp": {"how": "scholion mcp", "transport": "stdio",
                    "for": "an agent", "agent_surface": True,
                    # The revision a handshake agrees on by default, which is what
                    # a host configured by hand quotes; `protocols` is the full list.
                    "protocol": _mcp.PROTOCOL_VERSION,
                    "protocols": list(_mcp.SUPPORTED_VERSIONS), "tools": len(tools),
                    "note": "a local process spoken to over stdin and stdout; "
                            "no port is opened and no host is contacted"},
            "ouroboros_tools": {"how": "import scholion.ouroboros_tools",
                                "entry": "get_tools() -> list[ToolEntry]",
                                "for": "an agent", "agent_surface": True,
                                "tools": len(tools)},
            # The only door whose owner never had a shell: the skill is
            # installed by a click into a container whose paths nobody has
            # seen. So it carries a face for the person as well as tools for
            # the model, and the model is told about it — «run this command»
            # is advice that cannot be followed from here.
            "ouroboros_hub": {"how": "the `scholion` skill", "entry": "plugin.py",
                              "for": "an agent, with a tab for the person", "agent_surface": True,
                              "installs": "pip package `scholion`",
                              "onboarding": "a Widgets tab that names the data "
                                            "directory and lays it out on request",
                              "human_ui": {"agent_surface": False, "render": "module",
                                           "entry": "widget.js", "backend": "web_companion.py",
                                           "profile": "the same selected profile as the assistant tools"}},
            # The door that needs no plugin mechanism at all: a folder with an
            # entry file in it, which several hosts read from one shared path.
            # Derived rather than described — the size and whether the entry
            # names the tool server are read off the file, because a runtime
            # that can only read this one file learns about every other door
            # from it or not at all.
            "agent_skills": _agent_skills_door(),
            "agent_plugin": _agent_plugin_door(),
            # Named and marked, rather than left out. An agent that finds a
            # local page and no note beside it will try to drive it; a door that
            # is not for you is a fact worth stating, like any other refusal.
            "web": {"how": "scholion serve", "binds": "127.0.0.1",
                    "for": "a person", "agent_surface": False},
        },
        "environment": {
            "reads": env_read,
            "secret_looking": [v for v in env_read
                               if any(w in v.upper() for w in _SECRET_LOOKING)],
            "offline_switch": "SCHOLION_OFFLINE=1",
        },
    }


#: Where the hosts that follow the Agent Skills convention look. One path, read
#: by several runtimes, with no registry and nobody's moderation in between —
#: which is the whole reason it is worth supporting: it costs one line of
#: instructions and reaches every host that honours it.
AGENT_SKILLS_DIR = "~/.agents/skills/scholion/"


def skill_entry_path():
    """The entry a host reads, wherever this build keeps it.

    Three editions of the same file exist and `sync_rules.py` keeps them
    identical; which one is on disk depends on whether this is the source tree,
    the public package or an installed wheel. Asking for whichever is here is the
    difference between a description that is true of this build and one that is
    true of the author's.
    """
    from pathlib import Path as _P
    here = _P(__file__).resolve().parent
    for c in (here / "skill" / "SKILL.md",
              here.parent / "skill" / "SKILL.md",
              here.parent.parent / "share" / "skill" / "SKILL.md"):
        if c.exists():
            return c
    return None


AGENT_PLUGIN_DIR = "agent-plugin/"


def agent_plugin_path():
    """The Agent Plugins package, if this build carries it.

    It travels with the repository and not with the wheel — the folder is what a
    person imports into a client, the way `ouroboros_plugin/` is what goes to the
    hub. A build without it still declares the door: the door is a fact about the
    product, not about which files this particular copy happens to hold.
    """
    from pathlib import Path as _P
    here = _P(__file__).resolve().parent
    for c in (here.parent.parent / "agent-plugin",):
        if (c / "plugin.json").exists():
            return c
    return None


def _agent_plugin_door() -> Dict[str, Any]:
    folder = agent_plugin_path()
    door: Dict[str, Any] = {
        "how": "import the folder " + AGENT_PLUGIN_DIR + " into a client that reads Agent Plugins, "
               "or install it as a Claude plugin",
        "entry": "plugin.json",
        # One folder, two manifests of the same package: the portable format, and
        # the one Claude Code, Cowork and the Claude catalogue read. The skill,
        # the launcher and the server are shared, never copied.
        "format": "Agent Plugins 1.0.0; Claude plugin (.claude-plugin/plugin.json)",
        "for": "an agent",
        "agent_surface": True,
        "carries": ["skills/scholion/SKILL.md", "mcp.json",
                    ".claude-plugin/plugin.json", ".mcp.json"],
        # The half this door exists for. Through the tool interface a model is
        # handed functions and no instruction — the reason `sch_rules` is a tool
        # at all. Here the instruction arrives in the same folder as the
        # functions, and the two cannot be installed apart.
        "instruction_travels_with_the_tools": True,
        "installs": "nothing — the launcher looks for the installed package and, "
                    "not finding it, refuses and names the one command that fixes it",
        "runs": "on the machine that holds the data; a client that cannot start a "
                "local process does not get this door",
    }
    if folder is not None:
        door["files"] = sorted(p.relative_to(folder).as_posix()
                               for p in folder.rglob("*") if p.is_file())
    return door


def _agent_skills_door() -> Dict[str, Any]:
    entry = skill_entry_path()
    door: Dict[str, Any] = {
        "how": "copy the skill folder to " + AGENT_SKILLS_DIR,
        "entry": "SKILL.md",
        "for": "an agent",
        "agent_surface": True,
        "installs": "nothing — the entry tells the host how to install the "
                    "`scholion` package itself when the person agrees",
    }
    if entry is not None:
        text = entry.read_text(encoding="utf-8", errors="replace")
        door["entry_bytes"] = len(text.encode("utf-8"))
        # The property the door exists for. A host without a plugin mechanism
        # reads this file and nothing else, so if the file does not name the
        # tool server, that host never learns the server is there.
        door["names_the_tool_server"] = "scholion mcp" in text
    return door


def check_all_faces() -> Dict[str, List[str]]:
    """Every face of the core, in one answer.

    One call rather than four, because the question an author actually has is
    «what did I forget», and four separate red tests answer it one quarter at a
    time — a run per face, a fix per run. A capability is added to the core and
    then reaches a person through the web, the command line, a model's tool list
    and a model's instruction; the tick is not finished until all four move.
    """
    return {
        "web ↔ CLI": check_parity(),
        "CLI ↔ plugin": check_plugin_parity(),
        "CLI ↔ the model's instruction": check_instruction_parity(),
        "interface ↔ the phrase catalogues": check_i18n_keys(),
    }


def check_parity() -> List[str]:
    """The list of discrepancies. An empty list = parity is upheld."""
    problems: List[str] = []
    routes, cmds = server_routes(), set(cli_commands())
    for r in routes:
        if r in PARITY:
            if PARITY[r] not in cmds:
                problems.append(f"{r} → the map names the command «{PARITY[r]}», "
                                f"and the CLI does not have it")
        elif r not in NO_CLI:
            problems.append(
                f"{r}: the route exists in the web but is not described. Add a CLI command "
                f"and a line to PARITY, or write the reason into NO_CLI — there are no "
                f"silent exceptions")
    for route, cmd in PARITY.items():
        if route not in routes:
            problems.append(f"{route}: the map has it, the server has no such route "
                            f"(renamed or deleted?) → command «{cmd}»")
    for cmd in cmds:
        if cmd not in set(PARITY.values()) and cmd not in CLI_ONLY:
            problems.append(f"command «{cmd}»: bound to no route and not described in CLI_ONLY")
    return problems
