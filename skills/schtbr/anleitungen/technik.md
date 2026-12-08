# Schritt 6: Technik der Website → `technik.json`

Nur bei Website-Eingang und bei Repos mit eigener Homepage. Bei Dateien entfällt der Schritt (der Bericht nennt, was
für eine Online-Präsenz fehlt); bei Repos siehe `anleitungen/repo.md`.

## Vorher ansagen

Das Skript ruft die Startseite auch mit den Kennungen von KI-Crawlern ab (OAI-SearchBot, ClaudeBot, Googlebot …), um
zu sehen, ob ein CDN oder eine Firewall sie aussperrt. **Diese Abrufe kommen von der IP-Adresse des Nutzers** und
stehen so in den Logs der Website. Vorher sagen; will der Nutzer das nicht, mit `--ohne-crawler-test` laufen lassen.

## Aufruf

```bash
python3 -I "<Skill-Ordner>/skripte/website_check.py" baulotse.de --crawl 20 --out sk_sichtbarkeit/technik.json
```

- Die Domain darf beliebig geschrieben sein (`https://www.baulotse.de/`, `Baulotse.de`).
- Preisseite: Ohne `--preise` probiert das Skript `/preise`, `/pricing`, `/kosten`, `/tarife`; Leistungsseite ohne
  `--leistungen`: `/leistungen`, `/angebot`, `/produkt`, `/funktionen`. Liegt eine woanders (aus Schritt 1 bekannt),
  mit `--preise /pakete` bzw. `--leistungen /was-wir-tun` angeben.
- `--crawl N`: zusätzlich bis zu N Seiten aus der Sitemap; wichtige Seiten (Preise, Leistungen, Vergleich, Ratgeber,
  Blog) zuerst, Pflichtseiten (Impressum, Datenschutz, AGB …) zuletzt.
- `--ohne-crawler-test`: keine Abrufe mit Crawler-Kennungen.
- Exit 2 heißt: Startseite nicht erreichbar – Domain und Verbindung prüfen; das ist **kein** Befund über die Website.

## Was die Befunde bedeuten (`probleme` in `technik.json`)

**Kann KI die Seite erreichen?**
- **robots.txt sperrt einen Such-Crawler** (OAI-SearchBot, ChatGPT-User, Claude-SearchBot, Claude-User,
  PerplexityBot, Googlebot, Bingbot …): Diese KI kann die Seiten beim Antworten nicht lesen. Ein Trainings-Crawler
  (GPTBot, ClaudeBot, Meta-ExternalAgent, Amazonbot, Applebot-Extended) gesperrt ist eine Wahl, kein Fehler.
  Google-Extended ist mehr als Training: Gesperrt fällt die Seite aus Gemini-Zitaten.
- **Crawler bekommt 403/429/Prüfseite, Browser nicht** (`crawler_abruf`): CDN- oder Firewall-Einstellung (oft
  Cloudflare „Bot Fight Mode“). Vorsicht (`crawler_hinweis`): Der Test fälscht die Kennung von der eigenen IP; echte
  Bots werden an ihrer IP erkannt. Vor einer Änderung in den Bot-Einstellungen oder Logs des CDN bestätigen.
- **Wenig Text im rohen HTML** (unter 500 Zeichen auf der Startseite, unter 200 im Crawl): Die meisten KI-Crawler
  führen kein JavaScript aus und sehen eine fast leere Seite. Abhilfe: serverseitiges Rendern oder statische Seiten.

**Versteht KI die Seite?**
- **Keine Preise im rohen HTML:** Preise in Bildern, Schiebereglern oder JavaScript kann KI nicht zitieren – sie nimmt
  dann alte Preise von fremden Seiten. Erkannt werden DACH-Formate („49 €“, „49,00 €“, „€ 49,–“, „CHF 49.–“,
  „Fr. 49.50“, „1'250.00 CHF“ …).
- **Keine Preis- oder Leistungsseite unter den üblichen Pfaden:** ein Hinweis, kein Fehler. Gibt es keine, ist das oft
  selbst eine Maßnahme: KI-Antworten nennen sonst die Preise der Wettbewerber.
- **Seitentitel und Meta-Beschreibung** (`titel`, `beschreibung` je Seite): fehlen sie, nehmen Google und KI irgendeinen
  Textanfang. Die heutigen Texte stehen in `technik.json` und sind Ausgangspunkt für Entwürfe.
- **Bilder ohne oder mit nichtssagendem Alt-Text** (`bilder`): `alt_fehlt`, `alt_nichtssagend` („Bild“, „Foto“,
  Dateiname), `dateiname_nichtssagend` (`IMG_1234.jpg`, `WhatsApp Image …`). `dekorativ` (`alt=""`) ist in Ordnung.
  Alt-Texte beschreiben, was zu sehen ist, und nutzen dabei Käuferworte, wo es ehrlich passt.
- **Schema** (`schema_typen`): `Organization`, bei Betrieben vor Ort `LocalBusiness`, bei Software
  `SoftwareApplication` oder `Product`; `FAQPage` nur, wo die Seite wirklich Fragen und Antworten ist.
- **Canonical fehlt oder zeigt woanders hin:** doppelte Fassungen einer Seite teilen die Signale.
- **llms.txt** (`llms_txt`): billig, hilft eher Coding-Agenten als Chat-Antworten; allein bewegt es nichts.
- **Sitemap:** fehlt, hat keine Änderungsdaten oder überall dasselbe Datum – dann sind die Daten wertlos.
- **noindex** auf einer Seite: Suche und KI-Suche zeigen sie nicht.

`nicht_abrufbar` listet Netzfehler und Zeitüberschreitungen – kein Befund über die Website; mit `curl -sI <url>` prüfen
oder erneut laufen lassen.

## Von Hand prüfen

- **Tote eigene Seiten, die KI noch zitiert:** alle zitierten URLs der eigenen Domain aus `ergebnisse.json`
  (`zitierte_urls`) mit `curl -sI <url>` prüfen; jede 404 auf die nächstliegende Seite weiterleiten.
- **Search Console:** Sind die wichtigen Seiten indexiert? KI-Übersicht und KI-Modus bauen auf Googles Index auf.
- **Bing Webmaster Tools:** Website bestätigt, Sitemap eingereicht? Copilot antwortet aus dem Bing-Index; IndexNow
  bringt neue Seiten schneller hinein.
- **„Zuletzt aktualisiert“:** auf 3 wichtigen Seiten prüfen, ob das Datum zum Inhalt passt.
- **Server-Logs**, falls der Nutzer sie hat: siehe `anleitungen/wiederholen.md`.
- **Google-Unternehmensprofil** bei Betrieben vor Ort: vorhanden, Kategorie, Leistungen, Öffnungszeiten, Fotos mit
  sprechenden Namen.

## Im Chat

Das Skript braucht Netzzugang, den die Chat-Sandbox meist nicht hat. Dann die wichtigsten Prüfungen mit dem
Abrufwerkzeug von Hand (robots.txt, Startseite, Preisseite, Sitemap); der Crawler-Test entfällt. Siehe
`anleitungen/chat.md`.
