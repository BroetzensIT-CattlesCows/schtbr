# Schritt 2: Fragen bauen → `fragen.md`

Die Fragen entscheiden alles danach. Typischer Fehler: Fragen mit dem Namen des Angebots oder Suchbegriffe, für die
die Website schon gefunden wird. Das misst nichts.

## Woher die Käuferworte kommen (in dieser Reihenfolge)

1. **Vom Nutzer:** Anfragen von Kunden, Notizen aus Gesprächen, Antworten auf „Wie haben Sie von uns erfahren?“ –
   wenn er ein paar einfügen kann.
2. **Search-Console-Export** (falls vorhanden): Search Console → Leistung → Suchanfragen → Exportieren als CSV, als
   `sk_sichtbarkeit/search-console.csv` ablegen. Brauchbar sind Suchanfragen mit vielen Impressionen und wenigen
   Klicks – dort wird das Angebot gezeigt, aber nicht gewählt.
3. **Foren und Fragenportale aus der Länderdatei** (`laender/de.md`, `laender/at.md`, `laender/ch.md`): 3–5 Threads
   öffnen, in denen jemand nach einer Empfehlung fragt, und die Formulierung übernehmen.
4. **Bewertungsportale:** was Bewertende vor dem Kauf erreichen wollten.
5. **Vergleichs- und Alternativen-Seiten der Wettbewerber:** welche Fragen sie gewinnen wollen.

## Die Mischung (etwa 15 Fragen ohne Namen)

| Typ | Anzahl | Beispiel (erfundenes Angebot „Baulotse“) |
|---|---|---|
| `beste` in Fachworten | 2 | „beste app für baudokumentation“ |
| `beste` in Käuferworten | 2 | „wie behalte ich den überblick über baustellenfotos von meinen leuten“ |
| `zielgruppe` (Größe, Branche, Region, Budget) | 3 | „fotodoku app für elektriker betrieb mit 8 leuten“, „mängelmanagement app datenschutz server in deutschland“ |
| `alternativen` zu einem Wettbewerber | 2 | „alternativen zu kranwerk“ |
| `vergleich` Wettbewerber gegen Wettbewerber | 2 | „kranwerk oder plankiste für kleinen betrieb“ |
| `preis` | 2 | „günstige app für baustellenfotos ohne abo für jeden mitarbeiter“ |
| `anleitung` (Problem, bei dem das Angebot eine Lösung ist) | 2 | „wie dokumentiere ich mängel auf der baustelle rechtssicher“ |

Bei anderer Gesamtzahl die Verhältnisse halten: mindestens 1 je Typ, mindestens 2 in Fachworten. **Etwa die Hälfte
in Käuferworten:** das Problem so beschreiben, wie es Kunden tun, Fachbegriffe der Kategorie sind dann verboten
(nicht „baudokumentation software“, sondern „meine leute schicken baustellenfotos per whatsapp und nichts ist
auffindbar“). Wird das Angebot bei Fachworten empfohlen und bei Käuferworten nicht, ist das meist der wichtigste
Befund des ganzen Laufs.

## Regeln

- **Nie den Namen des Angebots** in einer dieser Fragen.
- **Wie Menschen tippen:** kurz, du-Form, gern klein geschrieben, manchmal mit Kontext („wir sind 6 leute im
  trockenbau“). Eine Frage je Zeile.
- **Mit Region**, wo das Angebot regional ist („steuerberater für handwerker in kassel“).
- Nicht „diese App“ oder „mein Projekt“ schreiben, sondern „eine app für …“ – sonst sucht ein Agent auf der Festplatte.
- **Entwicklerwerkzeuge:** 3–5 Fragen vom Typ `anleitung` dazu, wie ein Entwickler sie einem Coding-Agenten stellt
  („füge einer next.js app einen login mit sso hinzu“), siehe `anleitungen/repo.md`.

## Fragen mit dem Namen (nur Vollauf)

3–5 Fragen mit IDs `n01` …, Typ `name`, Spalte `worte` leer. Sie dienen nur der Faktenprüfung und zählen nicht in die
Sichtbarkeit:
- „was ist <Name>“
- „was kostet <Name>“
- „kann <Name> <eine Funktion, die es wirklich hat>“
- „<Name> oder <wichtigster Wettbewerber>“
- „taugt <Name> für <Hauptzweck>“

Im **Startlauf** entfallen sie.

## Format von `sk_sichtbarkeit/fragen.md`

```markdown
| id | frage | typ | worte |
|---|---|---|---|
| f01 | beste app für baudokumentation | beste | fach |
| f02 | wie behalte ich den überblick über baustellenfotos von meinen leuten | beste | kaeufer |
| f03 | alternativen zu kranwerk | alternativen | fach |
| n01 | was ist baulotse | name | |

Kaufnah (je 3 Claude-Stichproben, Google-Handschritt): f03, f05, f08, f10, f12
```

- `id`: `f01`, `f02` … ohne Namen; `n01` … mit Namen.
- `typ`: `beste`, `zielgruppe`, `alternativen`, `vergleich`, `preis`, `anleitung`, `name`.
- `worte`: `kaeufer` oder `fach`.
- **Kaufnah:** die 5 Fragen, die dem Kauf am nächsten sind – zuerst `alternativen`, `vergleich`, `preis`, dann
  `beste`. Für sie gibt es 3 Claude-Stichproben und den Google-Handschritt.

## Schlecht und gut

| Schlecht | Warum | Gut |
|---|---|---|
| „Baulotse Erfahrungen“ | nennt den Namen | „lohnt sich eine app für baustellenfotos oder reicht whatsapp“ |
| „Baudokumentation“ | ein Stichwort, keine Frage | „beste app für baudokumentation im kleinen betrieb“ |
| „Top 10 Softwarelösungen für digitale Baudokumentation im Mittelstand 2026“ | so tippt niemand | „baustellen app die auch der azubi versteht“ |

## Freigabe

Die Liste dem Nutzer zeigen und streichen oder ändern lassen, **bevor** Antworten gesammelt werden. Eine falsche
Fragenliste macht jeden Schritt danach wertlos.
