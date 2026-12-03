"""Regression coverage for generation and contextual signup preservation."""
import os
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

import build_editions as build
import newsletter_conversion as newsletter
from analytics_policy import TAG, protect_markup


class ContextualNewsletterTests(unittest.TestCase):
    def test_newsletter_refresh_finishes_with_analytics_policy(self):
        with tempfile.TemporaryDirectory() as directory:
            previous = Path.cwd()
            try:
                os.chdir(directory)
                Path('nieuws.json').write_text('{"meta":{"edition_date":"2026-10-15"}}')
                Path('index.html').write_text(
                    '<html><head>' + TAG + '</head><body>'
                    '<header class="site-header"></header>'
                    '<script>window.pnLoadAnalytics();</script></body></html>')
                newsletter.apply()
                for path in (Path('index.html'), Path('nieuwsbrief/index.html')):
                    markup = path.read_text()
                    self.assertIn('<head>' + TAG, markup, str(path))
                    self.assertEqual(markup.count(TAG), 1)
                    self.assertEqual(protect_markup(markup), markup)
                self.assertIn(build.SITE_THEME_HREF, Path('nieuwsbrief/index.html').read_text())
            finally:
                os.chdir(previous)

    def test_future_generated_pages_keep_context_and_native_post(self):
        with tempfile.TemporaryDirectory() as directory:
            previous = Path.cwd()
            try:
                os.chdir(directory)
                for category in build.CATEGORY_ORDER:
                    slug = build.slugify_category(category)
                    topic_path = Path(slug) / 'index.html'
                    topic_path.parent.mkdir()
                    topic_path.write_text(build.render_topic_page({
                        'label': category, 'slug': slug, 'nl': [], 'int': []}))
                    # Include one archive card: even short topic archives retain a signup.
                    topic_path.write_text(topic_path.read_text().replace(
                        '<div class="topic-archive-heading">',
                        '<article class="article"><h3>Voorbeeld</h3></article><div class="topic-archive-heading">'))
                    article_path = Path('artikelen/2026-10-15') / slug / 'index.html'
                    article_path.parent.mkdir(parents=True)
                    article_path.write_text(build.render_article_page({
                        'title': 'Een concrete ontwikkeling', 'category': category,
                        'article_slug': slug, 'article_body': ['Een bericht met context.'],
                        'url': 'https://example.org/bron', 'source': 'Bron'}, '2026-10-15'))
                Path('index.html').write_text('<html>Homepage blijft staan</html>')
                build.refresh_edition_analytics()
                with patch.object(newsletter, 'render_landing'):
                    newsletter.apply()
                    for category in build.CATEGORY_ORDER:
                        slug = build.slugify_category(category)
                        for path, index in [(Path(slug)/'index.html', 0),
                                            (Path('artikelen/2026-10-15')/slug/'index.html', 1)]:
                            text = path.read_text()
                            self.assertIn(newsletter.escape(newsletter.CONTEXT_COPY[category][index]), text)
                            self.assertIn(newsletter.CONTEXT_INTRO, text)
                            self.assertIn('/edition-analytics.js?v=3', text)
                            self.assertEqual(text.count('action="https://app.kit.com/forms/10226383/subscriptions"'), 1)
                            self.assertIn('method="post"', text)
                            self.assertIn('name="email_address"', text)
                            if index:
                                self.assertNotIn('name="metadata__signup_article"', text)
                                self.assertIn(newsletter.article_intro_markup(category), text)
                                self.assertEqual(text.count('data-newsletter-cta="article_intro"'), 1)
                                self.assertIn('id="nieuwsbrief"', text)
                    before = {p: p.read_bytes() for p in Path('.').rglob('index.html')}
                    newsletter.apply()
                    self.assertEqual(before, {p: p.read_bytes() for p in before})
                self.assertEqual(Path('index.html').read_text(), '<html>Homepage blijft staan</html>')
            finally:
                os.chdir(previous)


    def test_article_intro_uses_one_template_before_and_after_refresh(self):
        for category in build.CATEGORY_ORDER:
            with self.subTest(category=category):
                expected = newsletter.article_intro_markup(category)
                markup = build.render_article_page({
                    'title': 'Een ontwikkeling', 'category': category,
                    'article_slug': 'test', 'article_body': ['Een alinea.'],
                    'url': 'https://example.org/bron', 'source': 'Bron'}, '2026-10-15')
                self.assertIn(expected, markup)
                self.assertEqual(markup.count('data-newsletter-cta="article_intro"'), 1)
                self.assertIn(newsletter.escape(newsletter.CONTEXT_COPY[category][0]), expected)
                self.assertIn('href="#nieuwsbrief"', expected)
        self.assertIn('Meer goed nieuws volgen?', newsletter.article_intro_markup('Onbekend'))

    def test_unknown_category_has_general_fallback(self):
        text = newsletter.contextual_markup(newsletter.block('article_end'), 'Onbekend', article=True)
        self.assertIn('Er gebeurt nog meer goed nieuws.', text)
        self.assertIn(newsletter.CONTEXT_INTRO, text)

    def test_component_preserves_form_and_hidden_metadata(self):
        original = newsletter.block('article_end').replace('</form>', '<input name="metadata__custom" value="keep"></form>')
        changed = newsletter.contextual_markup(original, 'Natuur & klimaat', article=True)
        self.assertEqual(re.search(r'<form.*?</form>', original)[0], re.search(r'<form.*?</form>', changed)[0])


if __name__ == '__main__':
    unittest.main()
