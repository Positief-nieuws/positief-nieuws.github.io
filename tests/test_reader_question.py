import copy
import json
import unittest
from pathlib import Path
from reader_question import question, web_block, home_markup
from build_editions import render_edition
import kit_draft as kit

class ReaderQuestionTests(unittest.TestCase):
    def test_optional_and_safe(self):
        for data in ({}, {"meta": {"reader_question": None}}, {"meta": {"reader_question": "  "}}):
            self.assertEqual(question(data), "")
            self.assertEqual(web_block(data), "")
            self.assertIn(" hidden>", home_markup(data))
        text = "Wat vindt u van <nieuws> & hoop?"
        data = {"meta": {"reader_question": text}}
        markup = web_block(data, origin="/edities/2026-11-30/")
        self.assertIn("Wat vindt u van &lt;nieuws&gt; &amp; hoop?", markup)
        self.assertIn("originPage=%2Fedities%2F2026-11-30%2F", markup)
        self.assertNotIn(" hidden>", markup)
        with self.assertRaises(ValueError):
            question({"meta":{"reader_question":"x"*401}})
    def test_web_and_email_same_question(self):
        data = copy.deepcopy(json.loads(Path("nieuws.json").read_text(encoding="utf-8")))
        data["meta"].pop("reader_question", None)
        date = data["meta"]["edition_date"]
        def email():
            return kit.build_body(data, data["nl"], data["int"], data["headlines"])
        self.assertNotIn("Vraag aan de lezers.", email())
        self.assertNotIn('id="pn-reader-question"', render_edition(data, date))
        text = "Welke ontwikkeling geeft jou hoop?"
        data["meta"]["reader_question"] = text
        body = email()
        page = render_edition(data, date)
        self.assertEqual(body.count(text), 1)
        self.assertEqual(page.count(text), 1)
        self.assertIn("reader-question.css", page)
        self.assertIn("Antwoord gewoon op deze mail.", body)
        self.assertIn("{{ unsubscribe_url }}", body)
        self.assertIn(text, home_markup(data))
    def test_homepage_dynamic_context(self):
        page = Path("index.html").read_text(encoding="utf-8")
        self.assertEqual(page.count("<!-- reader-question:start -->"), 1)
        self.assertIn("readerQuestion.hidden = !text", page)
        self.assertIn('querySelector(".pn-question-text").textContent', page)
