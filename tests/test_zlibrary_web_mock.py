"""Prove the Z-Library web source is wired end to end, using a local stand-in site.

The real mirrors are unreachable from this network and downloads need a logged-in
cookie, so this test pins the code path (search -> detail -> download link -> file)
against a local server instead of the internet.
"""
from __future__ import annotations

import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import tempfile

from novel_archiver.config import (
    AppConfig,
    ArchiveConfig,
    CompletenessConfig,
    FilterConfig,
    LauncherConfig,
    NetworkConfig,
    ServerConfig,
    SourceConfig,
)
from novel_archiver.service import NovelArchiverService

PDF_BYTES = b"%PDF-1.4\n" + b"z-library payload " * 7000 + b"\n%%EOF\n"

SEARCH_HTML = """<html><body>
  <a href="/book/1/algorithms.html">Algorithms</a>
  <a href="/book/2/other.html">Unrelated Book</a>
</body></html>"""

DETAIL_HTML = """<html><body>
  <h1>Algorithms</h1>
  <a href="/author/1">Robert Sedgewick</a>
  <nav class="breadcrumb"><a>Computer science</a></nav>
  <a class="btn" href="/dl/1">PDF文件，1.05 MB</a>
</body></html>"""


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # silence test output
        pass

    def do_GET(self):  # noqa: N802
        path = self.path.split('?')[0]
        if path == '/s/' or path == '/s':
            self._send(200, 'text/html; charset=utf-8', SEARCH_HTML.encode())
        elif path == '/book/1/algorithms.html':
            self._send(200, 'text/html; charset=utf-8', DETAIL_HTML.encode())
        elif path == '/dl/1':
            self._send(200, 'application/pdf', PDF_BYTES)
        else:
            self._send(404, 'text/plain', b'not found')

    def _send(self, code: int, ctype: str, body: bytes) -> None:
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class ZLibraryWebMockTests(unittest.TestCase):
    def setUp(self) -> None:
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), _Handler)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.temp_dir = tempfile.TemporaryDirectory()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.temp_dir.cleanup()

    def _service(self) -> NovelArchiverService:
        base = f'http://127.0.0.1:{self.port}/'
        config = AppConfig(
            archive=ArchiveConfig(
                root=Path(self.temp_dir.name) / 'archive',
                max_bytes=50 * 1024 * 1024,
                manifest_name='.manifest.json',
            ),
            network=NetworkConfig('Tests/1.0', 0, 10, False),
            filters=FilterConfig(10, ['完本'], 'all', []),
            completeness=CompletenessConfig(102400, 1, False),
            server=ServerConfig('127.0.0.1', 8765),
            launcher=LauncherConfig(False, False),
            ranking_sources=[],
            download_sources=[
                SourceConfig(
                    'zlibrary_mock',
                    'zlibrary_web_search',
                    True,
                    True,
                    'local stand-in for the wired Z-Library source',
                    {
                        'base_url': base,
                        'academic_only': True,
                        'exact_title': True,
                        'max_results': 5,
                        'trust_completed': True,
                        'default_genre': '学术-综合',
                    },
                )
            ],
        )
        service = NovelArchiverService(config)
        service.http.session.trust_env = False
        service.http.session.proxies = {}
        return service

    def test_search_detail_download_round_trip(self) -> None:
        result = self._service().ensure_book('Algorithms', 'Robert Sedgewick', '未分类')

        self.assertEqual(result.status, 'downloaded', result.message)
        written = Path(result.path)
        self.assertTrue(written.exists())
        self.assertEqual(written.suffix, '.pdf')
        self.assertEqual(written.read_bytes(), PDF_BYTES)
        self.assertEqual(result.bytes, len(PDF_BYTES))

    def test_mismatched_author_is_not_downloaded(self) -> None:
        result = self._service().ensure_book('Algorithms', 'Somebody Else', '未分类')

        self.assertNotEqual(result.status, 'downloaded')
        self.assertEqual(list((Path(self.temp_dir.name) / 'archive').glob('**/*.pdf')), [])

    def test_unknown_title_is_reported_not_found(self) -> None:
        result = self._service().ensure_book('Nonexistent Title', '', '未分类')

        self.assertNotEqual(result.status, 'downloaded')


if __name__ == '__main__':
    unittest.main()
