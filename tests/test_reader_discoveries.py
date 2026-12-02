import unittest
from pathlib import Path
from reader_discoveries import collect, home_block, archive_block, replace, is_reader_tip

class ReaderDiscoveriesTests(unittest.TestCase):
    def test_selection_and_order(self):
        def row(date, slug, tip):
            return dict(date=date, slug=slug, position=0, item=dict(article_slug=slug,title=slug,reader_tip=tip))
        records=[row("2026-11-23","bewust-vaderschap",False),row("2026-12-01","nieuw",True),row("2026-12-01","niet-getipt",False),row("2026-12-01","bewust-vaderschap",False),row("2026-11-19","schagen",False),row("2026-11-09","pip-glimlach-reist-wereld",False)]
        rows=collect(records,{})
        self.assertEqual([x[1] for x in rows],["nieuw","bewust-vaderschap","schagen","pip-glimlach-reist-wereld"])
        self.assertEqual(home_block(rows).count('class="pn-reader-card"'),3)
        self.assertEqual(archive_block(rows).count('class="pn-reader-card"'),4)
        self.assertEqual(collect(records+records,{}),rows)
        original=home_block(rows)
        self.assertEqual(replace(original,"reader-discoveries",original),original)
    def test_static_pages(self):
        home=Path("index.html").read_text(encoding="utf-8")
        self.assertEqual(home.count("<!-- reader-discoveries:start -->"),1)
        self.assertNotIn('id="weekend-special-title"',home)
        self.assertIn("/door-lezers-ontdekt/",home)
        self.assertIn("winter-season.css",Path("site-theme.css").read_text(encoding="utf-8"))
        self.assertTrue(Path("specials/waarom-nieuws-zo-negatief-lijkt/index.html").is_file())
        self.assertTrue(Path("door-lezers-ontdekt/index.html").is_file())
