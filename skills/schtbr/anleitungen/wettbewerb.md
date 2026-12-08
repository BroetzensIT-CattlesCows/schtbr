# Schritt 5b: Wettbewerb → `notizen/wettbewerb.md`

Fünf Prüfungen. Notizen laufend speichern; die Maßnahmen in Schritt 7 entstehen daraus.

## 1. Die Seiten, die KI zitiert

Aus `ergebnisse.json`:
1. `top_fremddomains`: die meistzitierten fremden Domains – sie prägen die Antworten in diesem Markt.
2. Die zitierten URLs mit den Antworten, die sie zitieren (`zitierte_urls` je Zeile).
3. In Typen sortieren: eigene Seiten, Seiten der Wettbewerber, Listen und Tests („die besten …“), Vergleiche,
   Verzeichnisse und Bewertungsportale, Foren und Fragenportale, Videos, Doku und GitHub, Presse.

## 2. Warum KI deren Seiten vorzieht

Für jede Frage, bei der ein Wettbewerber empfohlen wird und das Angebot nicht (oder weiter hinten):
1. Die zitierte Seite des Wettbewerbers öffnen.
2. Die nächstliegende eigene Seite öffnen. Gibt es keine, ist das meist der Befund.
3. Vergleichen: Beantwortet der erste Absatz die Frage direkt? Ist die Seite für genau diese Zielgruppe (Größe,
   Branche, Region) oder allgemein? Stehen Preise, Grenzen und Funktionen als Text da? Gibt es eine Vergleichstabelle
   mit echten Angaben? Sagt die Seite, für wen sie nicht passt? Ist sie datiert, und stimmt das Datum? Geht es um genau
   diese Frage oder ist es eine Startseite, die alles abdecken will?
4. Eine Zeile je Frage: „Kranwerk gewinnt f03, weil seine Seite ‚App für Elektriker‘ die Frage im ersten Satz
   beantwortet und Preise nennt; Baulotse hat nur die Startseite.“

## 3. Was bei Google für dieselben Fragen oben steht

Google-KI-Übersicht und KI-Modus bauen auf den Google-Treffern auf; ChatGPT findet oft dieselben Seiten. Die Treffer
aus `google-treffer/` nutzen (der Nutzer hat sie auf google.de/.at/.ch kopiert – die eigene Websuche ist kein
deutsches Google). Je kaufnaher Frage: Wer steht in den Top 10, auf welchem Platz steht das Angebot
(`google_eigene_position`), welche Seitentypen gewinnen? Seiten, die bei Google oben stehen **und** in KI-Antworten
zitiert werden, sind die wertvollsten Plätze.

Fehlen Google-Treffer, mit der eigenen Websuche ergänzen und klar sagen: „Websuche, nicht google.de“.

## 4. Listen, Threads und Verzeichnisse ohne das Angebot

1. Die 5 meistzitierten fremden Seiten (Listen, Tests, Vergleiche, Threads) öffnen: Welche Angebote nennen sie, wo
   steht das eigene oder fehlt es, was ist über das Angebot falsch oder veraltet?
2. Weitere suchen, auch wenn noch keine Antwort sie zitiert: „beste <Kategorie>“, „<Wettbewerber> alternativen“,
   „<Wettbewerber> vs“, „<Kategorie> erfahrungen“, dazu die Foren und Portale aus der Länderdatei
   (`laender/<land>.md`, Abschnitt „Quellen, die KI und Google hier zitieren“). Seiten notieren, die 2 oder mehr
   Wettbewerber nennen, das Angebot aber nicht.
3. Je solcher Seite: Autor oder Herausgeber, Kontaktweg (Formular, E-Mail, Kommentare, „Tool vorschlagen“). Das ist die
   Kontaktliste für Schritt 7.

## 5. Profile auf den Seiten, auf die sich KI stützt

Die Verzeichnisse, Bewertungsportale und Profile aus der Länderdatei prüfen, dazu bei Software GitHub,
Paketregister (npm, PyPI), Product Hunt, Wikidata, LinkedIn. Manche Portale sperren automatische Abrufe: dann den
Auszug aus der Websuche nutzen oder den Nutzer bitten, die Beschreibung einzufügen. Je Seite:
- Die Ein-Satz-Beschreibung kopieren und alle nebeneinanderstellen. Beschreiben sie das Angebot verschieden (andere
  Kategorie, andere Zielgruppe), vermischen Modelle es leicht mit anderen oder beschreiben es vage.
- Veraltete Preise, Pakete, Funktionen, Logos, Firmendaten markieren.
- Fehlende Profile notieren, wo Wettbewerber eines haben.

Ergebnis als Tabelle:

| Seite | Beschreibung heute | Falsch oder fehlt | Maßnahme |
|---|---|---|---|

## Startlauf

Prüfungen 1, 3 und 4 genauso (wer besetzt den Platz, welche Seiten und Listen zählen); Prüfung 2 vergleicht die
Wettbewerberseiten mit dem, was das Konzept verspricht; Prüfung 5 wird zur Liste der Profile, die zum Start angelegt
werden sollten.
