## Snel een ongepubliceerd concept

`./pn go` — zie [FAST CONCEPT](docs/fast-concept.md). Gebruikt bestaande kandidaten en een lokaal model; geen publicatie of nieuwsbriefverzending.

# Positief nieuws

Statische GitHub Pages-site op positief-nieuws.nl. Python bouwt HTML en zoekdata;
JavaScript verzorgt dynamische homepage, zoeken, delen, analytics en offline lezen.
Geen package manager, framework of externe Python-/Node-packages nodig.
Gebruik Python 3.13 en Node 22, zoals in GitHub Actions.

## Bronnen en gegenereerde bestanden

- `nieuws.json`: goedgekeurde huidige editie; `edities/*.json`: historisch archief.
- `REDACTIE.txt`, `selection_preferences.json`, `editorial_policy.json`,
  `redactie/` en vanaf 19 oktober 2026 `selectie/`: redactionele werkwijze en bewijs.
- `sources.json`: bronregister. `auto_news.py` verzamelt kandidaten;
  `source_state.json` bewaart ontdekkingsmetadata, `source_health.json` bronstatus.
  Deze bestanden zijn operationele staat, geen wegwerpbare buildcache.
- `build_editions.py`: editie-, artikel-, onderwerp- en sitemapgenerator;
  `categories.py`: gedeelde Python-taxonomie, inclusief historische labels.
- `index.html`: tevens handgeschreven homepage/app-shell. De generator vervangt
  alleen gemarkeerde nieuwsblokken. Overige informatiepagina's en specials zijn
  ook bronbestanden; verwijder niet zomaar alle HTML om opnieuw te bouwen.
- `newsletter_conversion.py`, `social_sharing.py`, `mission_copy.py`,
  `article_layout.py`, `analytics_policy.py`: gedeelde paginacomponenten en
  normalisatie van bestaande en nieuwe pagina's.
- `site-theme.css`, `newsletter-conversion.css`: rechtstreeks onderhouden
  stylesheets; de build overschrijft ze niet met Python-kopieën.
- `build_search.py`: zoekindex uit edities en aanwezige informatie-/specialpagina's.
- `images/artikelen/` en `data/pixabay-images.json`: opgeslagen beeldkeuzes en
  herkomst/licentiegegevens. Behouden voor reproduceerbare builds zonder API-key.
- `edities/*/`, `artikelen/*/`, onderwerp-HTML, `onderwerpen/index.json`,
  `edities/index.json`, `zoeken/index.json`, `sitemap.xml`: gepubliceerde buildoutput.
  Deze blijft in Git omdat GitHub Pages rechtstreeks de repository publiceert.
- Oude onderwerp-URLs en concept-URLs zijn redirects; oude conceptdata blijven
  beschikbaar in `nieuws-2026-10-12-CONCEPT.json` als historisch redactioneel record.

## Eigenaarschap van templates en kwaliteitsregels

Gebruik bestaande generatoren en componenten; maak geen aparte HTML-versie van
een reguliere editie of nieuwsbrief. Een technische wijziging hoort niet in
het editiebestand en niet in een historische bewijsregistratie.

| Onderdeel | Bron van waarheid |
| --- | --- |
| Kop, teaser, artikeltekst, bron, categorie, beeldkeuze | nieuws.json en bijbehorende edities/YYYY-MM-DD.json |
| Artikelstructuur, SEO, archief, onderwerpen, server-rendered homepage | build_editions.py |
| Volgorde van acties onder het artikel | article_layout.py |
| Inschrijfformulieren en contextuele artikeloproep | newsletter_conversion.py (article_intro_markup, block, contextual_markup) |
| Deelcomponenten | social_sharing.py, social-sharing.js en social-sharing.css |
| Gedeelde vormgeving en winterversiering | site-theme.css en winter-season.css |
| Nieuwsbriefconcept en e-mailopmaak | kit_draft.py; geen tweede bron voor nieuwsinhoud |
| Categorieën | categories.py |
| Redactionele voorkeuren en harde kwaliteitsgrenzen | REDACTIE.txt, selection_preferences.json, editorial_policy.json |
| Bewijsdossier, preview en expliciete goedkeuring | prepare_dossier.py, editorial_check.py, publish_edition.py |

Een reguliere build verwerkt ook het archief, onder andere vanwege gerelateerde
artikelen, onderwerpen en zoekindex. Behoud dit totdat een gerichte
afhankelijkheidsanalyse en regressietests aantonen dat een kleinere build
dezelfde relevante uitvoer oplevert. Werk herbruikbare componenten op hun
eigen plek bij, niet in afzonderlijke gegenereerde artikelpagina's.

## Lokaal controleren

```sh
python3 build_editions.py --validate-current
python3 editorial_check.py
python3 build_editions.py
python3 -m unittest discover -s tests
node tests/test_analytics_policy.js
node tests/test_newsletter_analytics.js
node tests/test_social_sharing.js
python3 scripts/check_newsletter.py --local --output /tmp/pn-newsletter-check
```

Controleer tests ook **na** de build. De volledige build behoudt de opgeslagen
beeldkeuzes; nieuwe beelden hebben internet en eventueel `PIXABAY_API_KEY` nodig.
Draai de gesimuleerde Kit-tests met `python3 -m unittest discover -s tests -p test_kit_release.py`. Die gebruiken geen account of API-sleutel.

Lees vóór browsergebruik [het analyticsprotocol](docs/analytics-testing.md).
Een lokale preview kan met `python3 -m http.server 8000 --bind 127.0.0.1`.
Test homepage → artikel, onderwerp/archief, zoeken en nieuwsbrief. De formulieren gebruiken het Kit-formulier Mills.
Een echte inschrijving/verzending is een aparte handeling.

## Publicatie en controles

`.github/workflows/analytics-policy.yml` bouwt en test elke pull request.
`daily-news.yml` verzamelt uitsluitend kandidaten. `publish_edition.py` bouwt de preview en alle publicatiebestanden lokaal
uit hetzelfde editiebestand. Vóór de preview controleert het script het
bewijsdossier. Alleen na expliciet akkoord op de exacte preview combineert
`python publish_edition.py --approve-and-verify "Naam opdrachtgever"` verificatie
en vastlegging van het akkoord. Dit commando pusht of verstuurt niets; het
bestaande `--verify` blijft bruikbaar voor reeds geregistreerd akkoord.
Publiceer de complete editie in één commit. GitHub Pages
publiceert de gecommitte bestanden. De editiecontrole in Actions bouwt geen
pagina’s en wijzigt de commit niet. Na een geslaagde reguliere Pages-deployment van
een nieuwe editie maakt `kit-draft.yml` één privéconcept in Kit.
Zie `REDACTIE.txt`. `newsletter-health.yml` doet iedere zes uur en na wijzigingen/publicatie broncontroles voor alle inschrijfpunten;
`docs/newsletter-tests/` beschrijft de aanvullende maandtest.
De gerichte workflows voor zoekindex, vormgeving en nieuwsbrief blijven bruikbaar.

### Onderhoud zonder dubbel werk (3 december 2026)

- De reguliere CI-build valideert zelf de huidige categorieën; de volledige
  Python-suite na de build bevat ook de Kit-releasetests. Geen aparte dubbele
  uitvoering nodig. De losse commando's blijven beschikbaar voor diagnose.
- Kit Outlook-opmaakproef is uitsluitend handmatig: een workflowwijziging mag
  geen nieuw proefconcept aanmaken. De gewone productie-Kit-workflow en de
  bescherming tegen dubbele concepten blijven intact.
- scripts/unify_header_logo.py is een historische migratiehulp, niet onderdeel
  van een reguliere build. Gebruik de bestaande headergenerator en
  build_editions.py --refresh-branding voor regulier logo-onderhoud. Bewaar
  de migratiehulp voorlopig; verwijder geen historische pagina's of assets.
- Behoud de afzonderlijke bron-, publicatie-, live- en inschrijfcontroles.
  Een groene PR-controle is geen bewijs van een werkende live website.
  Behoud gerichte herstelcommando's, beeldexport en volledige selectie-audit;
  laag gebruik alleen is geen reden voor verwijdering.

Zie [de opruimverantwoording](docs/cleanup-2026-10-18.md) voor afwegingen en grenzen.


## Kit-configuratie

Stel vóór de merge GitHub Actions-secret `KIT_API_KEY` in en stel de geverifieerde
verzendidentiteit in als Actions-variable `KIT_SENDER_EMAIL`. Gebruik indien nodig
`KIT_EMAIL_TEMPLATE_ID` voor het opgemaakte Kit-template. De workflow gebruikt het
Kit-descriptionveld en een Git-tag `pn-JJJJ-MM-DD` als duurzame claim. Staat er
na een fout geen concept in Kit en is er wel een claim, controleer dan eerst in
Kit of het concept elders zichtbaar is of werd verwijderd. Verwijder de claim pas
nadat je hebt vastgesteld dat de eerdere POST geen concept heeft aangemaakt.

