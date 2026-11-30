import unittest

from screenshot_tool.web import normalize_url


class UrlTests(unittest.TestCase):
    def test_adds_https(self):
        self.assertEqual(normalize_url("example.com"), "https://example.com")

    def test_localhost_uses_http(self):
        self.assertEqual(normalize_url("localhost:3000"), "http://localhost:3000")

    def test_preserves_explicit_url(self):
        self.assertEqual(normalize_url("https://example.com/a"), "https://example.com/a")


if __name__ == "__main__":
    unittest.main()
