"""Optional, explicitly approved reader mail. Edition JSON is public."""
from html import escape

MAX_TEXT = 1200
MAX_NAME = 80

def reader_mail(data):
    value = (data.get("meta") or {}).get("reader_mail")
    if value is None:
        return None
    if not isinstance(value, dict) or set(value) - {"text", "name", "publication_consent"}:
        raise ValueError("meta.reader_mail mag alleen publiceerbare tekst, optionele naam en toestemming bevatten")
    if value.get("publication_consent") is not True:
        raise ValueError("Lezerspost vereist expliciete toestemming voor publicatie; verwijder niet-goedgekeurde inhoud uit de publieke editie")
    text = value.get("text")
    name = value.get("name", "")
    if not isinstance(text, str) or not text.strip() or len(text.strip()) > MAX_TEXT:
        raise ValueError("Lezerspost vereist tekst van 1 tot 1200 tekens")
    if not isinstance(name, str) or len(name.strip()) > MAX_NAME:
        raise ValueError("Lezerspost: optionele publicatienaam van maximaal 80 tekens")
    return text.strip(), name.strip() or "Een lezer"

def web_block(data, home=False):
    mail = reader_mail(data)
    if mail is None and not home:
        return ""
    text, name = mail or ("", "")
    hidden = " hidden" if mail is None else ""
    return ('<section id="pn-reader-mail" class="pn-reader-mail" aria-labelledby="reader-mail-title"' + hidden
            + '><h2 id="reader-mail-title">Uit de lezerspost<span aria-hidden="true">.</span></h2>'
            + '<blockquote><p class="pn-reader-mail-text">' + escape(text) + '</p>'
            + '<footer class="pn-reader-mail-name">' + escape(name) + '</footer></blockquote>'
            + '<p class="pn-reader-mail-invite">Ook iets met onze redactie delen? <a href="/tip/">Laat van je horen.</a></p></section>')

def home_markup(data):
    return '<!-- reader-mail:start -->' + web_block(data, home=True) + '<!-- reader-mail:end -->'

def edition_markup(data):
    markup = web_block(data)
    return '<div class="shell">' + markup + '</div>' if markup else ""
