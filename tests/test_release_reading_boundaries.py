"""The compact dashboard and source lookups preserve the active patient's boundaries."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import support  # noqa: F401
from scholion import array_genome, core, gene_information, gene_review_table, system_gene_membership
from scholion.engine import profile_view, sources
from scholion.i18n import t


class ReadingBoundaries(unittest.TestCase):
    def test_dashboard_keeps_displayed_insights_and_only_context_destinations(self):
        row = {"id": "synthetic", "title": "Observation", "system": "renal",
               "context": {"comparisons": [{"id": "a"}], "lifestyle": [{"scope": "patient_report"}],
                           "cgm": {"available": True}},
               "facts": [{"record": "lab"}, {"record": "genotype"}],
               "events": [{"kind": "genetic_phenotype"}, {"kind": "laboratory"}]}
        feed = {"summary": "Synthetic overview", "count": 2,
                "highlights": [row], "follow_up": [dict(row, context={"lifestyle": [{"scope": "device"}]})]}
        with patch('scholion.engine.insights.attention_feed', return_value=feed) as read:
            summary = profile_view.overview(dashboard=True)
        self.assertFalse(read.call_args.kwargs["catalogue_details"])
        attention = summary["attention"]
        self.assertEqual((attention["count"], attention["summary"]), (2, feed["summary"]))
        first, other = attention["highlights"][0], attention["follow_up"][0]
        self.assertEqual(first["context"], {"has_genetics": True, "has_lifestyle": False, "cgm": True})
        self.assertEqual(other["context"], {"has_genetics": False, "has_lifestyle": True, "cgm": False})
        self.assertEqual((first["facts"], first["events"]), ([{"record": "lab"}], [{"kind": "laboratory"}]))
        self.assertEqual(first["title"], row["title"])
        self.assertIn("clinical_estimates", summary)

    def test_provenance_explains_refusal_even_when_local_labs_remain_visible(self):
        normal = core.source_path

        def guarded(domain):
            if domain == "labs":
                raise core.PatientSourceConflict("another synthetic patient")
            return normal(domain)

        with patch.object(core, "source_path", side_effect=guarded), patch.object(
                core, "conflicting_source", side_effect=lambda domain: domain in ("labs", "genome")):
            report = sources.provenance()
        explanation = t("store.source_patient_conflict")
        self.assertEqual(report["labs"]["origin"], explanation)
        self.assertFalse(report["labs"]["present"])
        self.assertIsNone(report["labs"]["folder"])
        with patch.object(core, "conflicting_source", side_effect=lambda domain: domain == "labs"):
            local = sources.provenance()["labs"]
        self.assertIn(explanation, local["origin"])
        self.assertIn("labs.json", local["origin"])
        self.assertEqual(report["genome_vcf"]["origin"], explanation)

    def test_array_search_prefers_the_configured_authorized_file(self):
        with TemporaryDirectory() as directory:
            selected = Path(directory).resolve()
            skipped, wanted = (selected/name for name in ("a.txt", "b.txt"))
            for path in (skipped, wanted):
                path.write_text("# 23andMe\n# rsid\tchromosome\tposition\tgenotype\nrs1\t1\t20\tAG\n",
                                encoding="ascii")
            with patch.object(core, "patient_source_env", return_value=None), patch.object(
                    core, "source_config", return_value={"genome": str(selected)}), patch.object(
                    core, "genome_bases", return_value=[]), patch.object(
                    core, "patient_source_allowed", side_effect=lambda domain, path: path == wanted):
                self.assertEqual(array_genome.array_path(), wanted)

    def test_array_vendor_fallback_handles_files_with_only_the_column_header(self):
        with TemporaryDirectory() as directory, patch(
                "scholion.vendor.genomi.detection.detect_source", side_effect=ValueError("no vendor banner")):
            path = Path(directory) / "sample.txt"
            for header, expected in (("rsid,chromosome,position,genotype", "MyHeritage"),
                                     ("rsid\tchromosome\tposition\tgenotype", "23andMe"),
                                     ("some other table", None)):
                path.write_text(header + "\n", encoding="ascii")
                self.assertEqual(array_genome._sniff_vendor_uncached(path), expected)
            self.assertIsNone(array_genome._sniff_vendor(path.with_name("absent.txt")))

    def test_uncurated_locus_needs_an_independent_allele_matched_lab_link(self):
        locus = {"gene": "SYNTH", "ref": "A", "alt": "G"}
        study = {"gene": "SYNTH", "rsid": "rs1", "catalogue_allele": "G",
                 "status": "supported", "source": "synthetic citation"}
        with patch.object(core, "loci", return_value={"loci": {"rs1": locus}}), patch.object(
                core, "_read_knowledge", return_value={"variants": {}}):
            for change, allowed in (({}, True), ({"status": "limited"}, False),
                                    ({"catalogue_allele": "C"}, False), ({"source": ""}, False)):
                with self.subTest(change=change), patch("scholion.genetic_comparison.catalogue",
                        return_value={"links": [{**study, **change}]}):
                    self.assertEqual(system_gene_membership.position_matches("SYNTH", "rs1", {}), allowed)

    def test_reference_skips_unrelated_proteins_and_empty_comments(self):
        protein = {"gene_ids": ["HGNC:1"], "functions": [{"commentType": "FUNCTION", "texts": []}]}
        data = {"genes": {"HGNC:1": {"symbol": "SYNTH"}}, "proteins": {
            "P1": protein, "P2": {"gene_ids": ["HGNC:2"], "functions": [
                {"commentType": "FUNCTION", "texts": [{"value": "Other gene function"}]}]}}}
        with patch.object(core, "_read_knowledge", return_value={}):
            result = gene_information.reference(data, "HGNC:1", ["P1", "P2"])
        self.assertEqual(result["observations"], [])
        self.assertEqual(gene_information.lines({}), [])

    def test_review_rows_distinguish_study_groups_from_allele_counts(self):
        reading = {"confirmed": True, "comparable": True, "alleles": ["G", "A"]}
        study = {"study_genotypes": ["A/G"]}
        self.assertEqual(gene_review_table._match(study, reading, None, False),
                         t("gene_review.study_group", genotype="A/G"))
        self.assertEqual(gene_review_table._match({"study_genotypes": ["A/A"]}, reading, None, False),
                         t("gene_review.outside_study_groups"))
        self.assertEqual(gene_review_table._match(study, reading, None, True), t("gene_review.review"))
        self.assertEqual(gene_review_table._match({}, reading, None, False), t("gene_review.no_frame"))
        self.assertEqual(gene_review_table._match({"forward_allele": "A"}, reading, None, False),
                         t("gene_review.unconfirmed"))
