from __future__ import annotations

import unittest

from novel_archiver.downloader import DownloadResolver


class _NoHttp:
    pass


class CompletedStatusTests(unittest.TestCase):
    def test_configured_statuses_override_defaults(self) -> None:
        resolver = DownloadResolver([], _NoHttp(), completed_statuses=['完结', '全本'])
        self.assertEqual(resolver.completed_statuses, {'完结', '全本'})

    def test_without_config_falls_back_to_defaults(self) -> None:
        resolver = DownloadResolver([], _NoHttp())
        self.assertIn('完本', resolver.completed_statuses)

    def test_blank_config_falls_back_to_defaults(self) -> None:
        resolver = DownloadResolver([], _NoHttp(), completed_statuses=['', '   '])
        self.assertIn('完本', resolver.completed_statuses)

    def test_status_matching_is_exact(self) -> None:
        resolver = DownloadResolver([], _NoHttp(), completed_statuses=['完结'])
        self.assertIn('完结', resolver.completed_statuses)
        self.assertNotIn('连载中', resolver.completed_statuses)


if __name__ == '__main__':
    unittest.main()
