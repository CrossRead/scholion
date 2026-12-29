"""The exception for the copyright line — and for it alone.

The content check (`src/tools/check_staged.py`) treats the owner's name as
personal data and stops the commit. For medical files that is right, for the
licence it is not: the authorship in NOTICE is published deliberately, Apache-2.0
requires it.

The concession is dangerous precisely because it is easy to widen "while we are
at it". That is why it is pinned down by a test from both sides: the copyright
line passes, everything else does not. The test contains no real name of the
owner: it works on an invented template, as befits a file that lies in a public
repository.
"""
import importlib.util
import unittest

import support

_TOOL = support.ROOT / "src" / "tools" / "check_staged.py"

if _TOOL.exists():
    _spec = importlib.util.spec_from_file_location("check_staged", _TOOL)
    check_staged = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(check_staged)
else:                                   # this tool is not part of the anonymised package
    check_staged = None

FAKE = "петров-водкин"                  # an invented "owner identifier"


@unittest.skipIf(check_staged is None, "check_staged.py is not part of this build")
class TestCopyrightException(unittest.TestCase):

    def _passes(self, text: str) -> bool:
        """True = the check lets the text through (treats it as an exception)."""
        return check_staged._only_in_copyright(text, "sub", FAKE)

    def test_the_copyright_line_passes(self):
        self.assertTrue(self._passes(f"Copyright 2026 {FAKE}"))
        self.assertTrue(self._passes(f"© 2026 {FAKE}"))
        self.assertTrue(self._passes(f"(c) 2026 {FAKE}, все права защищены"))

    def test_an_ordinary_line_is_blocked(self):
        self.assertFalse(self._passes(f"Автор — {FAKE}, пишите ему"),
                         "a name outside the copyright line is obliged to stop the commit")

    def test_a_copyright_with_an_email_is_blocked(self):
        self.assertFalse(self._passes(f"Copyright 2026 {FAKE} <mail@example.com>"),
                         "an e-mail in the copyright line is more than authorship")

    def test_a_second_occurrence_below_is_blocked(self):
        """One legitimate line does not justify the name in the rest of the file."""
        self.assertFalse(self._passes(f"Copyright 2026 {FAKE}\nСвязаться: {FAKE}"))

    def test_the_exception_knows_no_file_names(self):
        """The rule is about the content of the line, not about what the file is called.

        It is checked by the signature: the exception function receives neither a
        path nor a file name, so "I will rename it to LICENSE and smuggle it
        through" is impossible by construction rather than by agreement.
        """
        import inspect
        params = list(inspect.signature(check_staged._only_in_copyright).parameters)
        self.assertEqual(params, ["text", "kind", "pat"],
                         "an argument carrying a path or a file name seeped into the exception")

    def test_data_identifiers_are_not_shielded_by_the_copyright(self):
        for junk in ("WG0000000", "rs4149056", "01.02.2003"):
            with self.subTest(junk=junk):
                self.assertFalse(self._passes(f"Copyright 2026 {FAKE} {junk}"))


class TestHostList(unittest.TestCase):
    """Exactly six hosts are contacted outward, and all of them are listed by name.

    The privacy promise in the README is worded so as to be verifiable: "here is
    the full list, compare it with what the application finds in its own code".
    A promise of that kind lives exactly until the first new `urlopen` added in
    passing — after that the text lies, and the reader has no way of learning it.
    So the list is pinned down here: a new host fails the test and forces you to
    update the README first and only then add the request.

    None of these hosts receives profile data: what goes outward is the name of a
    drug or an rsID, that is, what the person has just typed in themselves.
    """

    EXPECTED = {
        "zenodo.org",                  # Frozen public reference archive.
        "1000genomes.s3.amazonaws.com",  # Public reference cohort labels.
        "api.ncbi.nlm.nih.gov",        # Exact public Gene and RefSNP records.
        "eutils.ncbi.nlm.nih.gov",     # Exact public ClinVar and RefSeq records.
        "rest.uniprot.org",           # Reviewed reference annotations, no patient input.
        "storage.googleapis.com",     # Fixed complete HGNC public snapshot.
        "thegencc.org",               # Public gene–disease assertions.
        "www.ebi.ac.uk",              # Referenced publication and correction metadata.
        "pubmed.ncbi.nlm.nih.gov",     # Links to individual cited publications.
        "www.ncbi.nlm.nih.gov",        # Explicit Gene and ClinVar source links.
        "doi.org",                     # supported estimate reference links; no profile requests
        "www8.garmin.com",             # explicit manufacturer reference link, no profile upload
        "api.cpicpgx.org",              # gene↔drug pairs from CPIC
        "api.mymemory.translated.net",  # translation of the Russian drug name
        "mor.nlm.nih.gov",              # RxClass — the drug class
        "pypi.org",                     # the version check: `scholion version --check` and its
                                        # button, on an explicit request only (owner, 13.09.2026)
        "grch37.rest.ensembl.org",      # genome preparation in verified GRCh37 coordinates
        "rest.ensembl.org",             # parsing an rsID
        "www.pgscatalog.org",          # public PGS metadata only
        "github.com",                 # YFull and adapter provenance links.
        "raw.githubusercontent.com",   # Fixed licensed YFull files only.
        "www.ensembl.org",            # Source links for reviewed gene coordinates.
        "ftp.ebi.ac.uk",                # pinned PGS model downloads; no personal data
        "huggingface.co",              # exact public PGS reference manifests; model ID only
        "rxnav.nlm.nih.gov",            # RxNorm — normalising the name
    }

    def test_the_list_matches(self):
        d = support.run_json(["assistant"])
        current = set(d["audit"]["network_hosts"])
        added = sorted(current - self.EXPECTED)
        vanished = sorted(self.EXPECTED - current)
        self.assertEqual(added, [], "an address appeared that the README.md does not list: "
                                    + ", ".join(added))
        self.assertEqual(vanished, [], "an address vanished — the promise in the README is now wider "
                                       "than reality: " + ", ".join(vanished))

    EXPECTED_INGEST = {
        "api.github.com",               # release checks for the tools
        "astral.sh",                    # installing uv
        "docs.astral.sh",
        "ftp.ensembl.org",              # reference genome and annotations
        "ftp.ncbi.nlm.nih.gov",         # ClinVar
        "genomics.senescence.info",     # LongevityMap (HAGR)
        "hgdownload.soe.ucsc.edu",      # UCSC chain files
        # pypi.org is contacted by the preparation scripts too, and since 13.09.2026 by
        # the core (the version check). The inventory names a host once, under the
        # core when the core uses it (`ing_hosts - hosts`), so it moved to that list.
    }

    def test_the_data_preparation_list_matches(self):
        """The genome build scripts pull gigabytes and run on the owner's machine.
        The inventory saw them, nothing pinned them: a new `curl` in
        `src/ingest/*.sh` reached the report and failed no test. The core list has
        been closed from the start — the asymmetry had no justification."""
        d = support.run_json(["assistant"])
        current = set(d["audit"].get("ingest_hosts") or [])
        if not current:
            self.skipTest("the data preparation scripts are not in this build")
        added = sorted(current - self.EXPECTED_INGEST)
        vanished = sorted(self.EXPECTED_INGEST - current)
        self.assertEqual(added, [], "a host appeared in the preparation scripts that is not "
                                    "on the list: " + ", ".join(added))
        self.assertEqual(vanished, [], "a host vanished from the scripts — the list promises "
                                       "more than exists: " + ", ".join(vanished))

    def test_the_core_does_not_go_to_language_models(self):
        d = support.run_json(["assistant"])
        self.assertEqual(d["audit"]["llm_hits"], [],
                         "a call to a language model appeared in the core — the application "
                         "promises the opposite on the «Assistant» tab")


if __name__ == "__main__":
    unittest.main()


@unittest.skipIf(check_staged is None, "check_staged.py is not part of this build")
class TestARenamedPersonalFolderIsStillPersonal(unittest.TestCase):
    """A copy of `profile/` under any nearby name carries the same lab results.

    The rule was `path.startswith("profile/")`, and it answers NO for
    `profile._stale/labs.json`. Every one of the spellings below is something a
    real tool produces: the sanitiser renames an undeletable build to
    `<name>._stale`, Finder writes `profile copy`, a hand backup becomes
    `profile.bak`, and the move off iCloud left a `genome-old`. This was raised
    for R2 and pulled forward the day the repository went public — a hole in the
    personal-data guard stops being theoretical the moment there is somewhere for
    the data to go.
    """

    BLOCKED = ["profile/labs.json", "profile._stale/labs.json", "profile.bak/genotypes.json",
               "profile copy/labs.json", "genome-old/full.vcf.gz", "_backups.old/labs.json",
               "raw-2/lab/form.pdf", "reports/summary.md"]

    #: Ordinary names that merely begin with the same letters. A guard that
    #: blocks these is a guard somebody switches off.
    ALLOWED = ["worksheets/plan.md", "datasets/reference.csv", "rawhide/parser.py",
               "src/scholion/templates/profile/labs.json", "src/core.py",
               "tests/fixtures/profile/labs.json"]

    def test_a_renamed_personal_directory_is_blocked(self):
        missed = [p for p in self.BLOCKED if not check_staged.in_forbidden_dir(p)]
        self.assertEqual(missed, [], "walked past the personal-data guard: " + ", ".join(missed))

    def test_an_ordinary_directory_is_not_blocked(self):
        caught = [p for p in self.ALLOWED if check_staged.in_forbidden_dir(p)]
        self.assertEqual(caught, [], "blocked something legitimate: " + ", ".join(caught))

    def test_the_nested_template_folder_still_works(self):
        """Anchoring at the root is load-bearing, not a simplification.

        `src/scholion/templates/profile/` holds the synthetic templates without
        which the anonymised package does not build.
        """
        self.assertFalse(check_staged.in_forbidden_dir("src/scholion/templates/profile/labs.json"))

    @unittest.skipUnless(support.IN_SOURCE_REPO,
                         "this tree is a package, not the repository it was built from")
    def test_the_push_gate_uses_the_same_predicate(self):
        """Two gates, one rule. The last time they diverged, the fifth gate
        blocked the synthetic fixture the other four admitted (v0.1.1).

        Guarded, because `check_push.py` is the PRIVATE repository's pre-push
        hook and does not ship: it guards a history the recipient does not have.
        Reading it unguarded made the public CI red on v0.2.0 and no version
        reached PyPI — the third time in three days that a test asked the
        artefact for something only the repository has, and the first time the
        predicate for asking already existed and simply was not used.
        """
        src = (support.ROOT / "src" / "tools" / "check_push.py").read_text(encoding="utf-8")
        self.assertIn("in_forbidden_dir", src)
        self.assertNotIn("startswith(d) for d in FORBIDDEN_DIRS", src,
                         "check_push.py kept its own copy of the prefix rule")
