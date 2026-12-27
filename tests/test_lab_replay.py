"""Both an explicit edit and a repeat must leave an auditable laboratory history."""
import json
import os
from hashlib import sha256

from scholion import core, engine, ingest_labs, store
from tests.test_a_point_of_the_same_draw_replaces_rather_than_doubles import _Profile, STAMPED


class TestReplay(_Profile):
    def test_approval_fingerprint_rechecks_source_containment(self):
        from scholion import lab_changes

        inside = self.forms / 'sample.csv'
        outside = self.root / 'outside.csv'
        inside.write_text(STAMPED, encoding='utf-8')
        outside.write_text(STAMPED, encoding='utf-8')
        folder = self.forms.resolve()
        fingerprint = lab_changes.fingerprint(folder, [inside], False)
        self.assertEqual(fingerprint, lab_changes.fingerprint(folder, [inside], False))
        with self.assertRaisesRegex(ValueError, 'no longer belongs'):
            lab_changes.fingerprint(folder, [outside], False)

    def test_preview_refuses_link_outside_selected_folder(self):
        outside = self.root / 'outside.csv'
        outside.write_text(STAMPED, encoding='utf-8')
        link = self.forms / 'linked.csv'
        try:
            link.symlink_to(outside)
        except OSError as error:
            self.skipTest(str(error))
        saved = core.profile_dir() / 'labs.json'
        before = saved.read_bytes() if saved.exists() else None
        for dry_run in (False, True):
            result = ingest_labs.ingest(str(self.forms), dry_run=dry_run)
            self.assertFalse(result['ok'])
            self.assertEqual('source_outside_folder', result['reason'])
            self.assertEqual(before, saved.read_bytes() if saved.exists() else None)
        outside.unlink()
        result = ingest_labs.ingest(str(self.forms), dry_run=True)
        self.assertFalse(result['ok'])
        self.assertEqual('source_outside_folder', result['reason'])
        self.assertEqual(before, saved.read_bytes() if saved.exists() else None)

    def test_one_review_snapshot_per_analysis_and_fresh_checks_next_time(self):
        from unittest.mock import patch
        from scholion import lab_review

        profile = {"birth_year": 1980, "sex": "male"}
        points = [{"date": f"{year}-03-04", "value": 20,
                   "source_record": {"source_sha256": "a" * 64}} for year in (2020, 2021)]
        markers = {key: {"name": key, "unit": "ug/L", "series": points}
                   for key in ("ferritin", "sample_marker")}
        checks = {lab_review.token(k, "ug/L", points[0], profile=profile):
                  {"verification": {"measurement": True}, "bounds": [10, 30]} for k in markers}
        path = core.profile_dir() / "labs_coverage.json"
        path.write_text(json.dumps({"comparison_checks": checks}), encoding="utf-8")
        with patch.object(core, "labs", return_value={"markers": markers}), \
                patch.object(core, "metrics_json", return_value={"profile": profile}) as metrics, \
                patch.object(core, "_read_json", wraps=core._read_json) as reads:
            def statuses():
                return [[point.get("comparison_issue") for point in m["series"]]
                        for m in engine.analyze_labs()["markers"]]

            self.assertEqual(statuses(), [[None, "refresh"]] * 2)
            self.assertEqual(sum(call.args == (path,) for call in reads.call_args_list), 1)
            metrics.return_value = {"profile": {**profile, "birth_year": 1981}}
            self.assertEqual(statuses(), [["refresh", "refresh"]] * 2)
            metrics.return_value = {"profile": profile}
            path.write_text("{}", encoding="utf-8")
            self.assertEqual(statuses(), [["refresh", "refresh"]] * 2)

    def test_manual_repeat_and_real_correction(self):
        path = self.profile / "labs.json"
        for sign in (None, "<", ">", "<=", ">="):
            with self.subTest(sign=sign):
                path.unlink(missing_ok=True)
                self.add("2020-03-04", date_source="form", from_import=True, censored=sign,
                         ref_low=10, ref_high=50, reference_context={
                             "specimen": "serum", "source_record": {"pages": [2]},
                             "source": {"path": "example.pdf"}})
                before = path.read_bytes()
                original, = self.series()
                self.assertEqual(engine.treatment_timeline()["events"][0]["comparator"], sign)
                repeat = self.add("2020-03-04")
                self.assertTrue(repeat.get("unchanged"))
                self.assertEqual(path.read_bytes(), before)
                self.assertEqual(bool(sign), bool(repeat.get("confirmation_required")))
                if sign:
                    self.assertTrue(self.add("2020-03-04", confirm_exact=True)["ok"])
                else:
                    self.assertTrue(self.add("2020-03-04", 32)["ok"])
                changed, = self.series()
                self.assertTrue(changed["manual_correction"])
                self.assertFalse({"source_record", "source", "ref_low", "ref_high", "censored"} & changed.keys())
                self.assertEqual(json.loads(path.read_bytes())["lab_corrections"][0]["previous"], [original])

    def test_preview_commit_and_repeat(self):
        self.assertEqual(os.environ["SCHOLION_CACHE_DIR"], str(self.root / "cache"))
        self.assertEqual(core.cache_dir(), self.root / "cache")
        folder = str(self.forms)
        for value, word, state in ((31, "detected", "added"), (31, "detected", "unchanged"),
                                   (34, "not detected", "updated"), (34, "not detected", "unchanged")):
            if state != "unchanged":
                (self.forms / "lab.csv").write_text(STAMPED.replace(",31,", f",{value},"), encoding="utf-8")
                (self.forms / "virus.txt").write_text("Collected: 2020-03-04 08:15\nRespiratory PCR\n"
                    f"Parainfluenza virus 1 RNA {word} not detected\n", encoding="utf-8")
            plan = ingest_labs.ingest(folder, force=True, dry_run=True)
            result = ingest_labs.ingest(folder, force=True, approval=plan["approval_token"])
            for kind in ("points", "observations"):
                for action in ("added", "updated", "unchanged"):
                    key = f"{kind}_{action}"
                    self.assertEqual(result[key], int(action == state), key)
                    self.assertEqual(plan["import_counts"][key], result[key])
            self.assertEqual(self.series()[0]["value"], value)
            obs = next(iter(core.labs()["observations"].values()))
            self.assertEqual(obs["series"][0]["code"], word.replace(" ", "_"))

    def test_same_witness_only(self):
        digest = sha256(b"example").hexdigest()
        witness = {"path": "sample.pdf", "source_sha256": digest, "pages": [2], "link_check": "checked"}
        old = {"date": "2020-03-04", "source_record": witness, "specimen": "serum"}
        for sha, path, page, keep in ((digest, "sample.pdf", 2, True), (digest, "sample.pdf", 3, False),
                                     ("0"*64, "sample.pdf", 2, False), (digest, "other.pdf", 2, False)):
            point = {"date": old["date"], "source_record": {"pages": [page]}}
            store._keep_verified_link(old, point, path, sha)
            self.assertEqual("link_check" in point["source_record"], keep)
            self.assertEqual(point.get("specimen") == "serum", keep)

    def test_empty_and_localized_goals(self):
        path = self.profile / "health_goals.json"
        store.write_goal_targets([])
        self.assertFalse(path.exists())
        goal = {"key": "alt", "label": {"en": "One", "ru": "Two"}, "target": "4"}
        path.write_text(json.dumps({"targets": [goal]}), encoding="utf-8")
        before = path.read_bytes()
        proposal = {"name": "Other", "key": "alt", "target": {"value": 20}, "proposed": "example",
                    "candidates": [{"source": "example", "proposal_status": "held",
                                    "target_basis": {"status": "complete"}}]}
        self.assertEqual(store.write_goal_targets([proposal])["kept"], ["Other"])
        self.assertEqual(before, path.read_bytes())
        proposal["key"] = "ast"
        self.assertEqual(store.write_goal_targets([proposal, proposal])["added"], ["Other"])
        proposal["name"] = "Translated"
        self.assertEqual(store.write_goal_targets([proposal])["kept"], ["Translated"])
        self.assertEqual(json.loads(path.read_bytes())["targets"][0], goal)

    def test_count_only_final_state_and_separate_metadata(self):
        from scholion import lab_changes, format as fmt
        counts = lab_changes.ImportCounts()
        point = {"date": "2021-02-01", "value": 2}
        changed = dict(point, value=3)
        counts.record("points", "alt", point, changed)
        counts.record("points", "alt", changed, point)
        counts.record("points", "ast", point, dict(point, specimen="serum"))
        totals = counts.summary()
        self.assertEqual(totals["points_unchanged"], 1)
        self.assertEqual(totals["points_updated"], 1)
        self.assertEqual(totals["metadata_updated"], 1)
        self.assertEqual(lab_changes.preview_counts(None), {})
        plan = lab_changes.preview_counts(totals)
        self.assertEqual(plan["would_update"], 1)
        self.assertEqual(json.loads(fmt.agent_import_report(plan))["import_counts"], totals)

    def test_legacy_titles_and_conflicting_witness(self):
        path = self.profile / "health_goals.json"
        path.write_text(json.dumps({"targets": [{"label": {"en": "Example", "ru": "Other"}}]}), encoding="utf-8")
        self.assertEqual(store.write_goal_targets([{"key": "alt", "name": "Other"}])["kept"], ["Other"])
        old = {"date": "2020-03-04", "source_record": {"pages": [2], "path": "file",
               "source_sha256": "a"*64, "link_check": "checked", "label": "a"}, "specimen": "serum"}
        for update in ({"specimen": "plasma"}, {"source_record": {"label": "b"}}):
            point = {"date": old["date"], **update}
            store._keep_verified_link(old, point, "file", "a"*64)
            self.assertNotIn("link_check", point.get("source_record", {}))

    def test_equivalent_duplicate_does_not_move_the_original_proof(self):
        from unittest.mock import patch
        original = self.forms / "original.pdf"
        original.write_bytes(b"fixture")
        other = str(self.forms / "copy.pdf")
        old = {"date": "2021-08-03", "specimen": "serum", "source_row": "previous",
               "source_record": {"pages": [2], "path": str(original), "link_check": "checked",
                                 "source_sha256": sha256(original.read_bytes()).hexdigest()}}
        new = {"date": old["date"], "source_record": {"pages": [1]}}
        def retain():
            return store._prefer_original(old, new, other, "b"*64, {original})
        self.assertTrue(retain())
        self.assertFalse(store._prefer_original(old, new, other, "b"*64, set()))
        self.assertFalse(store._prefer_original(old, dict(new, specimen="plasma"), other, "b"*64, {original}))
        with patch("scholion.ingest_labs._content_hash", side_effect=OSError):
            self.assertFalse(retain())
        original.write_bytes(b"replacement")
        self.assertFalse(retain())

    def test_same_report_retains_checked_observation_context(self):
        from scholion.lab_changes import ImportCounts
        record = {"key": "test", "label": "test", "kind": "qualitative", "code": "detected",
                  "result_text": "detected", "source_row": "sample", "specimen": "unknown",
                  "source_record": {"pages": [1]}}
        data = {"markers": {}}
        def apply(counts):
            return store._add_lab_observations([record], "2022-01-03", source="fixture.pdf", date_source="form",
                        subject="owner", source_digest="b"*64, _data=data, _counts=counts)
        apply(ImportCounts())
        series = data["observations"]["test"]["series"]
        series[0].update(specimen="serum", source_context={"pages": [1]})
        series[0]["source_record"]["link_check"] = "verified"
        counts = ImportCounts()
        apply(counts)
        self.assertEqual(counts.summary()["observations_unchanged"], 1)
        self.assertEqual(series[0]["specimen"], "serum")
        self.assertEqual(series[0]["source_context"]["pages"], [1])
        record["source_row"] = "alternate row"
        apply(counts)
        self.assertEqual(series[0]["source_row"], "sample")
        self.assertEqual(series[0]["source_record"]["link_check"], "verified")
