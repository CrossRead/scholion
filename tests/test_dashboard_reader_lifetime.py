"""Performance invariants independent of CPU speed, local readers and personal files."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, ExitStack
import gzip
import os
from pathlib import Path
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import support  # noqa: F401
from scholion import core, genome, linear


class TestDashboardReader(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.root = Path(stack.enter_context(tempfile.TemporaryDirectory())).resolve()
        self.path = self.root / "example.vcf.gz"
        self.path.write_bytes(b"synthetic")
        self.index = Path(str(self.path) + ".tbi")
        self.index.write_bytes(b"index")
        self.opened, self.closed, self.calls = [], [], []
        self.failure = False
        self.change = False

        @contextmanager
        def reader(path):
            token = (path, threading.get_ident(), len(self.opened))
            self.opened.append(token)

            def fetch(name, first, last):
                self.calls.append((name, first, last))
                self.assertEqual(threading.get_ident(), token[1])
                if self.failure:
                    raise OSError("broken reader")
                if self.change:
                    self.index.write_bytes(b"replaced")
                return [] if first == 0 else [f"{name}\t{last}\t.\tA\tG\t40\tPASS\t.\tGT\t0/1\n"]
            try:
                yield SimpleNamespace(fetch=fetch)
            finally:
                self.closed.append(token)

        stack.enter_context(patch.dict(sys.modules, pysam=SimpleNamespace(VariantFile=reader)))
        stack.enter_context(patch.object(genome, "_have_pysam", return_value=True))

    def read(self, pos=3, path=None):
        return genome._query_pysam(str(path or self.path), "1", pos, pos)

    def test_one_open_per_request_and_independent_rows(self):
        with core.reading_session():
            self.assertEqual([], self.read(1))
            rows = self.read()
            rows[0][-1] = "changed"
            with core.reading_session():
                self.assertEqual("0/1", self.read()[0][-1])
            self.assertEqual(1, len(self.opened))
            self.assertFalse(self.closed)
            self.assertEqual([("1", 0, 1), ("1", 2, 3), ("1", 2, 3)], self.calls)
        self.assertEqual(self.opened, self.closed)
        with core.reading_session():
            self.read()
        self.read()
        self.assertEqual(3, len(self.closed))

    def test_failed_fetch_discards_handle_and_never_becomes_an_empty_result(self):
        with self.assertRaisesRegex(ValueError, "cancel"):
            with core.reading_session():
                self.read()
                self.failure = True
                self.assertIsNone(self.read())
                self.assertEqual(self.opened, self.closed)
                self.failure = False
                self.assertTrue(self.read())
                raise ValueError("cancel")
        self.assertEqual(2, len(self.opened))
        self.assertEqual(self.opened, self.closed)

    def test_file_replacement_same_size_time_and_sidecars(self):
        with core.reading_session():
            self.read()
            for path in [self.path, self.index]:
                old = path.stat()
                other = self.root / "replacement"
                other.write_bytes(b"x" * old.st_size)
                os.utime(other, ns=(old.st_atime_ns, old.st_mtime_ns))
                other.replace(path)
                self.read()
            csi = Path(str(self.path) + ".csi")
            csi.write_bytes(b"sidecar")
            self.read()
            csi.unlink()
            self.read()
            self.assertGreaterEqual(len(self.opened), 4)
        self.assertCountEqual(self.opened, self.closed)

    def test_change_during_fetch_refuses_the_rows(self):
        with core.reading_session(), self.assertRaises(linear.Unreadable):
            self.change = True
            self.read()

    def test_parallel_requests_do_not_share_handles(self):
        barrier = threading.Barrier(2)
        def request():
            with core.reading_session():
                first = self.read()
                barrier.wait(timeout=10)
                self.assertTrue(first)
                self.assertEqual(first, self.read())
        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs = [pool.submit(request) for _ in range(2)]
            for job in jobs:
                job.result()
        self.assertEqual(2, len(self.opened))
        self.assertCountEqual(self.opened, self.closed)

    def test_limit_live_handles_and_fall_back_without_file_identity(self):
        with core.reading_session():
            self.read(path=self.root / "no-file")
            for n in range(20):
                f = self.root / str(n)
                f.touch()
                self.assertTrue(self.read(path=f))
            self.assertEqual(16, len(self.opened) - len(self.closed))
        self.assertCountEqual(self.opened, self.closed)

    def test_same_path_new_samples_and_header(self):
        for label in ["first", "other"]:
            with gzip.open(self.path, "wt", encoding="utf-8") as stream:
                stream.write(f"##source={label}\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\t{label}\n")
            self.assertEqual([label], genome.samples_of(str(self.path)))
            self.assertEqual([f"##source={label}"], genome._header(str(self.path)))

    def test_equal_file_times_cannot_reuse_the_previous_sample(self):
        path = str(self.path)
        keys = []
        # Two in-place writes can share all stat fields on a coarse file clock.
        with patch.object(genome, "_vcf_stamp", return_value=(1, 2, 3)):
            for label in ("first", "other"):
                with gzip.open(path, "wt", encoding="utf-8") as stream:
                    stream.write(f"##source={label}\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\t{label}\n")
                with core.reading_session():
                    self.assertEqual([label], genome.samples_of(path))
                    self.assertEqual([f"##source={label}"], genome._header(path))
                    keys.append(genome._region_key(path, "1:2-2"))
        self.assertNotEqual(*keys)

    def test_copies_one_record_and_forgets_it_after_a_write(self):
        with patch.object(core, "profile_genotypes", return_value={"rs1": {"items": [1]}}) as get:
            with core.reading_session():
                core.profile_genotype("rs1")["items"].clear()
                self.assertEqual([1], core.profile_genotype("rs1")["items"])
                self.assertIsNone(core.profile_genotype("rs2"))
                self.assertEqual(1, get.call_count)
                get.return_value = {"rs1": {"items": [2]}}
                core.reset_cache()
                self.assertEqual([2], core.profile_genotype("rs1")["items"])
            get.return_value = {}
            self.assertIsNone(core.profile_genotype("rs1"))
