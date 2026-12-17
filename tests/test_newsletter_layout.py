"""Regression checks for classic Outlook layout and private test broadcasts."""
import os
import unittest
from unittest.mock import patch
from html.parser import HTMLParser

import kit_draft as kit


class Images(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.images = []
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            self.images.append(dict(attrs))


class NewsletterLayoutTests(unittest.TestCase):
    def test_fluid_single_column_and_outlook_fallback(self):
        data, nl, world, headlines = kit.load_news()
        body = kit.build_body(data, nl, world, headlines)
        self.assertIn('class="pn-email-shell" width="100%" align="center"', body)
        self.assertIn('<!--[if mso]>', body)
        self.assertNotIn('class="email-column"', body)
        self.assertIn('font-size:23px', body)
        self.assertNotIn('object-fit:', body)
        self.assertNotIn('width="660"', body)
        self.assertNotIn('class="story-intro"', body)
        self.assertEqual(body.count('class="pn-email-story"'), 15)
        self.assertEqual(body.count('{{ unsubscribe_url }}'), 1)
        self.assertEqual(body.count('{{ address }}'), 1)
        self.assertIn('utm_source=kit', body)
        for image in Images(body).images:
            self.assertLessEqual(int(image["width"]), 600)
        for item in nl + world:
            self.assertIn(kit.esc(item.get("email_title") or item["title"]), body)

    def test_story_image_fills_column_without_fixed_height(self):
        article = {"title": "Voorbeeld", "teaser": "TEKST NIET OPNEMEN", "url": "https://example.org"}
        with patch.object(kit, "article_thumbnail_url", return_value="https://positief-nieuws.nl/images/example.jpg"), patch("social_sharing.dimensions", return_value=(1600, 900)):
            markup = kit.article_html(article, {"meta": {"edition_date": "2026-11-26"}}, True)
        self.assertNotIn("TEKST NIET OPNEMEN", markup)
        image = Images(markup).images[0]
        self.assertEqual(int(image["width"]), 600)
        self.assertNotIn("height", image)
        self.assertIn("width:100%;max-width:600px;height:auto", image["style"])

    def test_outlook_preview_stays_private_and_unscheduled(self):
        data = {"meta": {"edition_date": "2026-11-26"}}
        draft = {"id": 99, "status": "draft", "public": False, "send_at": None}
        with (
            patch.dict(os.environ, KIT_SENDER_EMAIL="test@positief-nieuws.nl"),
            patch.object(kit, "find_broadcast", return_value=None),
            patch.object(kit, "claim_edition") as claim,
            patch.object(kit, "request_json", return_value={"broadcast": draft}) as request,
        ):
            result = kit.create_draft("test", "TEST Outlook", "{{ unsubscribe_url }}", data, "Preview", trial=True, trial_label="outlook-v1")
            self.assertEqual(result, draft)
            claim.assert_not_called()
            payload = request.call_args.args[-1]
            self.assertEqual(payload["description"], "pn-2026-11-26-proef-outlook-v1")
            self.assertIsNone(payload["send_at"])
            self.assertIs(payload["public"], False)


if __name__ == "__main__":
    unittest.main()
