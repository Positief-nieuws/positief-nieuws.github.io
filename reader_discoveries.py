"""Static, build-time reader discovery collection; no external dependencies."""
from html import escape
from pathlib import Path
import re

HISTORICAL = {("2026-11-09", "pip-glimlach-reist-wereld"), ("2026-11-19", "schagen"), ("2026-11-23", "bewust-vaderschap")}
INTRO = "Onze lezers zien ook wat er goed gaat. Deze verhalen bereikten onze redactie dankzij hun tips."

def is_reader_tip(item, date):
    return item.get("reader_tip") is True or (date, item.get("article_slug")) in HISTORICAL

def collect(records, cache):
    result = []
    seen = set()
    for record in sorted(records, key=lambda x: (x["date"], -x["position"]), reverse=True):
        item, date, slug = record["item"], record["date"], record["slug"]
        key = (date, slug)
        if key in seen or not is_reader_tip(item, date):
            continue
        title = item.get("title") or item.get("headline")
        if not title:
            continue
        seen.add(key)
        info = cache.get(f"{date}/{slug}") or {}
        path = info.get("image_path") if info.get("query") == item.get("image_query") else None
        if not path or not path.startswith("/images/") or not Path(path.lstrip("/")).is_file():
            path = next((f"/images/artikelen/{date}/{slug}.{ext}" for ext in ("jpg", "png", "webp") if Path(f"images/artikelen/{date}/{slug}.{ext}").is_file()), "")
        result.append((date, slug, title, path))
    return result

def cards(rows):
    parts = []
    for date, slug, title, image in rows:
        photo = f'<img src="{escape(image)}" alt="" loading="lazy" decoding="async">' if image else ""
        display = "-".join(reversed(date.split("-")))
        parts.append(f'<article class="pn-reader-card"><a href="/artikelen/{escape(date)}/{escape(slug)}/">{photo}<div><span class="pn-reader-date">{display}</span><h3>{escape(title)}</h3></div></a></article>')
    return "".join(parts) or '<p>Hier verschijnen binnenkort verhalen die onze lezers hebben getipt.</p>'

def home_block(rows):
    return ('<!-- reader-discoveries:start --><section class="pn-reader-discoveries" aria-labelledby="reader-discoveries-title"><div class="pn-reader-heading"><h2 id="reader-discoveries-title">Door lezers ontdekt<span aria-hidden="true">.</span></h2><p>' + INTRO + '</p></div><div class="pn-reader-grid">' + cards(rows[:3]) + '</div><div class="pn-reader-actions"><a href="/door-lezers-ontdekt/">Bekijk alle door lezers getipte verhalen →</a><a href="/tip/">Tip zelf een verhaal →</a></div></section><!-- reader-discoveries:end -->')

def archive_block(rows):
    return '<!-- reader-archive:start --><div class="pn-reader-grid">' + cards(rows) + '</div><!-- reader-archive:end -->'

def replace(markup, marker, block):
    updated, count = re.subn(r'<!-- '+marker+r':start -->.*?<!-- '+marker+r':end -->', lambda _: block, markup, flags=re.S)
    if count != 1:
        raise ValueError(f"Marker {marker}: expected one, found {count}")
    return updated

def refresh(rows):
    for path, marker, block in ((Path("index.html"), "reader-discoveries", home_block(rows)), (Path("door-lezers-ontdekt/index.html"), "reader-archive", archive_block(rows))):
        markup = path.read_text(encoding="utf-8")
        path.write_text(replace(markup, marker, block), encoding="utf-8")
