import copy
import json
import unittest
from pathlib import Path
from reader_mail import reader_mail, web_block, home_markup
from build_editions import render_edition
import kit_draft as kit

class ReaderMailTests(unittest.TestCase):
    def test_optional(self):
        for data in ({}, {"meta":{"reader_mail":None}}):
            self.assertIsNone(reader_mail(data))
            self.assertEqual(web_block(data), "")
            self.assertIn(" hidden>", home_markup(data))
    def test_consent_required_and_private_fields_rejected(self):
        for value in ({"text":"Niet publiceren"}, {"text":"Niet publiceren","publication_consent":False},
                      {"text":"Niet publiceren","publication_consent":"true"},
                      {"text":"Niet publiceren","publication_consent":True,"email":"test@example.org"},
                      {"text":"  ","publication_consent":True},
                      {"text":"x"*1201,"publication_consent":True},
                      {"text":"Test","name":None,"publication_consent":True}):
            with self.assertRaises(ValueError):
                reader_mail({"meta":{"reader_mail":value}})
    def test_same_approved_text_on_web_and_email(self):
        data = copy.deepcopy(json.loads(Path("nieuws.json").read_text(encoding="utf-8")))
        data["meta"].pop("reader_mail", None)
        date = data["meta"]["edition_date"]
        def email():
            return kit.build_body(data,data["nl"],data["int"],data["headlines"])
        self.assertNotIn("Uit de lezerspost.",email())
        self.assertNotIn('id="pn-reader-mail"',render_edition(data,date))
        data["meta"]["reader_mail"]={"text":"Test & <tekst>","publication_consent":True}
        for markup in (web_block(data),render_edition(data,date),email()):
            self.assertIn("Test &amp; &lt;tekst&gt;",markup)
            self.assertIn("Een lezer",markup)
        data["meta"]["reader_mail"]["name"]="Testlezer"
        self.assertIn("Testlezer",email())
        self.assertIn("{{ unsubscribe_url }}",email())
        self.assertIn("Antwoord gewoon op deze mail.",email())
    def test_homepage_dynamic_context(self):
        page=Path("index.html").read_text(encoding="utf-8")
        self.assertEqual(page.count("<!-- reader-mail:start -->"),1)
        self.assertIn("value.publication_consent === true",page)
        self.assertIn('querySelector(".pn-reader-mail-text").textContent',page)
