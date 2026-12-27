"""The local server: someone else's page must not change the profile.

The socket is open on loopback only — but that protects against the NETWORK, not
against the browser. A page the person has opened on another site can send a POST
to 127.0.0.1: it will not read the response (CORS forbids that), but the write
will go through. So four things are checked: a foreign name in Host, a cross-site
Origin, the size of the body, and the fact that the details of an internal error
do not leave in the response.

Two things added after CodeQL flagged `/api/diag` (py/full-ssrf, critical) and
four folder-ingest routes (py/path-injection): the Origin check is not only for
POST — a GET that makes its own outbound request costs something even if it
changes no file, and `/api/diag` is the one route on this server where that is
true — and the guard being CORRECT in general is not the same claim as the guard
being WIRED to every route that touches a path or the network, which is why the
routes get named explicitly below rather than trusted by association.
"""
import contextlib
import io
import json
import os
import shutil
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request

import support
from scholion import server


def _free_port() -> int:
    import socket
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


class TestRequestGuard(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # The profile is a COPY of the fixture in a temporary directory. Some of
        # the routes being checked write files (collecting the assistant context
        # puts assistant_context.txt next to it), and a test that changes the very
        # thing it checks against spoils the next run.
        cls._tmp = tempfile.mkdtemp(prefix="scholion-guard-")
        cls._profile = os.path.join(cls._tmp, "profile")
        shutil.copytree(support.FIXTURE_PROFILE, cls._profile)
        cls._env_was = os.environ.get("SCHOLION_PROFILE_DIR")
        os.environ["SCHOLION_PROFILE_DIR"] = cls._profile

        cls.port = _free_port()
        cls.srv = server._Server(("127.0.0.1", cls.port), server.Handler)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.port}"
        for _ in range(50):                    # wait for readiness
            try:
                cls._call("/api/ping")
                break
            except Exception:
                time.sleep(0.05)

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        if cls._env_was is None:
            os.environ.pop("SCHOLION_PROFILE_DIR", None)
        else:
            os.environ["SCHOLION_PROFILE_DIR"] = cls._env_was
        shutil.rmtree(cls._tmp, ignore_errors=True)

    @classmethod
    def _call(cls, path, data=None, headers=None, raw=None):
        body = raw if raw is not None else (json.dumps(data).encode() if data is not None else None)
        req = urllib.request.Request(cls.base + path, data=body,
                                     method="POST" if body is not None else "GET")
        for k, v in (headers or {}).items():
            req.add_header(k, v)
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                return r.status, r.read(2000).decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            return e.code, e.read(2000).decode("utf-8", "replace")

    def test_our_own_request_passes(self):
        code, _ = self._call("/api/ping")
        self.assertEqual(code, 200)

    def test_a_foreign_name_in_host_is_rejected(self):
        """Protection against DNS rebinding: a foreign name resolved to 127.0.0.1."""
        code, _ = self._call("/api/ping", headers={"Host": "evil.example.com"})
        self.assertEqual(code, 403)

    def test_a_cross_site_origin_does_not_write_to_the_profile(self):
        code, _ = self._call("/api/medications", {"name": "fly-agaric jam", "dose": "1"},
                             {"Origin": "https://evil.example.com"})
        self.assertEqual(code, 403, "a cross-site POST was accepted")

    def test_a_cross_site_origin_cannot_reach_any_folder_ingest_route(self):
        """`garmin.reingest`, `ingest_labs.ingest`, `ingest_studies.ingest`,
        `wearables.reingest` and `store.set_source_folder` all build a
        filesystem path straight from the POST body — CodeQL flagged four of
        these five as py/path-injection. None of them validate the path
        themselves, by design: the same function also serves the CLI, where
        the path is whatever the operator running the tool typed, and that is
        not something to second-guess. This guard is the ONLY thing standing
        between a foreign page and an arbitrary local folder on the HTTP side,
        so each route gets checked by name rather than trusted by
        association with the general mechanism above."""
        routes = ("/api/ingest-garmin", "/api/ingest-labs", "/api/ingest-studies",
                 "/api/ingest-wearable", "/api/pick-folder", "/api/choose-genome",
                 "/api/prs/compare")
        for route in routes:
            with self.subTest(route=route):
                code, _ = self._call(route, {"path": "/etc", "domain": "labs"},
                                     {"Origin": "https://evil.example.com"})
                self.assertEqual(code, 403, f"{route} accepted a cross-site path")

    def test_foreign_request_cannot_reach_explicit_local_source_selection(self):
        from unittest.mock import patch
        from scholion import ingest_labs, store

        with patch.object(ingest_labs, 'ingest') as import_labs, \
                patch.object(store, 'connect_genome') as connect:
            for headers in ({'Origin': 'https://evil.example.com'},
                            {'Host': 'evil.example.com'},
                            {'Sec-Fetch-Site': 'cross-site'}):
                with self.subTest(headers=headers):
                    self.assertEqual(self._call('/api/ingest-labs', {'folder': '/outside'}, headers)[0], 403)
                    self.assertEqual(self._call('/api/choose-genome', {'path': '/outside/file.vcf.gz',
                        'bam': '/outside/file.bam', 'reference': '/outside/reference.fa'}, headers)[0], 403)
            import_labs.assert_not_called()
            connect.assert_not_called()

    def test_a_cross_site_origin_cannot_reach_diag(self):
        """/api/diag is a GET, so the general request guard above used to skip
        the Origin check for it entirely — the same class of gap that once let
        this exact route become «a blind SSRF proxy and a file oracle» (see the
        comment in net.py). It makes a real outbound request on the caller's
        behalf even though it writes nothing to the profile, and a foreign page
        must not be able to trigger that any more than it can trigger a POST."""
        code, _ = self._call("/api/diag?url=https://rest.ensembl.org/",
                             headers={"Origin": "https://evil.example.com"})
        self.assertEqual(code, 403, "a cross-site GET reached the network-issuing route")

    def test_a_same_origin_diag_request_is_not_blocked_by_the_guard(self):
        """The new check on /api/diag must not break legitimate callers: the
        page's own same-origin fetch, and curl/the CLI, which send no Origin
        at all (see test_a_request_without_origin_works below)."""
        code, _ = self._call("/api/diag", headers={"Origin": self.base})
        self.assertNotEqual(code, 403, "the page's own request to its own API was blocked")
        code, _ = self._call("/api/diag")
        self.assertNotEqual(code, 403, "a request with no Origin at all was blocked")

    def test_another_local_port_is_another_origin(self):
        """The 0.5.7 review: the Origin check compared the host name and not the
        port, so a page served by any other local server — a dev server on
        localhost:3000 — could POST here, and a medication was added that way."""
        for other in ("http://localhost:3000", f"http://127.0.0.1:{self.port + 1}",
                      f"http://localhost:{self.port}"):
            with self.subTest(origin=other):
                code, _ = self._call("/api/medications", {"name": "x", "dose": "1"},
                                     {"Origin": other})
                self.assertEqual(code, 403, f"{other} was taken for this server")

    def test_a_cross_site_fetch_without_origin_is_refused_by_its_fetch_metadata(self):
        code, _ = self._call("/api/medications", {"name": "x", "dose": "1"},
                             {"Sec-Fetch-Site": "cross-site"})
        self.assertEqual(code, 403)
        code, _ = self._call("/api/ping", headers={"Sec-Fetch-Site": "same-origin"})
        self.assertEqual(code, 200)

    def test_the_network_reaching_gets_are_gated_too(self):
        for route in ("/api/drug?name=warfarin", "/api/prescription-check?drug=warfarin",
                      "/api/genome?rsid=rs1800462"):
            with self.subTest(route=route):
                code, _ = self._call(route, headers={"Origin": "http://localhost:3000"})
                self.assertEqual(code, 403, f"{route} answered a foreign page")

    def test_a_request_without_origin_works(self):
        """curl and the CLI do not send an Origin — there is nothing and no reason to break them."""
        code, _ = self._call("/api/assistant/context", {})
        self.assertEqual(code, 200)

    def test_a_huge_body_is_rejected_before_being_read(self):
        code, txt = self._call("/api/labs", raw=b"x" * 10,
                               headers={"Content-Length": str(server._MAX_BODY + 1)})
        self.assertEqual(code, 413, txt[:200])

    def test_a_malformed_content_length(self):
        code, _ = self._call("/api/labs", raw=b"{}", headers={"Content-Length": "not-a-number"})
        self.assertEqual(code, 400)

    def test_a_body_that_does_not_parse_is_refused_not_read_as_empty(self):
        """Task 209. A body that did not parse was read as `{}`, and `{}` is not
        an empty request everywhere: `/api/goal` with no `keys` adopts EVERY
        proposal, `/api/choose-genome` with nothing in it clears the genome path.
        A typo in a request rewrote the profile and answered 200."""
        from unittest import mock
        with mock.patch.object(server.store, "write_goal_targets",
                               return_value={"ok": True}) as wrote:
            code, txt = self._call("/api/goal", raw=b"{keys: [not json",
                                   headers={"Content-Type": "application/json"})
        self.assertEqual(code, 400, txt[:200])
        wrote.assert_not_called()

    def test_the_details_of_an_error_do_not_leave_outward(self):
        """The `str(e)` of a file error is an absolute path, that is, the user's
        name and the structure of their directories in the body of an HTTP
        response."""
        from scholion import store as _store
        original = _store.add_medication

        def boom(*a, **k):
            raise FileNotFoundError(2, "No such file", "/Users/кто-то/profile/labs.json")

        # The server prints the traceback to the owner's console on purpose — that
        # is the behaviour under test, one half of it. But this test PROVOKES the
        # failure, so the traceback lands in the middle of a release log looking
        # exactly like a crash, and it has now been read as one three times.
        # Swallowed here, in the test that causes it, and nowhere else: silencing
        # it in the server would remove the half of the design that says the
        # details belong to the person who started it.
        _store.add_medication = boom
        buf = io.StringIO()
        try:
            with contextlib.redirect_stderr(buf):
                code, txt = self._call("/api/medications", {"name": "x", "dose": "1"})
        finally:
            _store.add_medication = original
        self.assertIn("FileNotFoundError", buf.getvalue(),
                      "the traceback no longer reaches the owner's console, which is "
                      "the other half of this guard: the details have to go somewhere")
        self.assertEqual(code, 500)
        self.assertNotIn("/Users/", txt, "the path leaked into the HTTP response")
        self.assertNotIn("кто-то", txt)


class TestHostNameParsing(unittest.TestCase):

    def test_local_names(self):
        for h in ("127.0.0.1", "127.0.0.1:1521", "localhost", "localhost:1521", "[::1]:1521"):
            with self.subTest(host=h):
                self.assertTrue(server._host_is_local(h))

    def test_foreign_names(self):
        for h in ("", "evil.example.com", "evil.example.com:1521", "127.0.0.1.evil.com",
                  "192.168.1.10:1521"):
            with self.subTest(host=h):
                self.assertFalse(server._host_is_local(h))


if __name__ == "__main__":
    unittest.main()
