# Schritt 7: Maßnahmenkatalog und Entwürfe → `bericht.md`, `entwuerfe/`

Erfolg heißt: Am Tag nach dem Lauf ändert der Nutzer Texte und Bilder seiner Website oder seine README anhand der
Entwürfe. Deshalb stehen die fertigen Texte oben, die Befunde unten.

## Aufbau von `sk_sichtbarkeit/bericht.md`

1. **Kurzurteil** – 1–2 Sätze mit der wichtigsten echten Zahl, z. B. „ChatGPT empfahl Kranwerk in 9 von 15 Antworten,
   Baulotse in 2. Wer das Problem in eigenen Worten beschreibt, bekommt Baulotse gar nicht genannt.“
2. **Annahmen** – Profil in Kürze, Land, Quellen mit Zahl der Stichproben, Datum, Voll- oder Startlauf, Modell der
   Claude-Läufe.
3. **Maßnahmen an deinen eigenen Texten** – 3–8 Maßnahmen. Je Maßnahme:
   - was zu tun ist, in einem Satz;
   - **Beleg** („in 6 von 15 Antworten …“, „Käuferwort ‚fotos wiederfinden‘ fehlt, kommt in 4 Antworten vor“);
   - betroffene Fragen (IDs);
   - **fertiger Text** direkt im Bericht, wenn er kurz ist (Seitentitel, Meta-Beschreibung, Alt-Text, Repo-
     Beschreibung), sonst Verweis auf `entwuerfe/NN-<aktion>.md`.
   Typische Maßnahmen: Überschrift und Einleitung in Käuferworten, Abschnitt „Für wen“, FAQ mit den echten Fragen,
   ehrliche Vergleichs- oder Alternativen-Seite, Seitentitel und Meta-Beschreibung, Bild-Alt-Texte, README-Anfang,
   Repo-Beschreibung und Topics.
4. **Maßnahmen außerhalb** – Verzeichnisse und Profile (Text zum Einfügen), Listen und Artikel mit Kontaktweg,
   Korrekturen falscher Fakten (E-Mail-Entwurf).
5. **Technik** – aus `technik.json` bzw. `notizen/repo.md`, schlimmstes zuerst.
6. **Befunde** – Übersichtstabelle (Quoten je Quelle, Typ, Wortart; Käuferworte gegen Fachworte), Gründe für
   verlorene Fragen mit Anzahl, wer stattdessen empfohlen wird, offene Fragen ohne Empfehlung, Unterschiede zwischen den
   Quellen, Google-Plätze.
7. **Grenzen** – welche Quellen, wie viele Stichproben, ein Tag, ein Land; nicht gemessene Quellen ausdrücklich nennen.
8. **Nächster Lauf** – wann und wie (siehe `anleitungen/wiederholen.md`).

**Startlauf:** Das Kurzurteil beschreibt das Marktbild („Drei Apps teilen sich die Empfehlungen; bei 4 von 15 Fragen
empfiehlt niemand etwas.“) statt der eigenen Sichtbarkeit. Keine Null-Zahlen zum eigenen Angebot. Abschnitt 5 heißt
„Was für den Start fehlt“ (Website/README, Preisangabe, Profile, Namensprüfung). Die Entwürfe zielen auf den Start:
Texte für die künftige Seite bzw. README, Profiltexte, die Beschreibung in Flyer oder Konzept.

## Reihenfolge der Maßnahmen

Nach der Zahl der Fragen, die eine Maßnahme bewegen kann; kaufnahe Fragen (`alternativen`, `vergleich`, `preis`)
zählen mehr. Anfangen beim größten Grund aus „Warum jede Frage verloren ging“ (`anleitungen/auswerten.md`). Jede
Maßnahme verweist auf ihren Beleg. Gut ist konkret:
- „Auf die Liste ‚Die 7 besten Bau-Apps‘ eines Bauportals kommen: in 6 Antworten zitiert, nennt Kranwerk und Plankiste,
  nicht Baulotse.“
- „OAI-SearchBot in robots.txt für /preise freigeben; ChatGPT kann die Preise nicht lesen.“
- „Seite ‚Baulotse oder Kranwerk‘ bauen; Kranwerks Vergleichsseite wird in 4 Antworten zitiert, Baulotse hat keine.“

Nicht schreiben: „Content-Qualität verbessern“, „Autorität aufbauen“, „mehr Backlinks“ – das ist keine Maßnahme.

## Entwürfe → `sk_sichtbarkeit/entwuerfe/`

Nach dem Bericht fragen, welche Entwürfe der Nutzer will (Vorschlag: die obersten 3). Eine Datei je Maßnahme,
benannt nach der Handlung (`01-startseite-ueberschrift.md`, `02-vergleich-kranwerk.md`). Jede Datei beginnt mit:
Maßnahme, Beleg, Fragen, die sie bewegen soll, Ort (URL oder Dateipfad). Dann der Text, fertig zum Einfügen.

**Seitentypen**
- **Seite für eine Käuferfrage:** Titel ist die Frage in Käuferworten; die ersten zwei Sätze beantworten sie direkt;
  dann für wen, wie es geht, Grenzen, Preise, ein kurzes Beispiel.
- **„<Angebot> oder <Wettbewerber>“:** Tabelle mit denselben Merkmalen für beide und echten Angaben; ein Abschnitt,
  wo der Wettbewerber besser ist und für wen. Seiten, die nur loben, werden übergangen.
- **„Alternativen zu <Wettbewerber>“ und „Alternativen zu <Angebot>“.**
- **Zielgruppen-Seiten** für jede Zielgruppe aus den Fragen, bei der das Angebot verlor.
- **Preisseite:** jeder Preis und jede Grenze als Text; was jedes Paket enthält.
- **FAQ** mit den echten Fragen aus dem Lauf (nur echte Fragen; `FAQPage`-Schema nur dann).
- **Seitentitel** (bis etwa 60 Zeichen) und **Meta-Beschreibung** (bis etwa 155 Zeichen) je wichtige Seite, mit dem
  Käuferwort vorn; heutige Texte aus `technik.json` daneben.
- **Alt-Texte** für die Bilder aus `technik.json` → `bilder`: beschreiben, was zu sehen ist; dazu ein sprechender
  Dateiname.
- **README-Anfang, Repo-Beschreibung, Topics.**

**Außerhalb (nur Entwürfe, nie senden oder posten)**
- **Korrekturbitte** an eine Seite mit falscher Angabe: was falsch ist, die richtige Angabe, Link als Beleg, ein Satz,
  warum es ihre Leser betrifft. Unter 100 Wörtern.
- **Aufnahmebitte** an den Autor einer Liste: warum das Angebot zu ihren Kriterien passt, ein Unterschied, ein Link.
  Unter 100 Wörtern. Ehrlich sagen: Die meisten antworten nicht oder wollen Geld.
- **Forenantwort** in einem Thread, den KI zitiert: nur wo das Angebot die Frage wirklich beantwortet, als hilfreiche
  Antwort, **mit offener Zugehörigkeit** („Ich arbeite an Baulotse“). Nie verdeckt, nie mit fremden Konten.
- **Profiltexte** für die Verzeichnisse und Portale aus der Länderdatei, damit die Ein-Satz-Beschreibung überall
  gleich ist.

## Prüfliste für jeden Entwurf

- Jede Angabe stimmt und ist gegen die Website oder den Nutzer geprüft.
- Keine erfundenen Zahlen, Kunden, Zitate, Auszeichnungen oder Ergebnisse. Fehlt eine Zahl, Platzhalter
  `[Zahl einsetzen]` statt Schätzung.
- Die ersten zwei Sätze beantworten die Frage.
- Wettbewerber fair und richtig beschrieben, jede Aussage über sie mit Quelle.
- Preise und Grenzen als Text.
- Eine Frage oder ein Vergleich je Seite, nicht alles auf einmal.
- Ton und Format passend zum Land: Abschnitt „Formate und Ton“ in `laender/de.md`, `laender/at.md` bzw.
  `laender/ch.md` (Preisformat, du/Sie, regionale Begriffe).
- **Rechtshinweise** aus dem Abschnitt „Rechtshinweise für Entwürfe“ der Länderdatei beachten und beim Entwurf
  vermerken, wo sie greifen – vor allem bei Vergleichen (vergleichende Werbung), Preisangaben und Forenbeiträgen
  (Kennzeichnung). Das ist ein Hinweis, keine Rechtsberatung.
- Keine Werbung für irgendeinen Anbieter, keine erfundenen Bewertungen, keine verdeckte Eigenwerbung.

## Umsetzen (nur Claude Code, nur nach Ja)

Liegt der Code der Website oder das Repo im Arbeitsverzeichnis und sagt der Nutzer ja: gewählte Entwürfe auf einem
**neuen Branch** einbauen und den Diff zeigen. Kein Merge, kein Push, kein Deploy, nichts veröffentlichen. Jede
umgesetzte Maßnahme mit Datum in `sk_sichtbarkeit/entwuerfe/umgesetzt.md` eintragen.
