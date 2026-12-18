from __future__ import annotations

import unittest

from bs4 import BeautifulSoup

from novel_archiver.utils import text_or_empty


HTML = """
<html><head>
<meta property="og:novel:status" content="完结" />
<meta property="og:novel:book_name" content="香蜜沉沉烬如霜" />
<meta property="og:novel:author" content="" />
</head><body><h1>标题</h1><p>正文</p></body></html>
"""


class SelectorAttributeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.soup = BeautifulSoup(HTML, "html.parser")

    def test_reads_meta_attribute(self) -> None:
        selector = 'meta[property="og:novel:status"]::attr(content)'
        self.assertEqual(text_or_empty(self.soup, selector), "完结")

    def test_plain_selector_still_returns_text(self) -> None:
        self.assertEqual(text_or_empty(self.soup, "h1"), "标题")

    def test_missing_attribute_is_empty(self) -> None:
        selector = 'meta[property="og:novel:status"]::attr(datetime)'
        self.assertEqual(text_or_empty(self.soup, selector), "")

    def test_empty_attribute_value_is_empty(self) -> None:
        selector = 'meta[property="og:novel:author"]::attr(content)'
        self.assertEqual(text_or_empty(self.soup, selector), "")

    def test_missing_element_is_empty(self) -> None:
        selector = 'meta[property="og:novel:missing"]::attr(content)'
        self.assertEqual(text_or_empty(self.soup, selector), "")

    def test_malformed_selector_returns_empty(self) -> None:
        self.assertEqual(text_or_empty(self.soup, "h1::attr(content"), "")


if __name__ == "__main__":
    unittest.main()
