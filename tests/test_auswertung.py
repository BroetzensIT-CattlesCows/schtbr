"""Tests für skills/schtbr/skripte/auswertung.py (offline, mit der erfundenen Firma Baulotse)."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKRIPTE = REPO / "skills" / "schtbr" / "skripte"
SKRIPT = SKRIPTE / "auswertung.py"
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "lauf"
sys.path.insert(0, str(SKRIPTE))

import auswertung  # noqa: E402


class Lauf:
    """Kopie der Fixture in einem Temp-Ordner, plus Aufruf des Skripts."""

    def __init__(self, testfall: unittest.TestCase):
        self._tmp = tempfile.TemporaryDirectory()
        testfall.addCleanup(self._tmp.cleanup)
        self.ordner = Path(self._tmp.name) / "sk_sichtbarkeit"
        shutil.copytree(FIXTURE, self.ordner)

    def profil_aendern(self, **felder):
        pfad = self.ordner / "profil.json"
        profil = json.loads(pfad.read_text(encoding="utf-8"))
        profil.update(felder)
        pfad.write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")

    def starten(self, *extra) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-I", str(SKRIPT), str(self.ordner), *extra],
                              capture_output=True, text=True, timeout=60)

    @property
    def ergebnis_pfad(self) -> Path:
        return self.ordner / "ergebnisse.json"

    def ergebnis(self) -> dict:
        return json.loads(self.ergebnis_pfad.read_text(encoding="utf-8"))

    def zeile(self, quelle: str, id_: str, stichprobe: int = 1) -> dict:
        for z in self.ergebnis()["antworten"]:
            if (z["quelle"], z["id"], z["stichprobe"]) == (quelle, id_, stichprobe):
                return z
        raise AssertionError(f"keine Zeile {quelle}/{id_}")


class TestBausteine(unittest.TestCase):
    def test_namensmuster_deutsch(self):
        m = auswertung.namensmuster("Baulotse")
        for text in ("Baulotses Liste", "die Baulotse-App", "Baulotse.", "BAULOTSE"):
            self.assertIsNotNone(m.search(text), text)
        self.assertIsNone(m.search("Baulotsetechnik"))
        punkt = auswertung.namensmuster("Bau.Kiste")
        self.assertIsNotNone(punkt.search("die Bau.Kiste ist"))
        self.assertIsNone(punkt.search("BauXKiste"))
        self.assertIsNotNone(auswertung.namensmuster("Prüfwerk").search("PRÜFWERK"))

    def test_lies_antwort(self):
        kopf, text = auswertung.lies_antwort(str(FIXTURE / "antworten" / "claude" / "f01.md"))
        self.assertEqual(kopf, {"quelle": "claude", "datum": "2026-12-07", "stichprobe": "1",
                                "modell": "claude-sonnet-5-5"})
        self.assertTrue(text.startswith("Ich würde"))
        kopf, text = auswertung.lies_antwort(str(FIXTURE / "antworten" / "chatgpt" / "n01.md"))
        self.assertEqual(kopf, {})
        self.assertTrue(text.startswith("Baulotse"))
        self.assertNotIn("\r", text)

    def test_eigene_seite(self):
        eigen = ["github.com/beispiel/baulotse"]
        self.assertTrue(auswertung.eigene_seite(
            "https://github.com/beispiel/baulotse/blob/main/README.md", "baulotse.de", eigen))
        self.assertFalse(auswertung.eigene_seite("https://github.com/andere/tool", "baulotse.de", eigen))
        self.assertTrue(auswertung.eigene_seite("https://blog.baulotse.de/x", "baulotse.de", eigen))
        # Anderes Repo, das nur gleich anfängt, ist nicht die eigene Seite.
        self.assertFalse(auswertung.eigene_seite(
            "https://github.com/beispiel/baulotse-fork", "baulotse.de", eigen))

    def test_domain_mit_pfad_wird_eigene_adresse(self):
        # Wer als domain eine Repo-Adresse einträgt, darf nicht jede GitHub-Quelle als eigene zählen.
        with tempfile.TemporaryDirectory() as tmp:
            pfad = Path(tmp) / "profil.json"
            pfad.write_text(json.dumps({"angebot": "Baulotse",
                                        "domain": "https://github.com/beispiel/baulotse"}), encoding="utf-8")
            profil = auswertung.lade_profil(str(pfad))
        self.assertEqual(profil["domain"], "")
        self.assertIn("github.com/beispiel/baulotse", profil["eigene_adressen"])

    def test_lade_profil_ohne_angebot(self):
        with tempfile.TemporaryDirectory() as tmp:
            pfad = Path(tmp) / "profil.json"
            pfad.write_text("{}", encoding="utf-8")
            with self.assertRaises(ValueError):
                auswertung.lade_profil(str(pfad))


class TestLauf(unittest.TestCase):
    def test_zeilen(self):
        lauf = Lauf(self)
        ergebnis = lauf.starten()
        self.assertEqual(ergebnis.returncode, 0, ergebnis.stderr)
        f01 = lauf.zeile("chatgpt", "f01")
        self.assertEqual(f01["genannt_in_reihenfolge"], ["Kranwerk", "Baulotse", "Prüfwerk", "Plankiste"])
        self.assertEqual(f01["position_unter_genannten"], 2)
        self.assertEqual(len(f01["uebersprungen_andere_firma"]), 1)
        self.assertTrue(f01["eigene_seite_zitiert"])
        self.assertEqual(f01["zitierte_domains"], ["baulotse.de", "capterra.de", "github.com", "plankiste.at"])
        f02 = lauf.zeile("chatgpt", "f02")
        self.assertEqual(f02["genannt_in_reihenfolge"], ["Kranwerk", "Plankiste"])
        self.assertFalse(f02["angebot_genannt"])
        self.assertTrue(f02["eigene_seite_zitiert"])
        claude = lauf.zeile("claude", "f01")
        self.assertEqual(claude["modell"], "claude-sonnet-5-5")
        self.assertFalse(claude["eigene_seite_zitiert"])
        n01 = lauf.zeile("chatgpt", "n01")
        self.assertEqual(n01["typ"], "name")
        self.assertTrue(n01["angebot_genannt"])

    def test_zusammenfassung(self):
        lauf = Lauf(self)
        self.assertEqual(lauf.starten().returncode, 0)
        z = lauf.ergebnis()["zusammenfassung"]
        self.assertEqual(z["antworten"], 3)
        self.assertEqual(z["angebot_genannt"], "1/3")
        self.assertEqual(z["eigene_seite_zitiert"], "2/3")
        self.assertIn(["capterra.de", 1], z["top_fremddomains"])
        self.assertIn(["github.com", 2], z["top_fremddomains"])
        self.assertNotIn("plankiste.at", [d for d, _ in z["top_fremddomains"]])
        self.assertTrue(any("chatgpt/f03.md" in e and "leer" in e for e in z["uebersprungene_dateien"]))

    def test_empfehlungen(self):
        lauf = Lauf(self)
        self.assertEqual(lauf.starten().returncode, 0)
        daten = lauf.ergebnis()
        listen = {("chatgpt", "f01"): ["kranwerk pro", "baulotse app", "Bauheld"],
                  ("chatgpt", "f02"): ["plankiste.at"],
                  ("claude", "f01"): []}
        for z in daten["antworten"]:
            if (z["quelle"], z["id"]) in listen:
                z["empfohlen"] = listen[(z["quelle"], z["id"])]
        lauf.ergebnis_pfad.write_text(json.dumps(daten, ensure_ascii=False), encoding="utf-8")
        zweiter = lauf.starten()
        self.assertEqual(zweiter.returncode, 0, zweiter.stderr)
        z = lauf.ergebnis()["zusammenfassung"]
        self.assertEqual(z["empfehlungslisten_gefuellt"], "3/3")
        self.assertEqual(z["angebot_empfohlen"], "1/3")
        self.assertEqual(z["anteil_empfehlungen"], {"Kranwerk": "25.0%", "Baulotse": "25.0%",
                                                    "Bauheld": "25.0%", "Plankiste": "25.0%"})
        self.assertEqual(z["unbekannte_empfohlene_namen"], {"Bauheld": 1})
        self.assertEqual(z["keine_empfehlung"], ["claude/f01"])
        self.assertIn("WARNUNG", zweiter.stdout)
        for (quelle, id_), liste in listen.items():
            self.assertEqual(lauf.zeile(quelle, id_)["empfohlen"], liste)

    def test_kaputte_ergebnisdatei(self):
        lauf = Lauf(self)
        lauf.ergebnis_pfad.write_text("{kaputt", encoding="utf-8")
        ergebnis = lauf.starten()
        self.assertEqual(ergebnis.returncode, 2)
        self.assertEqual(lauf.ergebnis_pfad.read_text(encoding="utf-8"), "{kaputt")

    def test_kurze_namen(self):
        lauf = Lauf(self)
        lauf.profil_aendern(varianten=["Baulotse App", "BL"])
        profil = auswertung.lade_profil(str(lauf.ordner / "profil.json"))
        self.assertEqual(auswertung.kurze_namen(profil), ["BL"])
        ergebnis = lauf.starten()
        self.assertEqual(ergebnis.returncode, 0, ergebnis.stderr)
        self.assertEqual(lauf.ergebnis()["zusammenfassung"]["kurze_namen"], ["BL"])
        self.assertIn("Hinweis", ergebnis.stdout)
        self.assertIn("BL", ergebnis.stdout)

    def test_antworten_ordner_eigene_ausgabedatei(self):
        lauf = Lauf(self)
        shutil.copytree(lauf.ordner / "antworten", lauf.ordner / "antworten-2026-12-21")
        ergebnis = lauf.starten("--antworten", str(lauf.ordner / "antworten-2026-12-21"))
        self.assertEqual(ergebnis.returncode, 0, ergebnis.stderr)
        self.assertTrue((lauf.ordner / "ergebnisse-antworten-2026-12-21.json").is_file())
        self.assertFalse(lauf.ergebnis_pfad.exists())


class TestErweiterungen(unittest.TestCase):
    def test_stichproben(self):
        lauf = Lauf(self)
        self.assertEqual(lauf.starten().returncode, 0)
        z = lauf.ergebnis()["zusammenfassung"]
        self.assertEqual(z["stichproben"], {"f01": {"claude": "1/2"}})
        self.assertEqual(z["antworten"], 3)
        self.assertEqual(z["angebot_genannt"], "1/3")
        self.assertEqual(lauf.zeile("claude", "f01", 2)["stichprobe"], 2)

    def test_google_treffer(self):
        lauf = Lauf(self)
        self.assertEqual(lauf.starten().returncode, 0)
        z = lauf.ergebnis()["zusammenfassung"]
        self.assertEqual(z["google_treffer"]["f01"], ["kranwerk.de", "baulotse.de", "capterra.de"])
        self.assertEqual(z["google_eigene_position"]["f01"], 2)

    def test_google_treffer_wiederholungslauf(self):
        # Beim Wiederholungslauf gehören zu antworten-<datum>/ die Treffer aus google-treffer-<datum>/.
        lauf = Lauf(self)
        shutil.copytree(lauf.ordner / "antworten", lauf.ordner / "antworten-2026-12-21")
        neu = lauf.ordner / "google-treffer-2026-12-21"
        neu.mkdir()
        (neu / "f01.md").write_text("1. Plankiste https://plankiste.at/\n", encoding="utf-8")
        self.assertEqual(lauf.starten("--antworten", str(lauf.ordner / "antworten-2026-12-21")).returncode, 0)
        daten = json.loads((lauf.ordner / "ergebnisse-antworten-2026-12-21.json").read_text(encoding="utf-8"))
        self.assertEqual(daten["zusammenfassung"]["google_treffer"], {"f01": ["plankiste.at"]})
        self.assertEqual(daten["zusammenfassung"]["google_eigene_position"], {"f01": None})

    def test_startlauf(self):
        lauf = Lauf(self)
        lauf.profil_aendern(oeffentlich=False)
        ergebnis = lauf.starten()
        self.assertEqual(ergebnis.returncode, 0, ergebnis.stderr)
        daten = lauf.ergebnis()
        z = daten["zusammenfassung"]
        self.assertTrue(z["startlauf"])
        for schluessel in ("angebot_genannt", "eigene_seite_zitiert", "zuerst_genannt"):
            self.assertNotIn(schluessel, z)
        self.assertEqual(z["name_bereits_genannt"], ["chatgpt/f01"])
        self.assertTrue(all(zeile["einstufung"] is None for zeile in daten["antworten"]))
        # Keine Quoten zum eigenen Angebot, auch nicht in den Gruppen.
        for gruppe in z["nach_quelle"].values():
            self.assertNotIn("genannt", gruppe)
        self.assertNotIn("genannt:", ergebnis.stdout)

    def test_startlauf_ohne_empfehlungsquote(self):
        lauf = Lauf(self)
        lauf.profil_aendern(oeffentlich=False)
        self.assertEqual(lauf.starten().returncode, 0)
        daten = lauf.ergebnis()
        for zeile in daten["antworten"]:
            zeile["empfohlen"] = ["Kranwerk"]
        lauf.ergebnis_pfad.write_text(json.dumps(daten, ensure_ascii=False), encoding="utf-8")
        self.assertEqual(lauf.starten().returncode, 0)
        z = lauf.ergebnis()["zusammenfassung"]
        for schluessel in ("angebot_empfohlen", "genannt_nicht_empfohlen", "zuerst_empfohlen",
                           "positionen_wenn_empfohlen"):
            self.assertNotIn(schluessel, z)
        self.assertEqual(z["anteil_empfehlungen"], {"Kranwerk": "100.0%"})
        self.assertTrue(all(zeile["einstufung"] is None for zeile in lauf.ergebnis()["antworten"]))
        for gruppe in z["nach_quelle"].values():
            self.assertNotIn("empfohlen", gruppe)


class TestSchlussreview(unittest.TestCase):
    """Fälle aus dem Schlussreview: stille Fehlzahlen in den Kernwerten."""

    def test_gleichnamige_firma_nullt_nicht(self):
        # Eintrag mit demselben Namen wie das Angebot (so verlangt profil.md) darf nicht jede Nennung schlucken.
        lauf = Lauf(self)
        lauf.profil_aendern(nicht_verwechseln_mit=[{"name": "Baulotse", "domain": "baulotse.at", "woerter": ["lotse"]}])
        ergebnis = lauf.starten()
        self.assertEqual(ergebnis.returncode, 0, ergebnis.stderr)
        z = lauf.ergebnis()["zusammenfassung"]
        self.assertEqual(z["angebot_genannt"], "1/3")
        self.assertTrue(lauf.zeile("chatgpt", "n01")["angebot_genannt"])
        self.assertEqual(z["verwechslungswoerter_ignoriert"], ["baulotse", "lotse"])
        self.assertIn("WARNUNG", ergebnis.stdout)

    def test_verwechslungswort_nur_am_wortanfang(self):
        lauf = Lauf(self)
        lauf.profil_aendern(nicht_verwechseln_mit=[{"name": "Baulotse GmbH Hamburg", "woerter": ["liste"]}])
        self.assertEqual(lauf.starten().returncode, 0)
        andere = lauf.zeile("chatgpt", "f01")["uebersprungen_andere_firma"]
        self.assertFalse(any(s.startswith("Baulotses Mängelliste") for s in andere), andere)

    def test_name_im_markdown_link(self):
        lauf = Lauf(self)
        lauf.profil_aendern(wettbewerber={"Kranwerk": "kranwerk.de", "Bau.Kiste": "bau-kiste.de"})
        (lauf.ordner / "antworten" / "chatgpt" / "f02.md").write_text(
            "Am besten ist [Bau.Kiste](https://bau-kiste.de/) und danach Kranwerk.\n"
            "Für Teams auch gut (Bau.Kiste).\n", encoding="utf-8")
        self.assertEqual(lauf.starten().returncode, 0)
        zeile = lauf.zeile("chatgpt", "f02")
        self.assertEqual(zeile["genannt_in_reihenfolge"], ["Bau.Kiste", "Kranwerk"])
        self.assertNotIn("bau.kiste", zeile["zitierte_domains"])
        self.assertIn("bau-kiste.de", zeile["zitierte_domains"])

    def test_google_position_ist_platz_in_der_trefferliste(self):
        lauf = Lauf(self)
        g = lauf.ordner / "google-treffer"
        (g / "f01.md").write_text("1. https://www.kranwerk.de/app\n2. https://kranwerk.de/preise\n"
                                  "3. https://www.capterra.de/x\n4. https://baulotse.de/\n", encoding="utf-8")
        # Repo-Angebot: fremdes Repo auf Platz 1, eigenes auf Platz 3.
        (g / "f02.md").write_text("1. https://github.com/andere/tool\n2. https://x.de/\n"
                                  "3. https://github.com/beispiel/baulotse\n", encoding="utf-8")
        self.assertEqual(lauf.starten().returncode, 0)
        z = lauf.ergebnis()["zusammenfassung"]
        self.assertEqual(z["google_eigene_position"], {"f01": 4, "f02": 3})

    def test_wettbewerber_als_repo(self):
        lauf = Lauf(self)
        lauf.profil_aendern(wettbewerber={"Kranwerk": {"domain": "https://github.com/kranwerk/kranwerk"},
                                          "Plankiste": "plankiste.at"})
        f02 = lauf.ordner / "antworten" / "chatgpt" / "f02.md"
        f02.write_text(f02.read_text(encoding="utf-8") + "Siehe https://github.com/kranwerk/kranwerk\n",
                       encoding="utf-8")
        self.assertEqual(lauf.starten().returncode, 0)
        self.assertIn(["github.com", 2], lauf.ergebnis()["zusammenfassung"]["top_fremddomains"])

    def test_verwaiste_empfehlungen_gehen_nicht_verloren(self):
        lauf = Lauf(self)
        self.assertEqual(lauf.starten().returncode, 0)
        daten = lauf.ergebnis()
        for zeile in daten["antworten"]:
            if (zeile["quelle"], zeile["id"]) == ("chatgpt", "f02"):
                zeile["empfohlen"] = ["Plankiste"]
        lauf.ergebnis_pfad.write_text(json.dumps(daten, ensure_ascii=False), encoding="utf-8")
        alt = lauf.ordner / "antworten" / "chatgpt" / "f02.md"
        weg = lauf.ordner / "antworten" / "chatgpt" / "F02.md"
        alt.rename(weg)
        erwartet = [{"quelle": "chatgpt", "id": "f02", "stichprobe": 1, "empfohlen": ["Plankiste"]}]
        for _ in range(2):
            ergebnis = lauf.starten()
            self.assertEqual(ergebnis.returncode, 0, ergebnis.stderr)
            self.assertEqual(lauf.ergebnis()["zusammenfassung"]["verwaiste_empfehlungen"], erwartet)
            self.assertIn("WARNUNG", ergebnis.stdout)
        weg.rename(alt)
        self.assertEqual(lauf.starten().returncode, 0)
        self.assertEqual(lauf.zeile("chatgpt", "f02")["empfohlen"], ["Plankiste"])
        self.assertEqual(lauf.ergebnis()["zusammenfassung"]["verwaiste_empfehlungen"], [])

    def test_startlauf_stichproben_ohne_quote(self):
        lauf = Lauf(self)
        lauf.profil_aendern(oeffentlich=False)
        ergebnis = lauf.starten()
        self.assertEqual(ergebnis.returncode, 0, ergebnis.stderr)
        self.assertEqual(lauf.ergebnis()["zusammenfassung"]["stichproben"], {"f01": {"claude": 2}})
        self.assertNotIn("1/2", ergebnis.stdout)


if __name__ == "__main__":
    unittest.main()
