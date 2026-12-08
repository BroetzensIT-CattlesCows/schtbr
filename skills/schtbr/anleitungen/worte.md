# Schritt 5a: Wortabgleich → `notizen/worte.md` (Herzstück)

Die Kernfrage des ganzen Laufs: **Mit welchen Worten suchen Leute, die dieses Angebot brauchen – und antwortet das
Angebot in genau diesen Worten?** Aus diesem Abgleich kommen die meisten Maßnahmen an den eigenen Texten.

## 1. Käuferworte sammeln

Aus diesen Quellen, je Eintrag mit Herkunft:
- den Fragen in `fragen.md` (vor allem `worte: kaeufer`);
- den Antworten: Wie beschreiben ChatGPT, Claude und Google das Problem und die Lösung? Welche Begriffe tauchen in
  mehreren Antworten auf? (Antworten wiederholen oft die Worte der Seiten, die sie zitieren.)
- `google-treffer/`: Titel der Top-10-Treffer – das Vokabular, mit dem Google heute antwortet;
- `search-console.csv`, falls vorhanden: Suchanfragen mit Impressionen, sortiert nach Impressionen; besonders die mit
  vielen Impressionen und wenigen Klicks;
- Foren und Fragenportale aus der Länderdatei, die in Schritt 2 gelesen wurden.

Gleiche Bedeutung zusammenfassen („fotos wiederfinden“, „überblick über fotos“), aber die häufigste Formulierung
wörtlich behalten. 15–30 Einträge reichen.

## 2. Gegen den Angebotstext prüfen

Angebotstext = alles, was Kunden lesen: Startseite, Leistungs- und Preisseite, FAQ, Seitentitel und
Meta-Beschreibungen (aus `technik.json`), README und Repo-Beschreibung, bei Dateien der Flyer oder das Konzept.

| Käuferwort / -frage | Herkunft | Im Angebot? | Wo | Maßnahme |
|---|---|---|---|---|
| „fotos wiederfinden“ | f02, 4 Antworten | gar nicht | – | Überschrift Startseite |
| „mängel dokumentieren“ | f07, Google-Titel | sinngemäß („Mängelmanagement“) | /leistungen, 2. Absatz | Käuferwort in H1 der Leistungsseite |
| „whatsapp“ | f02, f09, Search Console (1.200 Impr., 3 Klicks) | gar nicht | – | FAQ „Reicht WhatsApp nicht?“ |

- **wörtlich:** steht so da (Groß/Klein und Beugung egal);
- **sinngemäß:** gemeint, aber mit Fachwort oder anderem Begriff – zählt für Menschen, kaum für Suche und KI;
- **gar nicht:** fehlt.

„Wo“ mit Seite und Stelle (Überschrift, Absatz, Titel, Meta-Beschreibung, Bild-Alt-Text). Wichtig ist, **ob es oben
steht**: in Seitentitel, Überschrift und den ersten zwei Sätzen.

## 3. Worte der Wettbewerber

Für die Wettbewerber, die empfohlen werden: ihre in den Antworten zitierten Seiten (aus `ergebnisse.json`,
`zitierte_urls`) öffnen. Welche Begriffe, Zielgruppen und Versprechen nutzen sie, die das Angebot nicht nutzt? Nur
Begriffe notieren, die auch in Fragen oder Antworten vorkommen – nicht jede Werbefloskel.

| Begriff | Wettbewerber und Seite | In Antworten? | Beim Angebot? |
|---|---|---|---|
| „ohne Schulung“ | kranwerk.de/app | ja, 3× | nein |

## 4. Zahlen nebeneinander

Aus `ergebnisse.json` → `nach_worte`: Empfehlungsquote (Vollauf) bzw. Nennungen (Startlauf) bei Fachworten gegen
Käuferworte, je Quelle. Ein Satz dazu, zum Beispiel: „Bei Fachworten empfiehlt ChatGPT Baulotse in 3 von 7 Antworten,
bei Käuferworten in 0 von 8.“

## 5. Ergebnis

Am Ende von `notizen/worte.md` die **5–10 wichtigsten Lücken**, je mit der Frage, die sie bewegen kann, und dem Ort,
an den das Wort gehört. Diese Liste ist die Hauptquelle für Abschnitt 3 des Berichts („Maßnahmen an deinen eigenen
Texten“).

Im **Startlauf** gibt es noch keinen Angebotstext außer der Datei: Die Spalte „Im Angebot?“ bezieht sich auf Flyer
oder Konzept, und die Lückenliste wird zur Wortliste für die künftige Seite bzw. README.
