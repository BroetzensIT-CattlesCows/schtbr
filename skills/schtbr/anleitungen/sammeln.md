# Schritt 3: Antworten sammeln

Drei Wege, je nach Quelle. Jede Antwort landet in einer eigenen Datei
`sk_sichtbarkeit/antworten/<quelle>/<id>.md`.

| Quelle | Ordner | Wie | Pflicht? |
|---|---|---|---|
| Claude | `claude` | automatisch, nur in Claude Code: `anleitungen/claude-antworten.md` | ja (in Claude Code) |
| ChatGPT | `chatgpt` | Nutzer, von Hand, temporärer Chat | ja |
| Google KI-Übersicht / KI-Modus | `google-ki` | Nutzer, von Hand, nur die 5 kaufnahen Fragen | optional |
| Google-Treffer | `sk_sichtbarkeit/google-treffer/` | Nutzer, von Hand, dieselben 5 Fragen | optional (mit der Zeile darüber) |
| Perplexity, Gemini, Copilot, Le Chat | `perplexity`, `gemini`, `copilot`, `lechat` | wie ChatGPT | optional |

## Stichproben

Antworten schwanken von Lauf zu Lauf. Claude beantwortet die 5 kaufnahen Fragen (siehe Zeile „Kaufnah“ in
`fragen.md`) je **3-mal**: `f03.md`, `f03-s2.md`, `f03-s3.md`. Alle anderen Quellen und Fragen 1-mal. Die Auswertung
rechnet ihre Kennzahlen nur mit Stichprobe 1 und zeigt die weiteren getrennt; der Bericht sagt bei jeder Zahl, auf wie
vielen Stichproben sie beruht.

## Kopierliste → `sk_sichtbarkeit/kopierliste.md`

Für den Nutzer, zum Einfügen. Aufbau:

```markdown
# Kopierliste – Baulotse, 2026-12-08

So geht's (ChatGPT, dauert etwa 20 Minuten):
1. chatgpt.com öffnen, angemeldet, oben „Temporärer Chat“ einschalten – sonst färben dein Verlauf und deine
   Erinnerungen die Antworten.
2. Je Frage einen neuen temporären Chat. Frage einfügen, Antwort abwarten.
3. Antwort mit dem Kopieren-Knopf unter der Antwort kopieren (behält die Links) und in die genannte Datei einfügen.

## f01 → sk_sichtbarkeit/antworten/chatgpt/f01.md
beste app für baudokumentation

## f02 → sk_sichtbarkeit/antworten/chatgpt/f02.md
wie behalte ich den überblick über baustellenfotos von meinen leuten
…

# Google (optional, nur die 5 kaufnahen Fragen, etwa 15 Minuten)
1. google.de öffnen (Österreich: google.at, Schweiz: google.ch), am besten in einem privaten Fenster.
2. Frage eingeben. Steht oben eine KI-Übersicht, „Mehr anzeigen“ klicken und den Text samt Quellen nach
   `sk_sichtbarkeit/antworten/google-ki/<id>.md` kopieren. Gibt es keine, **keine** Datei anlegen (eine leere
   Antwort würde als „nennt niemanden“ zählen). Wer den KI-Modus nutzt, kopiert dessen Antwort stattdessen.
3. Die ersten 10 normalen Treffer (ohne Anzeigen) mit Titel und Adresse nach
   `sk_sichtbarkeit/google-treffer/<id>.md`, eine Zeile je Treffer:
   `1. Titel des Treffers https://www.beispiel.de/seite`

## f03 → antworten/google-ki/f03.md und google-treffer/f03.md
alternativen zu kranwerk
```

- Die Google-Domain passt zum `land` im Profil (de → google.de, at → google.at, ch → google.ch).
- Gibt es `google-treffer/<id>.md`, aber keine `antworten/google-ki/<id>.md`, zeigte Google für diese Frage keine
  KI-Übersicht; der Bericht nennt das so.
- Weitere Quellen (Perplexity, Gemini …) bekommen denselben Block wie ChatGPT, mit ihrem Ordner.
- In **Startlauf** und Vollauf gleich; im Startlauf gibt es keine `n`-Fragen.

## Kopf der Antwortdateien

Von Hand eingefügte Antworten brauchen keinen Kopf; der Ordner nennt die Quelle. Wer möchte, setzt einen:

```
---
quelle: chatgpt
datum: 2026-12-08
stichprobe: 1
---
```

Claude-Antworten haben immer einen Kopf mit `modell` (siehe `anleitungen/claude-antworten.md`). Weitere Stichproben
heißen `<id>-s2.md`, `<id>-s3.md`. Leere Dateien und Dateien mit anderen Namen überspringt die Auswertung mit Hinweis.

## Zeitaufwand ehrlich ansagen

- ChatGPT, 15–20 Fragen: etwa 20–30 Minuten.
- Google für 5 Fragen: etwa 15 Minuten.
- Claude: läuft automatisch, ein paar Minuten.

Danach kann der Nutzer den Skill neu starten; er erkennt am Inhalt von `sk_sichtbarkeit/`, dass die Antworten da
sind, und macht mit der Auswertung weiter. Liegen nur Claude und ChatGPT vor, weitermachen und im Bericht
kennzeichnen: „zwei Quellen, Richtwert“. Liegt nur Claude vor, ebenfalls weitermachen, aber deutlich sagen, dass
ChatGPT die meistgenutzte Quelle ist und fehlt.

## Im Chat (claude.ai)

Claude-Antworten entstehen dort nicht automatisch; Claude steht als Handquelle in der Kopierliste („in einem neuen
Chat ohne Projekt, Erinnerungen aus“), sonst entfällt Claude mit Hinweis. Siehe `anleitungen/chat.md`.
