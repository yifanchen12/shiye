import unittest
from bs4 import BeautifulSoup
from novel_archiver.downloader import DownloadResolver


class FakeHttp:
    def __init__(self, pages):
        self.pages = pages
        self.requests = []

    def get_text(self, url):
        self.requests.append(url)
        return self.pages[url]


class ScraperCatalogTest(unittest.TestCase):
    def test_file_suffix_and_paginated_catalog(self):
        base = 'https://example.com/12/34/'
        first = base + 'index_1.html'
        second = base + 'index_2.html'
        http = FakeHttp({
            first: '<div class="book_list2"><ul><li><a href="/12/34/1.html">1</a></li></ul></div>'
                   '<ul class="pagination"><li class="page-item active">1</li>'
                   '<li class="page-item"><a href="index_2.html">2</a></li></ul>',
            second: '<div class="book_list2"><ul><li><a href="/12/34/2.html">2</a></li></ul></div>'
                    '<ul class="pagination"><li class="page-item active">2</li></ul>',
        })
        resolver = DownloadResolver([], http)
        soup = resolver._scraper_chapter_soup(base, {
            'catalog_url_suffix': 'index_1.html',
            'catalog_next_selector': '.pagination li.page-item.active + li > a[href]',
        }, BeautifulSoup('', 'html.parser'))
        self.assertEqual(http.requests, [first, second])
        self.assertEqual([a.text for a in soup.select('.book_list2 > ul > li > a')], ['1', '2'])

    def test_directory_suffix_keeps_trailing_slash(self):
        catalog = 'https://example.com/xiaoshuo/12/0/'
        http = FakeHttp({catalog: '<a href="/xiaoshuo/12/1/">chapter</a>'})
        soup = DownloadResolver([], http)._scraper_chapter_soup(
            'https://example.com/xiaoshuo/12/', {'catalog_url_suffix': '0/'},
            BeautifulSoup('', 'html.parser'),
        )
        self.assertEqual(http.requests, [catalog])
        self.assertEqual(soup.a.text, 'chapter')

    def test_page_limit_rejects_truncation(self):
        base = 'https://example.com/book/1/'
        first = base + 'index_1.html'
        http = FakeHttp({first: '<ul class="pagination"><li class="page-item active">1</li>'
                                '<li class="page-item"><a href="index_2.html">2</a></li></ul>'})
        with self.assertRaisesRegex(RuntimeError, '拒绝截断'):
            DownloadResolver([], http)._scraper_chapter_soup(base, {
                'catalog_url_suffix': 'index_1.html',
                'catalog_next_selector': '.pagination li.page-item.active + li > a[href]',
                'max_catalog_pages': 1,
            }, BeautifulSoup('', 'html.parser'))


if __name__ == '__main__':
    unittest.main()
