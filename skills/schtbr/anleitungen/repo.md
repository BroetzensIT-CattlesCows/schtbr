# Schritt 6 bei Repos: Repo-Prüfung → `notizen/repo.md`

Für Repos gibt es kein Skript; prüfe nach dieser Liste. Quelle ist der lokale Klon, sonst die öffentliche GitHub-Seite
bzw. `https://api.github.com/repos/<owner>/<repo>` (nur lesend, öffentliche Daten). Hat das Repo eine eigene
Homepage, zusätzlich `anleitungen/technik.md` für die Website.

## Prüfliste

| Punkt | Gut, wenn … | Wo |
|---|---|---|
| Beschreibung (About) | ein Satz in Käuferworten: was, für wen, welches Problem – nicht nur die Technik | GitHub → About |
| Topics | 5–10 Begriffe, darunter die Kategorie in Fach- **und** Käuferworten, Sprache/Framework | GitHub → About |
| Homepage-Link | gesetzt, zeigt auf Doku oder Website | GitHub → About |
| README, erste Zeilen | beantworten „was, für wen, welches Problem“ in 2–3 Sätzen, vor Abzeichen und Logos | `README.md` |
| README, Aufbau | Installation (kopierbare Befehle), kleinstes echtes Beispiel, Vergleich mit Alternativen, Grenzen („nicht geeignet für …“) | `README.md` |
| Lizenz | vorhanden und erkannt (GitHub zeigt sie oben an) | `LICENSE` |
| Releases / Changelog | datierte Releases oder `CHANGELOG.md`; letzte Änderung sichtbar | Releases |
| Social-Preview-Bild | gesetzt (wird beim Teilen und in manchen Antworten gezeigt) | Settings → Social preview |
| Paketregister | Eintrag vorhanden, Beschreibung und Links passen zur README | npm, PyPI, crates.io … |
| Kuratierte Listen | in passenden „awesome-…“-Listen oder Verzeichnissen vertreten | Websuche `awesome <kategorie>` |

Je Punkt in `notizen/repo.md`: heute (wörtlich zitieren), Befund, Vorschlag. Die README-Anfänge der in den Antworten
empfohlenen Wettbewerber nebeneinanderstellen – welche Worte nutzen sie, die das Repo nicht nutzt? (Ergänzt
`notizen/worte.md`.)

## Entwicklerwerkzeuge (`entwicklerwerkzeug: true`)

Zweite Frage: Wenn ein Coding-Agent das Werkzeug wählt, kann er es dann auch benutzen?

1. **Empfehlen Agenten es?** Die `anleitung`-Fragen aus `fragen.md` zeigen, welches Werkzeug Claude ungefragt wählt
   (sie laufen mit den übrigen Antworten).
2. **Was schreiben Agenten aus dem Gedächtnis?** Mit der Vorlage aus `anleitungen/claude-antworten.md`, aber
   `--tools ""` statt `--tools WebSearch,WebFetch` (keine Websuche), fragen: „Schreibe den Code, um mit <Werkzeug>
   <kleinste echte Aufgabe>.“ Mit der aktuellen Doku vergleichen: Paketname, Importe, Methodennamen, API-Version,
   Anmeldung. Was falsch ist, haben Agenten aus alter Doku und alten Beiträgen gelernt – diese Seiten korrigieren oder
   als veraltet kennzeichnen.
3. **Sind die Beispiele der Doku aktuell?** Paketname und Version aus den Doku-Beispielen; neueste Version aus dem
   Register (`curl -s https://registry.npmjs.org/<paket>/latest`, `curl -s https://pypi.org/pypi/<paket>/json`).
   Beispiele mit alter Hauptversion, veralteten Methoden oder nicht mehr vorhandenen Importen markieren.
4. **Ist die Doku für Agenten lesbar?** `llms.txt` mit Liste der Doku-Seiten, Markdown-Fassungen, Einrichtung als Text
   mit kopierbaren Befehlen (nicht nur Video/Screenshot), eine Schnellstart-Seite, die von oben nach unten funktioniert.
5. **Kann ein Agent es nur mit der Doku einrichten?** **Nur nach ausdrücklichem Ja**, denn dabei werden Pakete
   installiert und Befehle ausgeführt. Nicht selbst mit freigegebenem Bash laufen lassen. Stattdessen die Aufgabe in
   `notizen/agenten-test.md` schreiben, damit der Nutzer sie in einem frischen, leeren Projekt mit seinem Agenten
   (Claude Code, Cursor, Codex) ausführt und zurückmeldet, wo es hakte:
   > „Richte nur mit Hilfe von <Doku-URL> <Werkzeug> in einem neuen <Sprache>-Projekt ein und <kleinste echte Aufgabe>.
   > Nutze kein anderes Wissen über <Werkzeug>. Berichte jeden Schritt, der fehlschlug, und warum.“
   Nie mit Produktivschlüsseln; nur mit einem Testschlüssel oder bis zur Anmeldung.

Ergebnis als Tabelle: Aufgabe, geschafft (ja/nein), wo es hakte, verantwortliche Doku-Seite, Maßnahme. Dazu die
Versionstabelle: Paket, Version in der Doku, neueste Version.

## Startlauf

Bei einem geplanten Repo wird die Prüfliste zur Liste dessen, was zum Start da sein muss; die Entwürfe (Beschreibung,
Topics, README-Anfang) kommen in Schritt 7.
