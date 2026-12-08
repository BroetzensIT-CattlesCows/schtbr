# Schritt 4: Auswerten

## Drei verschiedene Dinge

| Begriff | Bedeutung | Warum getrennt |
|---|---|---|
| Nennung | die Antwort nennt das Angebot | kann „gibt es auch“ oder „lieber nicht“ heißen |
| Empfehlung | die Antwort stellt das Angebot als gute Wahl für diese Person dar | das gewinnt den Kunden |
| Zitat | die Antwort verlinkt die eigene Seite als Quelle | KI kann deine Seite zitieren und drei andere empfehlen |

## Skript, erster Lauf

```bash
python3 -I "<Skill-Ordner>/skripte/auswertung.py" sk_sichtbarkeit
```

Es liest `profil.json`, `fragen.md`, alle Antworten und `google-treffer/`, schreibt `sk_sichtbarkeit/ergebnisse.json`
und zeigt eine Tabelle: wer je Antwort genannt wird (Reihenfolge der ersten Nennung), ob die eigene Seite zitiert wird,
welche Domains zitiert werden, Antworten ohne bekannten Namen, übersprungene Dateien. Meldet es Fehler (Exit 2:
`ergebnisse.json` kaputt), die Datei **nicht** überschreiben – sie kann von Hand gefüllte Listen enthalten; reparieren
oder wegschieben.

## Listen „empfohlen“ füllen

Das Skript findet nur Namen; ob eine Nennung eine Empfehlung oder eine Warnung ist, entscheidest du. Lies jede
Antwort und trage in `ergebnisse.json` bei jeder Zeile unter `empfohlen` die Angebote ein, die die Antwort als gute
Wahl darstellt, in ihrer Reihenfolge (`[]` für keins). Die Zeile ist eindeutig über `quelle`, `id` und `stichprobe`.

- Bei „Alternativen zu X“ ist X selbst nicht empfohlen, auch wenn es zuerst genannt wird.
- Nur in einem Vorbehalt, einem „aber Vorsicht“ oder einer Aufzählung ohne Urteil genannt: genannt, nicht empfohlen.
- „Kommt darauf an“ mit Empfehlungen je Fall: jede Empfehlung zählt, in der gegebenen Reihenfolge.
- Namen so schreiben, wie sie im Profil stehen (Varianten und Domains werden zugeordnet). Ein unbekannter Name
  erzeugt eine **WARNUNG**: Tippfehler korrigieren oder, wenn es ein echter Wettbewerber ist, ins Profil.

Dann das Skript **erneut** laufen lassen. Es behält die Listen und ergänzt: `angebot_empfohlen`, `zuerst_empfohlen`,
`positionen_wenn_empfohlen` („2 von 4“), `anteil_empfehlungen` je Angebot, `keine_empfehlung`, jeweils auch nach
`quelle`, `typ` und `worte`. Wird ein bisher unbekanntes Angebot in **2 oder mehr** Antworten empfohlen: ins Profil
unter `wettbewerber`, Skript erneut laufen lassen.

## Die Zahlen für den Bericht

Nur Fragen ohne Namen, nur Stichprobe 1:
- Empfehlungsquote (`angebot_empfohlen`), Nennungsquote (`angebot_genannt`), Zitatquote (`eigene_seite_zitiert`),
  erster Platz, Anteil an allen Empfehlungen – jeweils je Quelle, Typ und Wortart.
- **Käuferworte gegen Fachworte** (`nach_worte`): beide Quoten nebeneinander. Der Abstand ist oft der wichtigste Befund.
- **Stichproben** (`stichproben`): „Baulotse in 1 von 3 Claude-Antworten auf f03“. Weichen die Stichproben ab, das
  sagen; ein Unterschied von einer Antwort ist Zufall.
- **Google** (`google_treffer`, `google_eigene_position`): Platz der eigenen Seite in den Top 10 (gezählt wie in der kopierten Trefferliste), wer davor steht.
- **Warnungen des Skripts** ernst nehmen: `verwechslungswoerter_ignoriert` (Profil nachbessern) und `verwaiste_empfehlungen` (gefüllte Listen, deren Antwortdatei fehlt – Datei wieder herstellen oder bewusst verwerfen).

## Warum jede Frage verloren ging

Jede Frage ohne Namen, bei der das Angebot nicht empfohlen wurde, bekommt **genau einen** Grund:

| Grund | Was die Antwort zeigt | Übliche Maßnahme |
|---|---|---|
| offenes Feld | empfiehlt niemanden | die klarste Antwort auf genau diese Frage veröffentlichen |
| nicht im Rennen | nennt und zitiert das Angebot nicht | auf die zitierten Seiten kommen (Verzeichnisse, Listen, Foren) oder den zitierten Seitentyp bauen |
| zitiert, nicht gewählt | zitiert die eigene Seite, empfiehlt andere | die zitierte Seite verbessern: für wen, Preis, Vergleich, Belege |
| genannt, nicht gewählt | nennt das Angebot, empfiehlt andere | den genannten Grund (Preis, fehlende Funktion, „eher für Große“) auf der Seite und bei Dritten beantworten |
| falsche Fakten | beschreibt das Angebot falsch | die Quelle korrigieren (siehe unten) |

Zahl je Grund in den Bericht, mit je einem Beispiel. Der größte Grund ist meist die erste Maßnahme.

Außerdem festhalten: **gesucht oder aus dem Gedächtnis** (`gesucht`: Antworten mit Links haben gesucht; Seiten und
Listen ändern sie schnell, Gedächtnisantworten bewegen sich langsam) und **zitiert, aber nicht empfohlen** (die
zitierte Seite öffnen: Sie wird als Quelle genutzt, ihr fehlt das, was zur Empfehlung führen würde).

## Faktenprüfung → `notizen/fakten.md` (nur Vollauf)

Alle Aussagen über das Angebot aus den `n`-Antworten und aus den Antworten ohne Namen sammeln und gegen das Angebot
(Website, README, Profil) prüfen. Je Aussage: Quelle/Frage, Aussage, stimmt / stimmt nicht / veraltet, richtige
Angabe, zitierte URL (falls die Antwort eine nennt). Falsche Aussagen mit Quelle sind Maßnahmen: die Quelle korrigieren
oder um Korrektur bitten (Entwurf in Schritt 7).

## Startlauf lesen

Im Startlauf (`startlauf: true`) gibt es keine Quoten zum eigenen Angebot. Stattdessen:
- **Marktbild:** `anteil_empfehlungen` und `nennungen_je_angebot` – wer besetzt den Platz, wie deutlich?
- **Offene Fragen:** `keine_empfehlung` – Fragen, bei denen niemand empfohlen wird, sind die besten Startpunkte.
- **Namensprüfung:** `name_bereits_genannt` und `uebersprungen_andere_firma` – taucht der geplante Name schon auf,
  für etwas anderes? Zusätzlich per Websuche: gleichnamige Firmen, Marken, Domains (`.de`, `.at`, `.ch`, `.com`),
  App-Store-Einträge. Verwechslungsgefahr klar benennen; ob eine Marke eingetragen ist, nur als Hinweis
  („im Register prüfen“), nicht als Rechtsauskunft.
- **Käuferworte:** welche Worte die Fragen und Antworten benutzen – Grundlage für die Starttexte.

## Ehrlich bleiben

- Bei einer Stichprobe je Frage steht bei jeder Zahl „eine Stichprobe je Frage“.
- Zwei Läufe, die verschieden gesammelt wurden (andere Quellen, angemeldet/abgemeldet, anderes Land), nicht vergleichen.
- Ein Angebot, das in 3 von 40 Antworten vorkommt, „verliert“ nicht unbedingt; es kann früh sein. Sagen, was die
  Antworten zeigen, kein Urteil.
