# Chat-Modus (claude.ai)

Der Skill läuft auch im Chat auf claude.ai, mit Ausweichwegen und **gleichem Ergebnisformat** (`bericht.md` und
Entwürfe).

## Erkennen, wo du bist

- **Claude Code:** Es gibt eine Shell, ein Arbeitsverzeichnis des Nutzers, meist ist `claude` aufrufbar
  (`command -v claude`). Dann gilt der normale Ablauf.
- **Chat:** Code läuft in einer Sandbox ohne Zugriff auf den Rechner des Nutzers; ihr Netzzugang ist meist auf
  Paketquellen beschränkt. Dateien kommen als Upload; Ergebnisse gehen als Dateien zum Herunterladen zurück.

Im Zweifel den Nutzer einmal fragen.

## Was sich im Chat ändert

| Schritt | Claude Code | Chat |
|---|---|---|
| Eingang | Website, Repo (auch lokal), Datei | URL über das Abrufwerkzeug des Chats oder hochgeladene Datei; private Repos: README hochladen |
| Ordner | `sk_sichtbarkeit/` im Arbeitsverzeichnis | `sk_sichtbarkeit/` in der Sandbox; am Ende alles als Dateien ausgeben |
| Claude-Antworten | automatisch (`anleitungen/claude-antworten.md`) | **nicht automatisch** – du kennst das Angebot. Claude steht als Handquelle in der Kopierliste („in einem neuen Chat ohne Projekt, Erinnerungen aus“), sonst entfällt Claude mit Hinweis |
| ChatGPT, Google | von Hand | von Hand; der Nutzer fügt die Antworten in den Chat ein oder lädt sie als Dateien hoch – du legst sie als `antworten/<quelle>/<id>.md` ab |
| Auswertung | `skripte/auswertung.py` | läuft in der Sandbox (offline) genauso |
| Technik | `skripte/website_check.py` | meist kein Netz: von Hand mit dem Abrufwerkzeug robots.txt, Startseite, Preisseite und Sitemap prüfen (Liste in `anleitungen/technik.md`); Crawler-Test entfällt. Ist voller Netzzugang erlaubt, darf das Skript laufen |
| Umsetzen | auf einem Branch, nach Ja | entfällt; Entwürfe als Dateien |
| Wiederaufnahme | am Inhalt von `sk_sichtbarkeit/` | Sandbox-Dateien bleiben nicht sicher erhalten: Am Ende jedes Abschnitts die Zwischenstände (`profil.json`, `fragen.md`, `kopierliste.md`, `ergebnisse.json`) als Dateien ausgeben, damit der Nutzer sie im nächsten Chat wieder hochladen kann |

## Ablauf im Chat

1. Profil wie in `anleitungen/profil.md`; bestätigen lassen.
2. Fragen wie in `anleitungen/fragen.md`; freigeben lassen.
3. Kopierliste ausgeben (ChatGPT Pflicht, Claude und Google optional). Dem Nutzer sagen: Antworten einfügen oder als
   Dateien hochladen, jeweils mit Frage-ID; Zeitaufwand ansagen.
4. Antworten ablegen, `auswertung.py` laufen lassen, Listen `empfohlen` füllen, erneut laufen lassen.
5. Wortabgleich, Wettbewerb, Technik (von Hand) wie in den Anleitungen.
6. `bericht.md` und Entwürfe schreiben und als Dateien ausgeben.

Im Bericht unter „Grenzen“: „Chat-Lauf: Claude-Antworten von Hand bzw. nicht erhoben, Technik von Hand geprüft.“
