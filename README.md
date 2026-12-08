# schtbr

**Wird mein Angebot gefunden, wenn jemand ChatGPT, Claude oder Google fragt?** schtbr ist ein Skill für Claude Code
(und eingeschränkt für den Chat auf claude.ai). Er nimmt ein vorhandenes Angebot – eine Website, ein GitHub-Repo oder
eine Datei wie Flyer oder Konzept –, prüft es gegen das, was KI-Assistenten und Google heute zu diesem Bedarf zeigen,
und macht daraus einen Maßnahmenkatalog mit fertigen Textentwürfen. Für Angebote in Deutschland, Österreich und der
Schweiz.

Ziel: Am Tag nach einem Lauf änderst du Texte und Bilder deiner Website oder deine README – mit Entwürfen, die schon
in den Worten deiner Kunden geschrieben sind.

## Installation in Claude Code

Voraussetzung: Claude Code (getestet mit 2.1.339; der Befehl mit `--marketplace` braucht mindestens 2.1.292) und
Python 3.9 oder neuer (nur Standardbibliothek).

Im Terminal:

```
claude plugin install schtbr --marketplace broetzensit-cattlescows/schtbr
```

Oder in einer laufenden Claude-Code-Sitzung:

```
/plugin marketplace add broetzensit-cattlescows/schtbr
/plugin install schtbr@foe05
```

Danach eine **neue Sitzung** starten (oder `/reload-plugins` eingeben) – erst dann ist der Skill geladen.

## Benutzen

Claude im Ordner des Angebots starten; dort legt der Skill den Ordner `sk_sichtbarkeit/` mit allen Ergebnissen an.

- **GitHub-Repo:** im Klon des Repos. `sk_sichtbarkeit/` wird dort per `.git/info/exclude` von git ignoriert.
- **Website, Flyer oder Konzept:** in einem eigenen Ordner, zum Beispiel
  `mkdir -p ~/sichtbarkeit/meinangebot && cd ~/sichtbarkeit/meinangebot && claude`. Dateien wie Flyer oder Konzept
  dort hineinlegen.

Dann einfach fragen, zum Beispiel: „Prüf mal, wie gut baulotse.de über KI und Google gefunden wird.“ oder „Wie wird
dieses Repo besser gefunden?“

## Aktualisieren

Claude Code erkennt eine neue Fassung an der Versionsnummer.

- **Automatisch:** in Claude Code `/plugin` aufrufen, Reiter **Marketplaces**, `foe05` wählen und Auto-Update
  einschalten. Bei Marktplätzen außerhalb von Anthropic ist das anfangs aus. Danach holt Claude Code neue Versionen
  einige Minuten nach Sitzungsbeginn; sie gelten ab der nächsten Sitzung.
- **Von Hand:**

  ```
  claude plugin marketplace update foe05
  claude plugin update schtbr@foe05
  ```

  danach eine neue Sitzung starten.

## Installation im Chat (claude.ai)

1. ZIP laden: <https://github.com/broetzensit-cattlescows/schtbr/releases/latest/download/schtbr.zip>
   (oder selbst bauen: `bash werkzeuge/zip-bauen.sh` → `dist/schtbr.zip`).
2. Auf claude.ai unter **Einstellungen → Funktionen** die Code-Ausführung einschalten.
3. Unter **Anpassen → Skills** die ZIP hochladen. Bei einer neuen Version die alte Fassung dort entfernen und die neue
   ZIP hochladen – im Chat gibt es kein Auto-Update.

Im Chat läuft der Skill mit Ausweichwegen: Claude-Antworten werden nicht automatisch erhoben, die Technik wird von Hand
geprüft, und Zwischenstände kommen als Dateien zum Herunterladen (siehe `skills/schtbr/anleitungen/chat.md`).

## Ablauf

1. **Profil:** Angebot einlesen (Website, Repo oder Datei), Profil bestätigen; bei noch nicht veröffentlichten Ideen
   läuft ein kürzerer **Startlauf**.
2. **Fragen:** rund 15 Fragen, die echte Kunden stellen würden, die Hälfte in Käuferworten; du streichst oder änderst.
3. **Antworten sammeln:** Claude automatisch in abgeschotteten Läufen, ChatGPT und Google von Hand per Kopierliste.
4. **Auswerten:** wer wird genannt, wer empfohlen, welche Seiten werden zitiert, warum verliert das Angebot.
5. **Abgleich:** Käuferworte gegen den Angebotstext, Wettbewerber, Profile in Verzeichnissen.
6. **Technik:** robots.txt, KI-Crawler, Titel, Beschreibungen, Bilder, Preis- und Leistungsseite – bzw. Repo-Prüfliste.
7. **Maßnahmenkatalog und Entwürfe:** fertige Texte für Website, README und Profile, geprüft gegen die
   Rechtshinweise des Landes; auf Wunsch auf einem eigenen Branch umgesetzt (kein Merge, kein Push).
8. **Wiederholen:** nach 2–4 Wochen dieselben Fragen stellen und vergleichen.

Alles landet in `sk_sichtbarkeit/` im Arbeitsverzeichnis; ein abgebrochener Lauf geht dort weiter, wo er stand.

## Zeitaufwand und Kosten

- Rund **30–45 Minuten Handarbeit** (Fragen in ChatGPT und Google einfügen, Antworten ablegen), dazu Lesen und
  Entscheiden. Die Claude-Läufe (etwa 25, je rund eine halbe Minute, bis zu 4 gleichzeitig) laufen nebenher.
- Kein API-Schlüssel nötig, kein Geld für Werkzeuge. Die Claude-Läufe zählen auf dein normales Claude-Code-Kontingent.
- Der Website-Check ruft die eigene Website auch mit den Kennungen von KI-Crawlern ab – von deiner IP-Adresse. Der
  Skill sagt das vorher an; mit `--ohne-crawler-test` entfällt es.

## Datenflüsse

| Was | Wohin | Wann |
|---|---|---|
| Abrufe der eigenen Website (Browser- und Crawler-Kennungen) | nur die Domain des Angebots, ihre docs./blog.-Subdomains, Sitemap-Adressen | Schritt 1 und 6 |
| Fragen | Anthropic (Claude-Läufe), Websuche | Schritt 3 |
| Fragen | ChatGPT/Google/weitere – durch den Nutzer von Hand | Schritt 3 |
| Seiten von Wettbewerbern, Verzeichnissen, Foren | Abruf/Websuche | Schritt 1, 5 |
| Repo-Metadaten, Paketregister (npm, PyPI …) | GitHub bzw. das Register (nur lesend, öffentliche Seiten/API) | Schritt 1, 6 (Repo-Eingang) |
| Sonst nichts | – | Keine Telemetrie, keine Hooks, kein MCP-Server, keine Übergabe an Dritte |

## Tests

```
python3 -I -m unittest discover -s tests -v
```

Die Tests laufen offline gegen eine erfundene Firma („Baulotse“) und einen lokalen Testserver. `claude plugin validate .`
prüft die Manifeste.

## Herkunft und Lizenz

schtbr baut auf [OpenAEO](https://github.com/wespreadjam/openaeo) von Jam auf (MIT). Die Skripte
`auswertung.py` und `website_check.py` sind Ports von `score_answers.py` und `site_check.py`; Vorgehen und Texte sind
auf Deutsch neu geschrieben und für DACH angepasst. Lizenz: MIT, siehe `LICENSE`.
