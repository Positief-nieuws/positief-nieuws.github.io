# Positief nieuws: selectie is het kernproduct
Lees vóór iedere editie REDACTIE.txt en selection_preferences.json. De huidige voorkeuren van de opdrachtgever in de chat gaan voor.

1. Gebruik het geüploade `kandidaten.json`. Kies uit `all_candidates` zes Nederlandse en zes internationale verhalen op nieuwswaarde, betrouwbaarheid, actualiteit, variatie en relevantie. Lees de oorspronkelijke bronnen en geef per keuze een korte motivatie.
2. Verwerk vervangingen, eigen tips en volgorde. Behoud goedgekeurde onderdelen en wacht op selectieakkoord.
3. Controleer bronnen, datums, beeldrechten, de beelden en de inhoud vóór je de definitieve preview toont. Bouw de homepage, editiepagina en twaalf artikelpagina’s met de bestaande generator vanuit één editiebestand. Neem drie actualiteiten, de persoonlijke noot en de opgeslagen beeldkeuzes op. Lever een lokaal te openen preview. Bouw bij correcties opnieuw en gebruik de nieuwste preview.
4. Pas na ‘Zet live’ voor die preview: leg het akkoord vast in het dossier, verifieer de lokale publicatiebestanden en publiceer die in één wijziging. Controleer vervolgens de veertien live pagina’s. Na een geslaagde reguliere deployment zet GitHub het Kit-concept klaar.

Gebruik voor websitepublicatie `publish_edition.py` volgens REDACTIE.txt. Combineer editie-inhoud nooit met workflow- of scriptwijzigingen. Laat de redactiecontrole meelopen en los normale technische fouten zelfstandig op.

## Analytics bij websitewerkzaamheden
Lees vóór iedere browsercontrole `docs/analytics-testing.md`. Gebruik eerst een lokale preview. Open live pagina’s voor onderhoud uitsluitend met `?pn_internal=1` in de gekozen browser; verifieer de uitsluiting voordat je navigeert. Een nieuwe browser of nieuw profiel moet opnieuw worden uitgesloten. Voer geen echte tracking- of Kit-test uit zonder het gecontroleerde protocol.

## Lezerstips
Zet `reader_tip: true` in het editiebestand voor een verhaal dat daadwerkelijk door een lezer is getipt. De generator toont het label op overzichts- en detailpagina’s; behoud dit veld bij verdere bewerkingen.

## December- en winterversiering
Behoud `winter-season.css` en de import bovenaan `site-theme.css` bij alle builds, stijlaanpassingen en deployments. Laat de winterversiering actief totdat de opdrachtgever expliciet opdracht geeft om deze te verwijderen. Verwijder of vervang de regressietest niet zonder diezelfde opdracht. De gedeelde winterstijl geldt voor alle inhoudspagina's; animaties respecteren `prefers-reduced-motion`.

## Redactionele aanspreekvorm
Gebruik voor algemene website- en nieuwsbriefteksten altijd de wij-vorm (we, ons, onze redactie), niet ik, mij of me. Persoonlijke columns en expliciet ondertekende persoonlijke noten behouden hun eigen stem.

## Door lezers ontdekt
Het blok vervangt de uitgelichte special op de homepage. Behoud de specialpagina's zelf. De nieuwste drie bevestigde lezerstips en het volledige overzicht op /door-lezers-ontdekt/ worden bij iedere sitebuild automatisch bijgewerkt; geen historische editiedossiers aanpassen.

## Homepage-archief
Toon geen blok met previews van eerdere edities op de homepage. Het volledige archief blijft bereikbaar via Edities in het menu en de bestaande tekstlinks.

## Reacties op de nieuwsbrief
Neem in elk nieuw Kit-concept een vaste uitnodiging op om rechtstreeks op de mail te antwoorden, met de bestaande tippagina als alternatief. Gebruik de wij-vorm. Geen extra homepageblok. Controleer bij de eerstvolgende reguliere verzending of antwoorden op het ingestelde afzender-/reply-to-adres bij de redactie aankomen. Punt 4 (nieuws uit jouw buurt) is op verzoek overgeslagen.

## Vraag aan de lezers
Optionele rubriek per editie: `meta.reader_question` is een korte, open redactionele vraag (maximaal 400 tekens). Neem deze alleen op bij expliciet redactioneel akkoord; ontbrekend, null of leeg betekent geen zichtbaar blok. Website en editiepagina verwijzen naar het bestaande Tally-feedbackformulier; nieuwsbrieflezers kunnen antwoorden op de mail. Publiceer reacties uitsluitend met expliciete toestemming. Voeg geen vragen toe aan historische editiedossiers.

## Uit de lezerspost
Optioneel per editie: `meta.reader_mail` bevat uitsluitend de definitief goedgekeurde publicatietekst (`text`, maximaal 1200 tekens), optionele afzonderlijk goedgekeurde publicatienaam (`name`, maximaal 80 tekens, anders Een lezer) en `publication_consent: true`. De redactie verifieert de toestemming voor de concrete tekst én naam en legt bewijs privé vast vóór opname. Editie-JSON en GitHub-historie zijn openbaar: zet nooit ruwe e-mails, contactgegevens, toestemmingsbewijzen of niet-goedgekeurde reacties in de repository. Zonder geschikte reactie: laat het veld weg. Geen verzonnen reacties. Alleen tonen na redactioneel akkoord; bij ontbrekende toestemming moet de build stoppen. Homepage, editiepagina en Kit-concept gebruiken dezelfde tekst. Voeg niets toe aan historische editiedossiers.
