"""Optional editorial question shared by web and email."""
from html import escape
from urllib.parse import urlencode

MAX_LENGTH = 400
FORM_URL = "https://tally.so/r/rDj4EL"

def question(data):
    value = (data.get("meta") or {}).get("reader_question")
    if value is None:
        return ""
    if not isinstance(value, str) or len(value.strip()) > MAX_LENGTH:
        raise ValueError("meta.reader_question moet tekst van maximaal 400 tekens zijn")
    return value.strip()

def web_block(data, origin="/", home=False):
    text = question(data)
    if not text and not home:
        return ""
    hidden = " hidden" if not text else ""
    url = FORM_URL + "?" + urlencode({"originPage": origin})
    return ('<section id="pn-reader-question" class="pn-reader-question" aria-labelledby="reader-question-title"'
            + hidden + '><h2 id="reader-question-title">Vraag aan de lezers<span aria-hidden="true">.</span></h2>'
            + '<p class="pn-question-text">' + escape(text) + '</p>'
            + '<p class="pn-question-help">We zijn benieuwd naar jouw antwoord. Vermeld de vraag bij je reactie.</p>'
            + '<a class="pn-question-link" href="' + escape(url) + '">Geef je antwoord via ons formulier →</a>'
            + '<p class="pn-question-privacy">We publiceren je reactie alleen met jouw uitdrukkelijke toestemming.</p></section>')

def home_markup(data):
    return '<!-- reader-question:start -->' + web_block(data, home=True) + '<!-- reader-question:end -->'

def edition_markup(data, date):
    markup = web_block(data, origin=f"/edities/{date}/")
    return '<div class="shell">' + markup + '</div>' if markup else ""
