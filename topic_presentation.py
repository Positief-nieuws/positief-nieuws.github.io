"""Presentation and image choices for the topic archive and directory."""
from html import escape
import json
from pathlib import Path
import re

PRESENTATION = json.loads(
    (Path(__file__).resolve().parent / "data" / "topic-presentation.json").read_text(encoding="utf-8")
)
STYLESHEET = '<link rel="stylesheet" href="/topic-presentation.css">'
ARTICLE = re.compile(r'<article class="article">.*?</article>', re.S)
NEWSLETTER = re.compile(r'<!-- newsletter:topic_inline:start -->.*?<!-- newsletter:topic_inline:end -->', re.S)


def style_topic_page(page, slug):
    design = PRESENTATION.get(slug)
    if not design:
        return page
    page = page.replace("</head>", f"{STYLESHEET}\n</head>", 1)
    page = re.sub(
        r'(<section class="hero topic-dossier-hero">\s*)<div class="shell">',
        r'\1<div class="shell topic-hero-shell"><div class="topic-hero-copy">', page, count=1,
    )
    page = page.replace("Onderwerp · dossier", "Onderwerp", 1)
    page = re.sub(r'<p class="lead">.*?</p>', lambda _: f'<p class="lead">{escape(design["intro"])}</p>', page, count=1)
    hero = escape(design["hero"], quote=True)
    image = f'<img class="topic-hero-visual" src="{hero}" width="960" height="540" alt="" fetchpriority="high">'
    page = re.sub(r'</div>(\s*</section>)', lambda m: f'</div>{image}</div>{m[1]}', page, count=1)
    page = re.sub(r'<section class="topic-signals">.*?</section>\s*', "", page, flags=re.S)
    form = NEWSLETTER.search(page)
    if form:
        page = NEWSLETTER.sub("", page, count=1)
        articles = list(ARTICLE.finditer(page))
        if articles:
            end = articles[min(6, len(articles)) - 1].end()
            page = page[:end] + form[0] + page[end:]
    page = re.sub(
        r'(<div class="topic-region-head">.*?</div>)(.*?)(?=<div class="topic-region-head">|<p class="small"><a href="/onderwerpen/">)',
        r'\1<div class="topic-archive-grid">\2</div>', page, flags=re.S,
    )

    def replace_card_image(card):
        link = re.search(r'<h3><a href="([^"]+)"', card[0])
        replacement = design["cards"].get(link[1]) if link else None
        if not replacement:
            return card[0]

        def image_markup(image):
            markup = re.sub(r'\s(?:srcset|sizes)="[^"]*"', "", image[0])
            markup = re.sub(r'\bsrc="[^"]+"', f'src="{escape(replacement, quote=True)}"', markup)
            markup = re.sub(r'\balt="[^"]*"', 'alt=""', markup)
            return markup + '<span class="topic-image-credit">Illustratief beeld</span>'

        return re.sub(r'<img\b[^>]*>', image_markup, card[0], count=1)

    return ARTICLE.sub(replace_card_image, page)


def topic_directory(topics, artwork):
    by_slug = {topic["slug"]: topic for topic in topics}
    order = [*PRESENTATION, *(slug for slug in by_slug if slug not in PRESENTATION)]
    cards = []
    for slug in order:
        if slug not in by_slug:
            continue
        label = by_slug[slug]["label"]
        fallback, illustration = artwork.get(label, ("Ontdek hoopvolle verhalen over dit onderwerp.", ""))
        description = PRESENTATION.get(slug, {}).get("description", fallback)
        svg = f'<svg class="topic-art" viewBox="0 0 78 78" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{illustration}</svg>'
        cards.append(f'<a class="topic-directory-card" href="/{escape(slug, quote=True)}/"><span class="topic-directory-art" aria-hidden="true">{svg}</span><h2>{escape(label)}</h2><p>{escape(description)}</p><span class="topic-directory-arrow" aria-hidden="true">→</span></a>')
    grid = "".join(cards) or '<p class="empty">Nog geen onderwerpen beschikbaar.</p>'
    return (
        '<main class="topic-directory"><div class="topic-directory-intro">'
        '<h1>Onderwerpen<span aria-hidden="true" style="color:#f57900">.</span></h1>'
        '<p class="lead">Kies een onderwerp en ontdek wat er goed gaat, in Nederland en de rest van de wereld.</p></div>'
        f'<div class="topic-directory-grid">{grid}</div></main>'
    )
