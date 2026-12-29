"""Pharmacogenetics: phenotypes, drug-gene guidance, interactions, prescriptions.

Answers carry their basis (which star alleles were actually read) and their
limits; check_new_prescription is a second opinion, not a verdict.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional
from .. import core
from ..i18n import t as _t
from ..prescribing_basis import _guard_guidance, _guard_gene_role, decision_trace
from ..interaction_basis import matched_rows as _interaction_rows
from ..monitoring_basis import monitoring_for
from ._helpers import (_active_names_by_class, _basis, _basis_note,
                       _brief_num, _match_count, DISCLAIMER)
from .labs import analyze_labs
from .pgx_labels import phenotype_words, model_phenotype_words


def _marker_cards(markers: List[Dict[str, Any]], gene: str) -> List[Dict[str, Any]]:
    """Keep drug cards on the shared reference and literal-reading contract.

    A called diplotype remains a compound result; a tag SNP cannot replace it.
    This projection does not calculate a phenotype or change prescribing rules.
    """
    from ..panel_reference import genome_context
    from ..variant_readings import permits_interpretation
    cards = []
    for marker in markers:
        symbol = marker.get("gene") or gene
        rsid = marker.get("rsid") or ""
        card = {**genome_context(symbol, rsid), **marker, "gene": symbol}
        if rsid and not marker.get("diplotype"):
            reading = marker.get("reading")
            if reading is None and marker.get("copies") is None:
                reading = core.genotype_status(rsid)
            if reading:
                card.update(genotype=reading.get("genotype"), reading=reading,
                            reading_record=reading.get("reading_record"),
                            confidence=reading.get("confidence"), depth=reading.get("depth"))
                from ..genotype_reference import attach_reading_reference
                attach_reading_reference(card, reading)
                if not permits_interpretation(reading):
                    card.update(copies=None, interpretation="", function="")
        cards.append(card)
    return cards


def name_matches(query: str, name: str) -> bool:
    """Whether a typed drug query names this catalogue drug.

    Equal, or one of them standing in the other as WHOLE WORDS: «atorvastatin 20 mg»
    finds «atorvastatin», «clopidogrel» finds «clopidogrel bisulfate». Plain substring
    containment is what this replaced, and in both directions it found the wrong
    drug: «statin» inside «nystatin», the Russian abbreviation for a proton pump
    inhibitor inside the name of a cold remedy, «epa» inside «heparin» — each one a
    guideline, a dose claim or a lab comparison printed for a medicine the person
    never named.
    """
    q = " ".join((query or "").casefold().split())
    n = " ".join((name or "").casefold().split())
    if not q or not n:
        return False
    if q == n:
        return True

    def _inside(a: str, b: str, declined: bool = False) -> bool:
        # A Cyrillic catalogue name may carry a Russian case ending in the QUERY
        # (zinc picolinate is written with «zinc» in the genitive) — up to three
        # letters after a stem of four or more, never a new word in front of it,
        # and never the other way round.
        tail = (r"(?:[а-яё]{1,3})?" if declined and len(a) >= 4 and re.search(r"[а-яё]", a)
                else "")
        return re.search(r"(?<!\w)" + re.escape(a) + tail + r"(?!\w)", b) is not None
    return _inside(n, q, declined=True) or _inside(q, n)


# CPIC's activity-score model, for the genes it scores that way (CYP2C9, DPYD,
# and CYP2D6 once diplotypes are read). A star allele carries an activity value
# — normal 1.0, decreased 0.5, no-function 0.0 — and the two alleles' scores sum
# to a total that maps to a phenotype by a published table. The count-by-function
# model this replaces got CYP2C9 *2/*3 wrong: it read «one no-function allele →
# intermediate», but *2 (0.5) + *3 (0.0) = 0.5, which CPIC calls a POOR
# metaboliser. The activity values are derived from the function label the
# markers already carry (verbatim from the CPIC allele table: no-function 0.0,
# decreased 0.5, normal 1.0); the score→phenotype bands are carried per gene,
# also verbatim (api.cpicpgx.org/v1/diplotype).
_FUNCTION_ACTIVITY = {"normal": 1.0, "increased": 1.0, "decreased": 0.5, "none": 0.0}


def _activity_phenotype(gdef, found):
    """(phenotype, label, score) from an activity score, or None if no band matches.

    Score = 2.0 (two normal alleles) minus the deficit of each detected variant
    copy; a haplotype counts once (found already reflects the per-marker copies,
    so the caller passes the de-duplicated deficit in). Bands are matched min<=s<=max.
    """
    score = 2.0
    seen_hap = {}
    for f in found:
        act = _FUNCTION_ACTIVITY.get(f.get("function"), 1.0)
        deficit_per_copy = 1.0 - act
        hap = f.get("haplotype")
        if hap:
            # one allele however many of its tags were read: the largest copy wins
            prev = seen_hap.get(hap, 0)
            copies = max(f.get("copies", 0), prev)
            score -= (copies - prev) * deficit_per_copy
            seen_hap[hap] = copies
        else:
            score -= f.get("copies", 0) * deficit_per_copy
    score = max(0.0, min(2.0, round(score * 2) / 2))
    for band in gdef.get("activity_bands", []):
        if band["min"] <= score <= band["max"]:
            return band["phenotype"], band.get("label", ""), score
    return None


# A CPIC phenotype string (as PyPGx / PharmCAT print it) to the short code the
# rest of the engine speaks. A called diplotype is the most authoritative reading
# there is — it used copy number and phase, which tag SNPs cannot — so it is
# preferred over the tag-SNP model whenever the profile carries one. Until now
# these calls were written into the profile and never read (the audit's finding
# 35); CYP2D6, which tag SNPs cannot resolve at all, had no phenotype without them.
_PHENO_CODE = {
    "normal metabolizer": "NM", "normal metaboliser": "NM",
    "intermediate metabolizer": "IM", "intermediate metaboliser": "IM",
    "poor metabolizer": "PM", "poor metaboliser": "PM",
    "rapid metabolizer": "RM", "rapid metaboliser": "RM",
    "ultrarapid metabolizer": "UM", "ultrarapid metaboliser": "UM",
    "likely intermediate metabolizer": "IM", "possible intermediate metabolizer": "IM",
    "likely poor metabolizer": "PM",
    # A caller that could not decide says so, and that is not a phenotype. It used
    # to fall through to «reported», which the drug check answered out of
    # `default` — «nothing notable in the markers» about a gene nobody could read.
    "indeterminate": "unknown", "indeterminate metabolizer": "unknown",
    "indeterminate function": "unknown", "n/a": "unknown", "no result": "unknown",
}

# Transporter and sensitivity genes speak their own words. SLCO1B1's CPIC
# phenotypes are about function, and the statin table is keyed by them; without
# this a called «Poor Function» was a phrase nothing understood and a statin was
# answered as if the transporter were normal.
_PHENO_CODE_BY_GENE = {
    "SLCO1B1": {"normal function": "normal_function",
                "decreased function": "intermediate_function",
                "possible decreased function": "intermediate_function",
                "poor function": "low_function"},
}


def _called_code(gene: str, text: str) -> str:
    t = " ".join(str(text or "").strip().lower().split())
    return (_PHENO_CODE_BY_GENE.get(gene, {}).get(t) or _PHENO_CODE.get(t) or "reported")


#: Which star-allele callers this project runs over reads. A diplotype whose
#: source is one of these was computed from the person's own alignments; anything
#: else arrived some other way — most usefully, a laboratory pharmacogenetic
#: report, which is the only route open to somebody who has no BAM.
_FROM_READS = ("pgx_star_alleles.tsv", "pypgx", "pharmcat")


def _from_reads(called: Dict[str, Any]) -> bool:
    src = str(called.get("source") or "").lower()
    return any(k in src for k in _FROM_READS)


def _called_diplotype(gene: str):
    """The PyPGx/PharmCAT star-allele call for a gene, if the profile has one.

    TWO SHAPES, and the second is why this had never fired on real data. The
    profile writes `star_alleles: {method: {...}, genes: {CYP2D6: {...}}}` — the
    calls live under `genes`, beside a block describing how they were made — and
    this function looked only at the top level, where it found `method` and
    `genes` and no gene it recognised. Twenty called diplotypes, produced from a
    BAM with a CNV model and 1KGP phasing, sat in the profile while the engine
    answered from tag SNPs. It is the same finding as the unread TSV, one level
    further in: the fact was computed, written, and the reader looked in the
    wrong place — which is indistinguishable, from outside, from not looking.
    """
    sa = core.pharmacogenomics().get("star_alleles") or {}
    for candidate in ((sa.get("genes") or {}).get(gene), sa.get(gene)):
        if isinstance(candidate, dict) and candidate.get("diplotype") and candidate.get("phenotype"):
            return candidate
    return None


def _copies_at_locus(st: Dict[str, Any], variant: str) -> Optional[int]:
    """Copies of the counted allele, or None when the genotype is not a reading of it.

    Counting the letter in the string answered «zero copies — normal» for three
    genotypes that say nothing of the kind: a strand-ambiguous chip call, a
    multi-allelic site where the person carries the OTHER alternative allele, and
    a call written on the opposite strand («A/A» where the locus is C/T). Each is
    now unread, which the phenotype reports as such, instead of absent.
    """
    from ..variant_readings import permits_interpretation
    if not permits_interpretation(st) or st.get("confidence") == "called_array_ambiguous":
        return None
    g = str(st.get("genotype") or "").replace("|", "").replace("/", "").strip().upper()
    v = str(variant or "").upper()
    if not g or not v:
        return None
    ref = str(st.get("ref") or "").upper()
    if ref:
        # The letters the counted question is about: the reference and this
        # variant. Anything else — another ALT at the site, the other strand —
        # is a genotype of a different question.
        from .panel_gate import copies as _gate_copies
        return _gate_copies(g, v, (ref, v))
    return g.count(v)


def compute_phenotype(gene: str) -> Dict[str, Any]:
    """The patient's phenotype for a gene, WITH the basis it rests on.

    Returns {phenotype, label, found, certainty, basis, basis_note}.

    `certainty` is the part that matters: `determined` when every marker of the
    model was read, `assumed` when only some were, `unknown` when none were. An
    assumed phenotype is still printed — it carries real information — but it is
    labelled as assumed and says what would make it certain. Refusing to answer
    from a partial panel and asserting a phenotype from one are both wrong; the
    honest third option is to answer and mark the answer.
    """
    kb = core.cpic_kb()
    gdef = (kb.get("genes", {}) or {}).get(gene)

    # A real star-allele diplotype (from PyPGx / PharmCAT) outranks the tag-SNP
    # model: it resolved copy number and phase. If one is on file, use it.
    called = _called_diplotype(gene)
    if called:
        code = _called_code(gene, called["phenotype"])
        label = phenotype_words(called["phenotype"])       # CPIC's phrase, in the reader's language
        return {"phenotype": code, "label": label,
                "found": [{"diplotype": called["diplotype"], "source": called.get("source"),
                           "phenotype_text": called["phenotype"]}],
                "certainty": "called", "diplotype": called["diplotype"],
                "basis": {"model": [], "found": [], "missing": [],
                          "source": called.get("source"), "called": True,
                          "from_reads": _from_reads(called)},
                # The sentence follows the provenance instead of asserting it. It
                # used to say «PyPGx/PharmCAT — copy number and phase resolved»
                # about ANY diplotype in the profile, including one typed in from
                # a laboratory report: a claim about the method, made from a
                # default rather than read. Both are good evidence, and they are
                # not the same evidence.
                "basis_note": _t("phenotype.from_called_diplotype"
                                 if _from_reads(called) else "phenotype.from_reported_diplotype",
                                 diplotype=called["diplotype"],
                                 source=called.get("source") or _t("phenotype.source_unnamed"))}

    if gene in core.genome_gaps():
        basis = _basis(gene, gdef, [])
        # Which of them are unread because the file has no row there, as opposed
        # to there being no file: the two need different instructions, and the
        # gene being in the gap list does not say which case this is.
        not_called = [m["rsid"] for m in basis["missing"]
                      if (core.genotype_status(m["rsid"]) or {}).get("confidence") == "assumed_ref"]
        if not_called:
            basis["not_called"] = not_called
        return {"phenotype": "unknown", "label": _t("phenotype.not_covered"),
                "found": core.markers_for_gene(gene), "certainty": "unknown",
                "basis": basis, "basis_note": _basis_note(gene, basis)}
    if not gdef:
        markers = core.markers_for_gene(gene)
        basis = _basis(gene, None, [])
        return {"phenotype": "unknown" if not markers else "reported",
                "label": _t("phenotype.no_model"), "found": markers,
                "certainty": "unknown" if not markers else "assumed",
                "basis": basis, "basis_note": _basis_note(gene, basis)}

    func_counts: Dict[str, int] = {}
    found: List[Dict[str, Any]] = []
    unread: List[str] = []
    hap_copies: Dict[str, int] = {}       # a multi-tag haplotype counts once, see below
    for m in gdef.get("markers", []):
        st = core.genotype_status(m["rsid"])
        if not st or not st.get("genotype"):
            continue
        # `assumed_ref` is not a reading. It means the position has no row in the
        # variant VCF, which is either the reference OR no coverage there, and the
        # two are indistinguishable from the file alone. Counting it as zero
        # variant copies is what made a connected genome produce a LESS cautious
        # answer than no genome at all: the string said "CC", the phenotype came
        # out normal, and a possible carrier read it as permission.
        if st.get("confidence") == "assumed_ref":
            unread.append(m["rsid"])
            continue
        gt = st["genotype"]
        copies = _copies_at_locus(st, m["variant_allele"])
        if copies is None:
            unread.append(m["rsid"])
            continue
        # A haplotype defined by more than one tag is ONE allele, however many of
        # its tags were read. DPYD HapB3 is tagged by rs75017182 and rs56038477,
        # which travel together; adding both would make a single heterozygous
        # carrier count as two decreased-function alleles — an activity score of
        # 1.0 read as 0.0. Nothing in the phenotype rules says so today, which is
        # exactly why it has to be right before one does.
        #
        # Among the tags of one haplotype the LARGEST copy number wins. They
        # should agree; when they do not — imperfect linkage, a missed call, a
        # phasing artefact — the cautious reading is the one that keeps the
        # variant, not the one that drops it.
        hap = m.get("haplotype")
        if hap:
            prev = hap_copies.get(hap, 0)
            if copies > prev:
                func_counts[m["function"]] = func_counts.get(m["function"], 0) + (copies - prev)
                hap_copies[hap] = copies
        else:
            func_counts[m["function"]] = func_counts.get(m["function"], 0) + copies
        found.append({"rsid": m["rsid"], "star": m.get("star", ""), "genotype": gt,
                      "copies": copies, "function": m["function"], "haplotype": hap,
                      "confidence": st.get("confidence"), "depth": st.get("depth"),
                      "reading": st})

    basis = _basis(gene, gdef, found)
    if unread:
        basis["not_called"] = unread
    note = _basis_note(gene, basis)
    if not found:
        return {"phenotype": "unknown", "label": _t("phenotype.no_markers"), "found": [],
                "certainty": "unknown", "basis": basis, "basis_note": note}

    certainty = "determined" if not basis["missing"] else "assumed"
    score = None
    if gdef.get("model") == "activity_score":
        ap = _activity_phenotype(gdef, found)
        if ap is not None:
            phen, label, score = ap
        else:
            phen, label = "NM", _t("phenotype.normal_default")
    else:
        phen, label = "NM", _t("phenotype.normal_default")
        for rule in gdef.get("phenotype_rules", []):
            if rule.get("default") or all(_match_count(func_counts.get(fn, 0), expr)
                                          for fn, expr in rule["when"].items()):
                phen, label = rule["phenotype"], model_phenotype_words(gene, rule["phenotype"], rule.get("label", ""))
                break
    if certainty == "assumed":
        label = _t("phenotype.assumed", label=label)
    result = {"phenotype": phen, "label": label, "found": found,
              "certainty": certainty, "basis": basis, "basis_note": note}
    if score is not None:
        result["activity_score"] = score
    return result


def _guidance_applicability(drug: str, entry: Dict[str, Any],
                            phenotypes: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """A restriction on a held table, not a new prescribing interpretation."""
    table = entry.get("cpic_drug")
    scope = (core._read_knowledge("cpic_guidance_scope.json").get("scopes") or {}).get(table) or {}
    status = "applicable"
    if scope.get("names") and not any(name_matches(drug, n) for n in scope["names"]):
        status = "drug_table_mismatch"
    elif scope.get("names") and any(name_matches(drug, n) for n in entry.get("names", [])
                                   if not any(name_matches(n, exact) for exact in scope["names"])):
        status = "drug_table_mismatch"
    joint = scope.get("joint_phenotypes") or {}
    if joint and phenotypes and all(phenotypes.get(g) == p for g, p in joint.items()):
        status = "joint_phenotype_unheld"
    if status == "applicable" and scope.get("requires_indication"):
        status = "indication_unheld"
    return {"status": status, "table_drug": table, "source": scope.get("source"),
            "genes": sorted(joint) if status == "joint_phenotype_unheld" else []}


def check_drug_gene(drug: str) -> Dict[str, Any]:
    q = (drug or "").strip().lower()
    if not q:
        return {"status": "error", "message": _t("drug.no_name"), "disclaimer": DISCLAIMER()}

    kb = core.cpic_kb()
    match = None
    for entry in kb.get("drugs", []):
        for name in entry.get("names", []):
            if name_matches(q, name):
                match = entry
                break
        if match:
            break

    if not match:
        return _check_drug_online(drug)

    if match.get("no_pgx"):
        # A drug people ask about but with no pharmacogenetic guideline. Saying so
        # plainly is the honest answer — better than a generic online lookup and
        # far better than the MTHFR «recommendation» this used to fabricate
        # (CPIC has no MTHFR drug guideline; ACMG advises against testing it).
        return {"status": "ok", "drug": (match.get("names") or [drug])[0],
                "gene": None, "no_pgx": True, "phenotype": "not_applicable",
                "class": match.get("class"), "recommendation": match.get("note"),
                "note": match.get("note"), "disclaimer": DISCLAIMER()}
    gene = match["gene"]
    ph = compute_phenotype(gene)
    phenotype = ph["phenotype"]
    guidance = match.get("guidance", {})

    # Some drugs are metabolised by more than one gene, and the dose follows the
    # more severe of them. Thiopurines are the case CPIC is explicit about: TPMT
    # AND NUDT15 — a person normal on TPMT but a NUDT15 poor metaboliser is still
    # at high risk, and reporting TPMT alone (as this did) misses it entirely.
    # Keep every reading. The severity selects a candidate table; it does not
    # prove that table applies to a joint phenotype. The independent scope
    # check below refuses the unsupported compound-IM state.
    _SEVERITY = {"PM": 3, "IM": 2, "RM": 2, "UM": 2, "NM": 1}
    from ..panel_reference import gene_reference_context
    co_genes = []
    phenotype_inputs = {gene: ph}
    worst_gene, worst_ph, worst_rank = gene, phenotype, _SEVERITY.get(phenotype, 0)
    # A co-gene that could not be read is not a co-gene that is normal. Its rank
    # used to be zero, so an unread NUDT15 disappeared from the azathioprine
    # answer and a normal TPMT alone produced «standard dose» — the exact case
    # the two-gene rule exists for. It is now named, and it keeps the answer off
    # a reassuring level below.
    unresolved_co: List[str] = []
    for g2 in match.get("also_genes", []):
        ph2 = compute_phenotype(g2)
        phenotype_inputs[g2] = ph2
        co_genes.append({"gene": g2, "phenotype": ph2["phenotype"],
                         "phenotype_label": ph2.get("label", ""),
                         "certainty": ph2.get("certainty"),
                         "reference_context": gene_reference_context(g2, []),
                         "markers_found": _marker_cards(ph2.get("found") or core.markers_for_gene(g2), g2)})
        if ph2["phenotype"] in ("unknown", "reported"):
            unresolved_co.append(g2)
        r2 = _SEVERITY.get(ph2["phenotype"], 0)
        if r2 > worst_rank:
            worst_gene, worst_ph, worst_rank = g2, ph2["phenotype"], r2
    # The guidance is looked up on the WORST phenotype; note which gene drove it.
    driving_gene = worst_gene
    guidance_phenotype = worst_ph
    applicability = _guidance_applicability(drug, match, {
        gene: phenotype, **{g["gene"]: g["phenotype"] for g in co_genes}})
    if applicability["status"] != "applicable":
        guidance = {}

    # A determined phenotype with no entry of its own must not be answered out of
    # `default`. Voriconazole's table has keys for UM, RM, PM and default — but
    # none for IM, NM or unknown, so a carrier of a loss-of-function allele, a
    # normal metaboliser and a person with no data at all were given the same
    # sentence: "no features have been found by the markers". The catalogue's
    # silence about a phenotype was printed as a statement about the patient.
    #
    # `default` keeps its meaning — a rule that applies whatever the phenotype —
    # but only where the phenotype was never determined. Where it WAS determined
    # and the catalogue has nothing to say, that is what the answer says, and the
    # gap is machine-readable in `guidance_gap` rather than only in the prose.
    explicit = guidance.get(guidance_phenotype)
    gap = False
    flag: Dict[str, Any]
    if applicability["status"] != "applicable":
        gap = True
        reason = _t("drug.guidance." + applicability["status"],
                    table=applicability["table_drug"], genes=", ".join(applicability["genes"]))
        flag = {"level": "unknown", "note": reason, "gap_reason": reason}
    elif explicit:
        flag = explicit
    elif not guidance:
        gap = True
        flag = {"level": "unknown", "note": _t("drug.no_guidance_for_phenotype",
                phenotype=guidance_phenotype, gene=driving_gene)}
    elif guidance_phenotype in ("unknown", "reported"):
        gap = True
        flag = guidance.get("default") or {
            "level": "unknown", "note": _t("drug.no_guidance_for_phenotype",
                phenotype=guidance_phenotype, gene=driving_gene)}
    else:
        gap = True
        # The generic sentence says THAT there is no row. Where somebody has
        # written down WHY there is none — the CPIC line not yet imported
        # verbatim, or a drug whose guideline is an algorithm and not a phrase
        # per phenotype — that sentence is the answer, and it was being thrown
        # away: `guidance_gaps` was known to the language resolver and read by no
        # renderer at all.
        note = _t("drug.no_guidance_for_phenotype",
                  phenotype=guidance_phenotype, gene=driving_gene)
        why = _guidance_gap_reason(match, guidance_phenotype)
        if why:
            note += " " + why
        flag = {"level": "unknown", "note": note, "gap_reason": why or None}

    selected = explicit or (guidance.get("default") if guidance_phenotype in ("unknown", "reported") else None)
    if applicability["status"] == "applicable" and selected:
        flag = _guard_guidance(flag)
        gap = gap or flag["interpretation_withheld"]
    role = _guard_gene_role(match)

    # An undetermined phenotype cannot yield a reassuring level, whatever the
    # catalogue's `default` says. Five drugs had `default.level = "low"`, so a
    # person with no genotype at all was told the drug was fine on this gene —
    # azathioprine among them.
    #
    # The text is led, not replaced. A `default` note is often good advice
    # ("assess the TPMT status before prescribing") and worth keeping — but some
    # of them are claims about the patient: voriconazole's reads "no features
    # have been found by the markers", which, said to a person whose markers were
    # never read, is the same defect one layer down. Lifting the level and
    # leaving that sentence would have been the mirror of what this change is
    # for. So the answer opens by saying the phenotype was not determined, and
    # whatever the catalogue advises follows that.
    if phenotype == "reported":
        # A phenotype arrived that the guidance table has no word for — a
        # laboratory's own phrase, or a gene with no model here. «Default» is not
        # an answer about it; the level is lifted and the phrase is quoted.
        lead = _t("drug.phenotype_unmapped", gene=gene, label=ph.get("label") or "—")
        flag = {**flag,
                "level": "unknown" if flag.get("level") in ("low", None) else flag["level"],
                "note": " ".join(x for x in (lead, flag.get("note") or "") if x)}
    if phenotype == "unknown":
        # "Not determined" alone is a dead end. What follows it is the basis: how
        # many markers of the model were read, which were not, and whether the
        # gap is closable from the person's own data or needs a laboratory. A
        # reader can act on that; they cannot act on the absence of a word.
        lead = _t("drug.phenotype_not_determined", gene=gene)
        parts = [lead, ph.get("basis_note") or "", flag.get("note") or ""]
        flag = {**flag,
                "level": "unknown" if flag.get("level") in ("low", None) else flag["level"],
                "note": " ".join(x for x in parts if x)}
    elif ph.get("certainty") == "assumed":
        # An assumed phenotype keeps its recommendation — the information is real
        # — and carries what would make it certain, in the same sentence.
        flag = {**flag, "note": " ".join(x for x in (flag.get("note") or "",
                                                     ph.get("basis_note") or "") if x)}
    if unresolved_co:
        lead = _t("drug.co_gene_not_determined", genes=", ".join(unresolved_co))
        flag = {**flag,
                "level": "unknown" if flag.get("level") in ("low", None) else flag["level"],
                "note": " ".join(x for x in (lead, flag.get("note") or "") if x)}
    return {
        "status": "ok",
        "drug": drug,
        "gene": gene,
        "reference_context": gene_reference_context(gene, []),
        "unresolved_genes": ([gene] if phenotype in ("unknown", "reported") else []) + unresolved_co,
        "drug_class": match.get("class", ""),
        "why": (role["text"] if applicability["status"] == "applicable"
                else _t("drug.guidance.context")),
        "why_basis": role["basis"],
        "phenotype": phenotype,
        "phenotype_label": ph.get("label", ""),
        "certainty": ph.get("certainty"),
        "basis": ph.get("basis"),
        "level": flag["level"],
        "guidance_gap": gap,
        "guidance_gap_reason": flag.get("gap_reason"),
        "guidance_applicability": applicability,
        "decision_trace": decision_trace(driving_gene, guidance_phenotype,
            guidance_phenotype if explicit else "default" if selected else None,
            applicability["status"], phenotype_inputs),
        "conclusion_basis": flag.get("conclusion_basis"),
        "interpretation_withheld": flag.get("interpretation_withheld", False),
        "source": flag.get("source"), "mechanism": flag.get("mechanism"),
        "cpic_basis": flag.get("cpic_basis"),
        "co_genes": co_genes,
        "driving_gene": driving_gene if co_genes and applicability["status"] == "applicable" else None,
        # CPIC's OWN wording for this phenotype, when the catalogue carries it.
        # Kept separate from `recommendation` on purpose: that one is this
        # project's plain-language line for the patient, in their language, and
        # presenting a paraphrase as the guideline's words is the exact defect
        # the audit found. Both are shown, each labelled as what it is.
        "cpic": flag.get("cpic") if explicit else None,
        "recommendation": flag["note"],
        "markers_found": _marker_cards(ph.get("found") or core.markers_for_gene(gene), gene),
        "clinvar": clinvar_for_drug(drug, {"genes": [{"gene": gene}]}),
        "disclaimer": DISCLAIMER(),
    }


def _guidance_gap_reason(entry: Dict[str, Any], phenotype: str) -> str:
    """Why THIS drug has no guideline row for THIS phenotype, if somebody said so.

    `__all__` is the whole-drug case: warfarin's guideline is a dosing algorithm
    over three genes and clinical factors, so no phenotype has a phrase and the
    reason is the same for every one of them.
    """
    gaps = (entry or {}).get("guidance_gaps") or {}
    if not isinstance(gaps, dict):
        return ""
    slot = gaps.get(phenotype) or gaps.get("__all__") or {}
    raw = slot.get("guidance_gap_reason") if isinstance(slot, dict) else slot
    if isinstance(raw, dict):            # unresolved catalogue, both languages
        raw = raw.get("ru") or raw.get("en") or ""
    return str(raw or "")


def _guidance_for(drug: str, gene: str) -> Dict[str, Any]:
    """The recommendation table for the PAIR (drug, gene), or nothing.

    Matching on the gene alone is what let a proton pump inhibitor be answered
    out of the clopidogrel table. There is no safe fallback here: a table for
    another drug on the same gene is not an approximation, it can be the
    opposite advice. An empty result is handled by the caller as "no specific
    recommendation", which is true.
    """
    q = (drug or "").strip().lower()
    if not q:
        return {}
    for d in core.cpic_kb().get("drugs", []):
        if d.get("gene") != gene:
            continue
        for name in d.get("names", []):
            if name_matches(q, name):
                if _guidance_applicability(q, d)["status"] != "applicable":
                    return {}
                return d.get("guidance", {}) or {}
    return {}


def cpic_snapshot() -> str:
    """When this build's copy of the pharmacogenetic guidelines was refreshed.

    «No pharmacogenetics for this drug» is a statement about a SNAPSHOT, and
    without its date the reader cannot tell «the science has nothing» from «we
    are behind». Both are honest answers; they are not the same answer, and they
    lead somewhere different.
    """
    try:
        from . import sources as _sources
        return str((_sources.provenance().get("pgx") or {}).get("updated") or "")
    except Exception as exc:                                         # noqa: BLE001
        # An empty string here is what a provenance WITHOUT a date returns,
        # and the report prints «—» for it. A provenance that could not be
        # read is a different fact and is printed as one, in the same slot.
        return _t("pgx.snapshot_unreadable", reason=type(exc).__name__)


def _check_drug_online(drug: str) -> Dict[str, Any]:
    """Fallback when the drug is not in the local base: the international RxNorm/RxClass bases are searched."""
    from .. import drugsource
    info = drugsource.resolve_drug(drug)
    if not info:
        # Two different silences wore one sentence. «We could not look» and «we
        # looked and there is no such drug» send a reader to different places —
        # one to their network, the other to the spelling on the box — and the
        # combined text sent them to neither.
        from .. import net
        if net.offline():
            return {"status": "not_checked", "drug": drug, "disclaimer": DISCLAIMER(),
                    "reason": "offline",
                    "message": _t("drug.not_checked_offline", drug=drug)}
        if drugsource.why_unresolved(drug) == "unreachable":  # online, but no answer
            return {"status": "not_checked", "drug": drug, "disclaimer": DISCLAIMER(),
                    "reason": "unreachable", "message": _t("drug.not_checked_unreachable", drug=drug)}
        return {"status": "not_found", "drug": drug, "disclaimer": DISCLAIMER(),
                "reason": "unknown_name",
                "message": _t("drug.not_found", drug=drug)}
    cls = info.get("internal_class")
    atc_names = ", ".join(a.get("name", "") for a in info.get("atc", []) if a.get("name"))
    disp = info.get("name") or drug
    ing = info.get("ingredient")
    if ing and ing.lower() not in disp.lower():
        disp = f"{disp} ({ing})"
    gene_hint = drugsource.class_gene(cls)
    if gene_hint:
        gene, why = gene_hint
        ph = compute_phenotype(gene)
        phenotype = ph["phenotype"]
        # The recommendation table belongs to the pair (drug, gene), never to the
        # gene alone. Taking the first record with a matching gene handed a proton
        # pump inhibitor the clopidogrel table — the first CYP2C19 entry in the
        # catalogue — and that table is not merely somebody else's, it is
        # pharmacologically inverted: for a PPI a reduced CYP2C19 function means
        # MORE exposure, not an insufficient effect. The screen said "consider a
        # platelet function test" about omeprazole.
        #
        # If this drug has no table of its own, no table is used. A generic
        # gene-level caution is honest; a specific recommendation borrowed from a
        # different drug is not.
        guidance = _guidance_for(drug, gene)
        # A normal reading is not an applicable prescribing table. Retain the
        # phenotype, but do not make catalogue absence into clinical reassurance.
        flag = guidance.get(phenotype) or {
            "level": "unknown",
            "note": _t("drug.no_guidance_for_phenotype", phenotype=phenotype, gene=gene)}
        if phenotype in guidance:
            flag = _guard_guidance(flag)
        role = _guard_gene_role({})
        return {"status": "ok", "drug": disp, "gene": gene,
                "drug_class": atc_names or (cls or ""), "why": role["text"], "why_basis": role["basis"],
                "phenotype": phenotype, "phenotype_label": ph.get("label", ""),
                "level": flag["level"], "recommendation": flag["note"],
                "guidance_gap": phenotype not in guidance or flag.get("interpretation_withheld", False),
                "guidance_gap_reason": flag.get("gap_reason") or (flag["note"] if phenotype not in guidance else None),
                "conclusion_basis": flag.get("conclusion_basis"),
                "interpretation_withheld": flag.get("interpretation_withheld", False),
                "source": flag.get("source"), "mechanism": flag.get("mechanism"),
                "cpic": flag.get("cpic"), "cpic_basis": flag.get("cpic_basis"),
                "markers_found": _marker_cards(ph.get("found") or core.markers_for_gene(gene), gene),
                "resolved_by": "rxnorm", "reference": info.get("url"),
                "disclaimer": DISCLAIMER()}
    # Found online, and no pharmacogene is known for its class. That is an
    # answer about OUR SNAPSHOT of the guidelines, and it was delivered as
    # «discuss it with the doctor» — which leaves the reader unable to tell
    # whether the literature has nothing or whether we simply have not got to it.
    # A clinician said so in as many words after asking about ursodiol.
    return {"status": "found_online", "drug": disp,
            "no_pair_reason": "absent_from_cpic_snapshot",
            "cpic_snapshot": cpic_snapshot(),
            "drug_class": atc_names or (cls or _t("drug.class_unknown")),
            "internal_class": cls, "reference": info.get("url"), "disclaimer": DISCLAIMER(),
            "message": _t("drug.online_headline", drug=disp,
                          class_note=_t("drug.online_class_note", classes=atc_names) if atc_names else "",
                          tail=_t("drug.online_check_interactions") if cls
                               else _t("drug.online_ask_doctor"))
                       + "\n\n" + _t("drug.no_pair_in_snapshot",
                                     date=cpic_snapshot() or "—")}


def _classes_for(drug: str) -> List[str]:
    """Classes of a drug: first the local dictionary, then the international base (RxClass ATC)."""
    local = core.classify_drug(drug)
    if local:
        return local
    from .. import drugsource
    info = drugsource.resolve_drug(drug)
    cls = info.get("internal_class") if info else None
    return [cls] if cls else []


_SEV_ORDER = {"high": 0, "moderate": 1, "low": 2}


def check_interactions(drug: str) -> Dict[str, Any]:
    """Interactions of a NEW drug with the patient's current prescriptions (by class).
    The class is taken from the local dictionary, and failing that — from the international RxClass base."""
    new_classes = _classes_for(drug)
    active = core.active_med_classes()
    if not new_classes:
        # telling apart: the drug was not found at all vs found online, but its class has no interaction rules
        from .. import drugsource
        info = drugsource.resolve_drug(drug)
        if info:
            atc = ", ".join(a.get("name", "") for a in info.get("atc", []) if a.get("name"))
            return {"status": "no_rules", "drug": info.get("name", drug), "new_classes": [],
                    "interactions": [], "atc": atc,
                    "message": _t("interactions.no_rules", atc=atc or _t("common.na"))}
        why = "unreachable" if drugsource.why_unresolved(drug) == "unreachable" else "unknown_name"
        return {"status": "unknown_class", "drug": drug, "new_classes": [], "interactions": [],
                "reason": why, "message": _t("interactions.not_checked_unreachable"
                                             if why == "unreachable" else "interactions.unknown_drug")}
    hits = []
    names_by_class = _active_names_by_class()
    for rule in core.drug_interactions().get("interactions", []):
        a, b = rule.get("a"), rule.get("b")
        pair = None
        if a in new_classes and b in active:
            pair = b
        elif b in new_classes and a in active:
            pair = a
        if pair:
            hits.extend(_interaction_rows(rule, drug, new_classes, pair,
                        names_by_class.get(pair, []), core.med_classes().get("classes", {}), name_matches))
    hits.sort(key=lambda r: _SEV_ORDER.get(r.get("severity"), 3))
    # `baseline` says WHAT the new drug was compared against. Without it an empty
    # `interactions` list is ambiguous, and the ambiguity falls on the most common
    # state there is: a fresh install before the first `add-med`, where the answer
    # "no interactions found with your current prescriptions" was byte-identical
    # to the answer given to a person on five drugs. Nothing was checked; the
    # sentence claimed it was.
    # …and `unclassified` says what the comparison could NOT see. `empty` covers only
    # the extreme: a profile with no prescriptions at all. A list of two, one of them
    # a name the dictionary does not recognise, gave `empty: False` and the flat
    # sentence "no explicit interactions with the current prescriptions were found" —
    # a negative statement resting on half the list, with the unread half never
    # named. Naming it costs one line and turns a claim into an instruction.
    unrecognised = [m.get("name", "") for m in core.active_medications()
                    if not core.medication_classes(m)]
    # …and `excluded` says what was deliberately NOT compared. An entry the
    # physician has stopped must not produce a warning — and its disappearance
    # must not be silent either, because a red line that stops being printed and a
    # red line nobody computed look identical, and only one of them is good news.
    excluded = [{"name": m.get("name", ""), "status": m.get("status") or ""}
                for m in core.inactive_medications()]
    # An entry written before the status field existed counts as current. That is
    # the safe direction and it is still an assumption, so it is named.
    no_status = [m.get("name", "") for m in core.medications_without_status()]
    return {"status": "ok", "drug": drug, "new_classes": new_classes,
            "interactions": hits, "count": len(hits),
            "baseline": {"classes": sorted(active), "count": len(active),
                         "empty": not active, "unclassified": unrecognised,
                         "excluded": excluded, "status_not_recorded": no_status}}


def _assess_gene(gene: str) -> Dict[str, Any]:
    """Assessment of a gene by the PATIENT'S DATA: a phenotype (if the gene is modelled and covered)
    or raw variants from the full genome base. Works from the full VCF, not from a fixed list."""
    from .. import genome
    kb = core.cpic_kb()
    modelled = gene in kb.get("genes", {})
    covered = gene not in core.genome_gaps()
    if modelled and covered:
        ph = compute_phenotype(gene)
        return {"gene": gene, "computable": True, "phenotype": ph["phenotype"],
                "label": ph.get("label", ""), "markers": ph.get("found", [])}
    markers = core.markers_for_gene(gene)
    ready = genome.available()["ready"]
    for rs, l in genome.loci().get("loci", {}).items():   # the gene loci are taken from the full VCF
        if l.get("gene", "").upper() == gene.upper():
            gt = core.genotype_at(rs)
            if gt and not any(m.get("rsid") == rs for m in markers):
                markers.append({"rsid": rs, "genotype": gt, "interpretation": ""})
    # ── a gene a VCF does not answer, however complete the VCF is ────────────
    # `track2_targets[gene].needs_full_diplotype` has said since the catalogue was
    # written that CYP2D6 takes copy number and phase and that «a single SNP is not
    # enough». Nothing read it. So the answer for the gene that decides codeine,
    # tramadol, tamoxifen and the tricyclics was a bare tag-SNP genotype beside the
    # word «important», and the promise that a full genome would bring the rest —
    # which for THIS gene is not true. A fact computed, written down and read by
    # nobody is indistinguishable, from outside, from a fact nobody established.
    target = (kb.get("track2_targets") or {}).get(gene) or {}
    if target.get("needs_full_diplotype"):
        # `cpic_kb()` already resolved the curated note to the reader's language.
        note = target.get("note") or _t("gene.needs_diplotype")
        return {"gene": gene, "computable": False,
                "phenotype": "needs_diplotype",
                "needs_full_diplotype": True,
                "label": note,
                # The tag SNPs stay visible — they are real readings — but under a
                # name that says what they are, so that «rs3892097 A/A» beside a
                # drug cannot be read as the diplotype it is not.
                "tag_markers": markers, "markers": [],
                "closes": _t("gene.diplotype_closes")}
    note = _t("gene.covered_by_vcf" if ready else "gene.vcf_pending")
    return {"gene": gene, "computable": False,
            "phenotype": "reported" if markers else "pending",
            "label": note, "markers": markers}


def _gene_coverage(gene: str) -> Dict[str, Any]:
    """The coverage state of one gene, or an honest nothing.

    Imported inside the call: the genomics layer reaches back into this module
    for pharmacogenetic facts, and a module-level import of one from the other
    would close the circle.
    """
    try:
        from .genomics import gene_coverage
        return gene_coverage(gene)
    except Exception:                                                # noqa: BLE001
        # A coverage layer that fails is «not measured», and it says so. Silence
        # here would be indistinguishable from a gene read end to end.
        return {"gene": (gene or "").upper(), "measured": False, "state": "not_measured"}


def _genome_for_drug(drug: str, info: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """Genes important for the drug (the local base + CPIC by rxcui for ANY drug),
    assessed against the patient's genome."""
    from .. import genome, drugsource
    from ..panel_reference import gene_reference_context
    genes: Dict[str, Dict[str, Any]] = {}
    q = (drug or "").lower()
    for entry in core.cpic_kb().get("drugs", []):
        if any(name_matches(q, n) for n in entry.get("names", [])):
            # The level is a VALUE the code compares — format.py and the web page both
            # test it against this exact word to tell the project's own base from CPIC.
            genes.setdefault(entry["gene"], {"level": "куратор", "actionable": True})
            # The second gene of a two-gene drug (NUDT15 beside TPMT) belongs in the
            # prescription check as much as the first; it used to be left out here.
            for g2 in entry.get("also_genes", []):
                genes.setdefault(g2, {"level": "куратор", "actionable": True})
    # Whether the international database was actually reached. An empty answer and
    # an unreachable source are different facts, and only the first of them
    # licenses «this drug has no meaningful pharmacogenetics» downstream.
    cpic = drugsource.cpic_lookup(info["rxcui"]) if (info and info.get("rxcui")) \
        else {"genes": [], "asked": False, "reason": "not_identified"}
    for g in cpic["genes"]:
        if g["actionable"]:          # only the clinically significant ones (CPIC A/B); level D is noise
            genes.setdefault(g["gene"], {"level": g["level"], "actionable": True})
    assessed = []
    for gene, meta in genes.items():
        a = _assess_gene(gene)
        a["cpic_level"], a["actionable"] = meta["level"], meta["actionable"]
        # A negative finding is limited to what was read. Without an alignment,
        # coverage is not measured and must not imply prescribing is safe.
        a["coverage"] = _gene_coverage(gene)
        a["reference_context"] = gene_reference_context(gene, [])
        assessed.append(a)
    assessed.sort(key=lambda a: (not a.get("actionable"), not a.get("computable")))
    return {"genes": assessed, "genome_ready": genome.available()["ready"],
            "has_pgx": bool(assessed),
            # The date of the copy travels with the emptiness. «Science holds
            # nothing about this pair» and «our copy is a release behind» are
            # different facts that send a reader somewhere different, and only
            # the date tells them apart. The other drug path learned this in
            # 0.4.11; this one — the one a prescription check runs — did not.
            "cpic": {"asked": cpic.get("asked", False), "reason": cpic.get("reason"),
                     "snapshot": cpic_snapshot()}}


def _labs_for_drug(classes: List[str]) -> Dict[str, Any]:
    """Catalogue-selected observations and independently supported proposed uses."""
    return monitoring_for(classes, core.drug_lab_monitoring().get("classes", {}),
                          analyze_labs()["markers"], core.marker_name)


def _rsids_for_genes(gene_names) -> Dict[str, str]:
    """rsID → gene for the given genes (from the CPIC model and the loci.json catalogue)."""
    from .. import genome
    want = {g.upper() for g in gene_names if g}
    out: Dict[str, str] = {}
    for gname, gdef in core.cpic_kb().get("genes", {}).items():
        if gname.upper() in want:
            for m in gdef.get("markers", []):
                if m.get("rsid"):
                    out[m["rsid"]] = gname
    for rs, l in genome.loci().get("loci", {}).items():
        if (l.get("gene", "") or "").upper() in want:
            out.setdefault(rs, l.get("gene"))
    return out


def clinvar_for_drug(drug: str, genome_sec: Dict[str, Any], info=None) -> Dict[str, Any]:
    """Find the patient's ClinVar findings that relate to the drug: by the rsIDs of the drug's genes
    (drug_response/risk/pathogenic) and by a mention of the drug name in the description of a finding.
    Refreshed by the monthly ClinVar check (update_check.sh)."""
    from .. import genome as gm
    try:
        cv = gm.clinvar_hits(limit=None)
    except Exception:  # noqa
        return {"available": False, "hits": []}
    if cv.get("status") != "ok":
        return {"available": False, "status": cv.get("status"), "hits": []}
    gene_names = [g.get("gene") for g in (genome_sec or {}).get("genes", [])]
    rs2gene = _rsids_for_genes(gene_names)
    toks = set()
    for s in (drug or "", (info or {}).get("name") or "", (info or {}).get("ingredient") or ""):
        for t in str(s).lower().replace("/", " ").replace(",", " ").split():
            if len(t) >= 4:
                toks.add(t)
    out, seen = [], set()
    for h in cv.get("hits", []):
        rsid = h.get("rsid", "")
        clndn = (h.get("clndn", "") or "").lower()
        by_gene = rsid in rs2gene
        by_drug = any(t in clndn for t in toks)
        if not (by_gene or by_drug):
            continue
        tier = h.get("tier")
        if by_gene and not by_drug and tier not in ("drug", "risk", "pathogenic"):
            continue
        key = tuple(h.get(k) for k in ("rsid", "chrom", "pos", "ref", "alt"))
        if key in seen:
            continue
        seen.add(key)
        # Preserve the complete finding contract, including reading and reference
        # frames. This projection adds drug context without dropping evidence.
        out.append({**h, "gene": rs2gene.get(rsid) or h.get("gene"), "by_drug": by_drug})
    order = {"drug": 0, "pathogenic": 1, "risk": 2, "protective": 3}
    out.sort(key=lambda x: order.get(x["tier"], 5))
    return {"available": True, "count": len(out), "hits": out}


def _dose_context(drug: str, info: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Dose and critical-claim context of a drug from knowledge/dose_evidence.json.

    The point of the layer: not "drug X worsens Y", but the dose, the effect size with a reference,
    the difference between formulations — and the comparison with the patient's CONCRETE numbers
    (labs.json and, for lifestyle metrics, wearable_trends.json). The search goes by the Russian
    spelling and by the RxNorm ingredient — otherwise two spellings of one drug find different entries.
    """
    # Lazy on purpose: lifestyle imports pgx at the top (second_opinion needs
    # check_drug_gene), so pgx reaching back for one renderer must not be a
    # top-level import -- that would close the circle.
    from .lifestyle import _brief_life
    names = {(drug or "").strip().lower()}
    if info:
        for k in ("name", "ingredient"):
            if info.get(k):
                names.add(str(info[k]).strip().lower())
    ent = (core.dose_evidence().get("entries") or {})
    hit = None
    for key, spec in ent.items():
        pats = [key] + list(spec.get("match") or [])
        if any(p and name_matches(n, p) for n in names for p in pats):
            hit = spec
            break
    if not hit:
        return {"matched": False}
    by = {m["key"]: m for m in analyze_labs()["markers"]}
    items = []
    for it in hit.get("critical") or []:
        pts = []
        for key in it.get("compare_marker") or []:
            m = by.get(key)
            if m:
                pts.append({"name": m["name"], "value": m["value"], "unit": m.get("unit", ""),
                            "date": m.get('date'), "source": f"labs.json:{key}",
                            "ref_low": m.get("ref_low"), "ref_high": m.get("ref_high"),
                            "flag": m.get("flag"), "measured": True})
                continue
            lv = _brief_life(key)          # a wearable-device metric, not a lab test
            if lv.get("value") and lv.get("value") != "—":
                # the human-readable name and the units come from the public metrics reference
                meta = (core.wearable_metrics().get("metrics") or {}).get(key) or {}
                unit = meta.get("unit", "")
                if any(ch.isdigit() for ch in unit):   # "0–100" is a scale, not a unit
                    unit = ""
                pts.append({"name": meta.get("label") or key,
                            "date": lv.get('date'), "source": f"wearable_trends.json:{key}",
                            "value": _brief_num(lv.get("value")), "unit": unit,
                            "flag": None, "measured": True})
            else:
                pts.append({"name": key, "measured": False})
        items.append({**{k: it.get(k) for k in
                         ("claim", "dose_dependent", "effect_size", "low_dose_note", "source")},
                      "patient": pts})
    from ..clinical_claims import guard_dose_context
    return guard_dose_context(hit, {"matched": True,
            "nutritional_dose": hit.get("nutritional_dose"),
            "pharmacologic_dose": hit.get("pharmacologic_dose"),
            "items": items, "forms": hit.get("forms"),
            "verdict_rule": hit.get("verdict_rule"),
            "alternatives": hit.get("alternatives") or [],
            "note": hit.get("note")})


def _own_safety_flags(drug: str, disp: Optional[str] = None) -> List[Dict[str, Any]]:
    """Red flags recorded against THIS drug in the owner's own prescription file.

    A flag lives in `medications.json` → `medications[].safety_flags[]` and states a
    fact about this patient that makes the drug a question rather than a routine:
    a documented diagnosis, a documented event, an interaction with their own history.
    It is curated by hand — the engine never invents one — and it is deliberately
    kept OUT of the shared knowledge base, because the fact is personal.

    Why this exists at all: a flag written into the profile and rendered nowhere is
    the defect this project keeps finding in itself — honest prose beside a green
    machine-readable field. `check_new_prescription` therefore lifts `overall` to
    `high` on a `red_flag`, and the renderer prints it before anything else.

    This one path deliberately reads the WHOLE file rather than the current
    prescriptions. A flag is a documented event — a reaction, an intolerance, a
    complication — and an event does not stop having happened when the drug is
    stopped. Filtering it by status would delete the reason the drug was stopped
    at the very moment somebody is offered it again.
    """
    # Unguarded on purpose. An unreadable prescription file answered `[]`, which
    # is «no red flag on this drug» — the one negative this function must never
    # make up. The same file is read unguarded by `check_interactions` a few lines
    # earlier, so a failure here is the same loud failure, not a new one.
    meds = (core.medications_json() or {}).get("medications") or []
    q = {core._norm_drug(x) for x in (drug, disp) if x}
    qt = {t for s in q for t in s.split()}
    out = []
    for med in meds:
        flags = med.get("safety_flags") or []
        if not flags:
            continue
        nm = core._norm_drug(med.get("name", ""))
        nt = set(nm.split())
        # A match on any whole token: «атенолол» finds «Атенолол 50 мг», and a query
        # written as the brand or with the dose still lands on the same entry.
        if not (nt & qt):
            continue
        for f in flags:
            out.append(dict(f, medication=med.get("name")))
    return out


def check_new_prescription(drug: str) -> Dict[str, Any]:
    """SECOND OPINION on a prescription — PERSONAL, relative to the patient's data:
    🧬 their genome (the genes important for the drug per CPIC + their genotypes),
    🧪 their labs (which to monitor and what is already out of range),
    🔗 their current prescriptions (interactions). Works for any drug."""
    drug = (drug or "").strip()
    if not drug:
        return {"status": "error", "message": _t("drug.no_name"), "disclaimer": DISCLAIMER()}
    from .. import drugsource
    pgx = check_drug_gene(drug)
    info = drugsource.resolve_drug(drug)
    classes = _classes_for(drug)
    genome_sec = _genome_for_drug(drug, info)
    labs_sec = _labs_for_drug(classes)
    inter = check_interactions(drug)
    clinvar_sec = clinvar_for_drug(drug, genome_sec, info)

    atc = ", ".join(a.get("name", "") for a in (info.get("atc") if info else []) if a.get("name"))
    labels = core.med_classes().get("classes", {})
    class_display = (", ".join(labels.get(c, {}).get("label", c) for c in classes) if classes
                     else atc or pgx.get("drug_class") or _t("prescription.class_undefined"))
    disp = (info.get("name") if info else None) or (
        pgx.get("drug") if pgx.get("status") in ("ok", "found_online") else drug)
    ing = info.get("ingredient") if info else None
    if ing and disp and ing.lower() not in disp.lower():
        disp = f"{disp} ({ing})"

    # The verdict, and what could not be determined for it.
    #
    # This used to read `if pgx.get("level") in ("high", "moderate")`, so an
    # `unknown` pharmacogenetic status contributed nothing and the answer came
    # out green. That one condition was the common denominator of five of the six
    # clinical failures found in the audit: the strongest of them was that
    # CONNECTING A GENOME made the answer less cautious than having none, because
    # an unread position turns "no data" into a confident phenotype downstream.
    #
    # An undetermined input now lifts the verdict off `low`, and — separately —
    # it is named. Both halves matter. Escalating without naming leaves the
    # reader guessing which of several inputs is missing; naming without
    # escalating is exactly the defect this project keeps finding in itself:
    # honest prose beside a green machine-readable field.
    concerns, unresolved = [], []
    if pgx.get("status") == "ok":
        # A graded concern and an unresolved input are not alternatives. Clopidogrel
        # with no genotype at all returns `moderate` from its catalogue default —
        # a real recommendation — and the phenotype is still unknown. Treating the
        # two as one branch meant the answer raised the verdict for the right
        # reason and then said nothing about the missing genotype, which is the
        # very thing the reader could act on.
        if pgx.get("level") in ("high", "moderate"):
            concerns.append(pgx["level"])
        if (pgx.get("level") == "unknown" or pgx.get("phenotype") in ("unknown", "reported")
                or pgx.get("certainty") == "assumed"):
            # The detail names what is missing and what would close it, not just
            # that something is. A verdict raised without an instruction is only
            # half an answer.
            basis = pgx.get("basis") or {}
            miss = ", ".join(f"{m['rsid']}{(' (' + m['star'] + ')') if m.get('star') else ''}"
                             for m in basis.get("missing", []))
            unresolved.append({"what": "pharmacogenetics", "gene": pgx.get("gene"),
                               "missing": [m["rsid"] for m in basis.get("missing", [])],
                               "closable": any(m.get("obtainable")
                                               for m in basis.get("missing", [])),
                               "detail": pgx.get("guidance_gap_reason") or (
                                   _t("unresolved.pgx", names=miss) if miss else (pgx.get("phenotype_label") or ""))})
        for g2 in pgx.get("unresolved_genes") or []:
            if g2 != pgx.get("gene"):
                unresolved.append({"what": "pharmacogenetics", "gene": g2, "missing": [],
                                   "closable": False,
                                   "detail": _t("drug.co_gene_not_determined", genes=g2)})
    # Every gene CPIC links to this drug, not only the one the local table names.
    # A celecoxib asked about by a CYP2C9 poor metaboliser came out «low»: the
    # genotype was read, printed in the genome section, and never reached the
    # verdict. A non-normal phenotype with no row here, and an actionable gene
    # that could not be read (HLA pending), are both unresolved — named, and off
    # green.
    _normal = ("NM", "normal_function", "normal_sensitivity")
    for g in genome_sec.get("genes") or []:
        if not g.get("actionable") or g.get("gene") == pgx.get("gene"):
            continue
        if any(u.get("gene") == g.get("gene") for u in unresolved):
            continue
        ph = g.get("phenotype")
        if g.get("computable") and ph not in _normal and ph not in ("unknown", "reported"):
            unresolved.append({"what": "pharmacogenetics", "gene": g["gene"], "missing": [],
                               "closable": False,
                               "detail": _t("drug.no_guidance_for_phenotype",
                                            phenotype=ph, gene=g["gene"])})
        elif not g.get("computable") or ph in ("unknown", "reported"):
            unresolved.append({"what": "pharmacogenetics", "gene": g["gene"], "missing": [],
                               "closable": False,
                               "detail": _t("drug.co_gene_not_determined", genes=g["gene"])})
    for it in inter.get("interactions", []):
        if it.get("interpretation_withheld"):
            unresolved.append({"what": "interaction_basis", "detail": it["conclusion_basis"]["reason"],
                               "with_meds": it.get("with_meds", [])})
        else:
            concerns.append(it["severity"])
        mb = it.get("management_basis") or {}
        if mb.get("status") == "incomplete":
            unresolved.append({"what": "interaction_management", "detail": mb["reason"],
                               "with_meds": it.get("with_meds", [])})
    if inter.get("status") in ("unknown_class", "no_rules"):
        unresolved.append({"what": "interactions", "gene": None,
                           "detail": _t("unresolved.drug_not_classified")})
    elif (inter.get("baseline") or {}).get("empty"):
        unresolved.append({"what": "interactions", "gene": None,
                           "detail": _t("unresolved.no_baseline")})
    elif (inter.get("baseline") or {}).get("unclassified"):
        unresolved.append({"what": "interactions", "gene": None,
                           "detail": _t("unresolved.baseline_partial",
                                        names=", ".join((inter["baseline"]["unclassified"])[:6]))})
    # A source that was never reached cannot license a negative statement. Both of
    # these print as absence — «no pharmacogenetics», «no monitoring required» —
    # and absence of an answer is not absence of a finding.
    cp = genome_sec.get("cpic") or {}
    if not genome_sec.get("genes") and not cp.get("asked"):
        unresolved.append({"what": "pharmacogenetics", "gene": None,
                           "detail": _t("unresolved.pgx_source",
                                        why=_t("pgx_unchecked." + (cp.get("reason")
                                                                   or "unreachable")))})
    lbasis = labs_sec.get("basis") or {}
    unresolved.extend({"what": "monitoring_basis", **gap} for gap in labs_sec.get("gaps", []))
    if not labs_sec["markers"] and lbasis.get("classes") and not lbasis.get("with_rules"):
        unresolved.append({"what": "monitoring", "gene": None,
                           "detail": _t("unresolved.labs_no_rule", classes=class_display)})
    if labs_sec.get("unresolved"):
        unresolved.append({"what": "monitoring", "gene": None,
                           "detail": _t("unresolved.labs_not_comparable",
                                        names=", ".join(r["name"] for r in labs_sec["unresolved"]))})
    if labs_sec["watch"]:
        concerns.append("moderate")
    dose = _dose_context(drug, info)
    if dose.get('unresolved_count'):
        unresolved.append({'what': 'dose_basis', 'gene': None, 'detail': _t('clinical.dose_unresolved')})
    if unresolved:
        concerns.append("moderate")     # not green; the reason travels in `unresolved`
    # A red flag — the owner's own, or a class against a genotype read — outranks the rest.
    from .class_genotype import cautions as _genotype_cautions
    own_flags = _own_safety_flags(drug, disp) + _genotype_cautions(classes, disp or drug)
    for f in own_flags:
        concerns.append("high" if f.get("severity") == "red_flag" else "moderate")
    overall = "high" if "high" in concerns else ("moderate" if "moderate" in concerns else "low")

    # The question from the other end: does any of it bear on the decision being
    # made — a class against a genotype read (class_genotype) bears on it by definition.
    from .decision import classify as _classify
    context = _classify(genome_sec, disp or drug, classes)
    if pgx.get("guidance_gap"):
        context = {**context, "verdict": {"kind": "no_rule", "why": "guidance_unavailable"}}
    gflags = [f["gene"] for f in own_flags if f.get("origin") == "genotype" and not f.get("interpretation_withheld")]
    context = {**context, "verdict": {"kind": "rule_fires", "genes": gflags}} if gflags else context

    return {
        "status": "ok",
        "drug": disp or drug,
        "overall": overall,
        "genetic_context": context,
        "safety_flags": own_flags,
        "unresolved": unresolved,
        "class_display": class_display,
        "classes": classes,
        "identified": {"name": disp, "atc": atc,
                       "rxcui": info.get("rxcui") if info else None,
                       "reference": info.get("url") if info else None,
                       "source": "rxnorm" if info else ("local" if pgx.get("status") == "ok" else "none")},
        "genome": genome_sec,
        "labs": labs_sec,
        "interactions": inter,
        "pharmacogenetics": pgx,
        "clinvar": clinvar_sec,
        "dose_context": dose,
        "disclaimer": DISCLAIMER(),
    }
