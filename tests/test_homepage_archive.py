import unittest
from pathlib import Path

class HomepageArchiveTests(unittest.TestCase):
    def test_no_homepage_edition_preview(self):
        html = Path("index.html").read_text(encoding="utf-8")
        self.assertNotIn('id="home-archive-list"', html)
        self.assertNotIn('id="home-archive-state"', html)
        self.assertNotIn('loadHomeArchivePreview(', html)
        self.assertIn('href="/edities/"', html)
        self.assertIn('reader-discoveries:start', html)
        self.assertTrue(Path("edities/index.html").is_file())
