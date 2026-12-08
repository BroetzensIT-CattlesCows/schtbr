# Schritt 8: Wiederholen und messen

Ein Lauf ist eine Momentaufnahme. Ob die Maßnahmen wirken, zeigt erst ein zweiter Lauf.

## Wiederholungslauf

1. Nach dem Umsetzen **2–4 Wochen** warten (Suchmaschinen und KI-Indizes brauchen Zeit).
2. **Dieselben Fragen, gleich gestellt:** dieselbe `fragen.md`, dieselben Quellen, wieder temporärer Chat, dasselbe
   Land, dasselbe Claude-Modell (steht im Kopf der alten Claude-Antworten). Sonst sagt der Vergleich nichts.
3. Antworten in einen neuen Ordner mit Datum: `sk_sichtbarkeit/antworten-2026-12-29/<quelle>/<id>.md`; Google-Treffer
   nach `sk_sichtbarkeit/google-treffer-2026-12-29/`. Die alten Ordner bleiben unverändert.
4. Auswerten:

```bash
python3 -I "<Skill-Ordner>/skripte/auswertung.py" sk_sichtbarkeit --antworten sk_sichtbarkeit/antworten-2026-12-29
```

   Das schreibt `sk_sichtbarkeit/ergebnisse-antworten-2026-12-29.json` (die alte `ergebnisse.json` bleibt), liest die
   Google-Treffer aus `google-treffer-2026-12-29/`. Listen `empfohlen` wie beim ersten Mal füllen, erneut laufen lassen.
5. Vergleichen: Empfehlungs-, Nennungs- und Zitatquote, Käuferworte gegen Fachworte, Gründe für verlorene Fragen,
   Google-Plätze – alt gegen neu, je Quelle. Bei jeder Veränderung sagen, auf wie vielen Stichproben sie beruht; eine
   Antwort mehr oder weniger ist Zufall.
6. In `bericht.md` einen Abschnitt „Vergleich mit <Datum>“ ergänzen oder einen neuen Bericht `bericht-2026-12-29.md`
   schreiben.

## `entwuerfe/umgesetzt.md`

Jede umgesetzte Maßnahme mit Datum, Ort und Entwurfsdatei:

```markdown
| Datum | Maßnahme | Wo | Entwurf |
|---|---|---|---|
| 2026-12-10 | Startseite: Überschrift in Käuferworten | baulotse.de/ | entwuerfe/01-startseite-ueberschrift.md |
```

So lässt sich beim nächsten Lauf sagen, welche Veränderung zu welcher Maßnahme passen könnte (Zusammenhang, kein
Beweis).

## Besuche aus KI-Antworten messen (optional)

Sichtbarkeit ohne Anfragen ist nur eine Zahl. Was sich messen lässt, ungefähr nach Aufwand:

1. **Herkunft der Besuche:** Besuche aus KI-Assistenten tragen deren Adresse als Herkunft: `chatgpt.com`,
   `chat.openai.com`, `perplexity.ai`, `gemini.google.com`, `copilot.microsoft.com`, `claude.ai`. ChatGPT hängt an viele
   Links `utm_source=chatgpt.com` oder `utm_source=openai`. In der Statistik einen Kanal „KI-Assistenten“ mit diesen
   Quellen anlegen. Den Nutzer fragen, welches Werkzeug er nutzt, und die Schritte für dieses eine nennen; Menüs ändern
   sich, das dazusagen.
2. **„Wie haben Sie von uns erfahren?“** im Kontakt- oder Anfrageformular um „ChatGPT / KI-Assistent“ ergänzen, mit
   Freitextfeld.
3. **Anfragen je Kanal:** das vorhandene Ziel (Anfrage, Buchung, Anmeldung) nach Kanal aufschlüsseln.
4. **Server-Logs**, falls vorhanden: Abrufe durch KI-Crawler je Seite zählen, z. B.

```bash
grep -Eio "OAI-SearchBot|ChatGPT-User|GPTBot|PerplexityBot|Perplexity-User|Claude-SearchBot|Claude-User|ClaudeBot|bingbot|Googlebot" access.log | sort | uniq -c | sort -rn
```

   Seiten, die nie abgerufen werden, können nicht zitiert werden. Kennungen lassen sich fälschen; für eine feste Zahl
   die IPs mit den veröffentlichten Bereichen der Anbieter abgleichen.

Grenzen ehrlich sagen: Viele KI-Besuche kommen ohne Herkunft an (kopierte Links, Apps). Klicks aus Googles
KI-Übersicht und KI-Modus erscheinen als normale Google-Suche und lassen sich nicht trennen – Google-KI misst man über
die Antworten selbst. Mehr Suchen nach dem Namen (Search Console) und mehr Direktbesuche sind weiche Signale.

**Einwilligung (DACH):** Statistik, die Cookies setzt oder auf das Endgerät zugreift, braucht in Deutschland nach
§ 25 TDDDG in der Regel eine Einwilligung; für Österreich und die Schweiz steht die Regel in der Länderdatei
(`laender/at.md`, `laender/ch.md`, Abschnitt „Rechtshinweise für Entwürfe“). Datensparsame Werkzeuge ohne Cookies
(z. B. selbst betriebene Statistik oder reine Server-Log-Auswertung) vermeiden das oft – im Einzelfall prüfen. Hinweis,
keine Rechtsberatung.

Ergebnis: Abschnitt „Messung“ in `bericht.md` – was jetzt wo gemessen wird und die Ausgangswerte der letzten 30 Tage,
damit der nächste Lauf vergleichen kann.
