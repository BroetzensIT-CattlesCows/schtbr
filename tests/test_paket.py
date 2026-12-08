"""Prüfungen am Paket: Manifeste, Lizenz, Skill-Frontmatter, keine Jam-Reste, Verweise."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL_DIR = REPO / "skills" / "schtbr"
SKILL_MD = SKILL_DIR / "SKILL.md"
OEFFENTLICH = "https://github.com/broetzensit-cattlescows/schtbr"


def frontmatter(text: str) -> dict:
    """Liest den Kopf zwischen den ersten beiden ---Zeilen (nur einfache schluessel: wert)."""
    zeilen = text.splitlines()
    if not zeilen or zeilen[0].strip() != "---":
        return {}
    kopf = {}
    for zeile in zeilen[1:]:
        if zeile.strip() == "---":
            return kopf
        if ":" in zeile:
            k, _, v = zeile.partition(":")
            kopf[k.strip()] = v.strip().strip('"')
    return {}


class TestPaket(unittest.TestCase):
    def test_manifeste(self):
        plugin = json.loads((REPO / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["name"], "schtbr")
        self.assertRegex(plugin["version"], r"^\d+\.\d+\.\d+$")
        self.assertEqual(plugin["homepage"], OEFFENTLICH)
        self.assertEqual(plugin["license"], "MIT")
        markt = json.loads((REPO / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(markt["name"], "foe05")
        self.assertEqual(len(markt["plugins"]), 1)
        self.assertEqual(markt["plugins"][0]["name"], "schtbr")
        self.assertEqual(markt["plugins"][0]["source"], "./")
        self.assertEqual(markt["plugins"][0]["homepage"], OEFFENTLICH)
        self.assertNotIn("version", markt["plugins"][0])  # Version nur in plugin.json, sonst widersprechen sie sich

    def test_readme_installation(self):
        text = (REPO / "README.md").read_text(encoding="utf-8")
        self.assertIn("claude plugin install schtbr --marketplace broetzensit-cattlescows/schtbr", text)
        self.assertIn(OEFFENTLICH + "/releases/latest/download/schtbr.zip", text)
        self.assertNotIn("foe05/schtbr", text)

    def test_lizenz(self):
        text = (REPO / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("MIT License", text)
        self.assertIn("Copyright (c) 2026 openaeo contributors", text)
        self.assertIn("Copyright (c) 2026 foe05", text)

    def test_frontmatter(self):
        text = SKILL_MD.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---"))
        kopf = frontmatter(text)
        self.assertEqual(kopf.get("name"), "schtbr")
        self.assertRegex(kopf["name"], r"^[a-z0-9-]{1,64}$")
        self.assertTrue(1 <= len(kopf.get("description", "")) <= 1024)

    def test_kein_jam(self):
        jam = re.compile(r"\bJam\b|spreadjam", re.I)
        aeo = re.compile(r"\baeo/", re.I)
        for datei in sorted(p for p in (REPO / "skills").rglob("*") if p.is_file()):
            if "__pycache__" in datei.parts:
                continue
            text = datei.read_text(encoding="utf-8", errors="replace")
            rel = datei.relative_to(REPO)
            self.assertIsNone(jam.search(text), f"Jam-Rest in {rel}")
            self.assertIsNone(aeo.search(text), f"Ordnername aeo/ in {rel}")

    def test_verweise_existieren(self):
        verweis = re.compile(r"(?:anleitungen|laender|skripte)/[\w.-]+\.(?:md|py)")
        for md in sorted(SKILL_DIR.rglob("*.md")):
            for treffer in verweis.findall(md.read_text(encoding="utf-8")):
                with self.subTest(datei=str(md.relative_to(REPO)), verweis=treffer):
                    self.assertTrue((SKILL_DIR / treffer).is_file(), f"{treffer} fehlt")

    def test_laenderdateien(self):
        erwartet = ["## Quellen, die KI und Google hier zitieren", "## Rechtshinweise für Entwürfe",
                    "## Formate und Ton"]
        for land in ("de", "at", "ch"):
            with self.subTest(land=land):
                text = (SKILL_DIR / "laender" / f"{land}.md").read_text(encoding="utf-8")
                ueberschriften = [z.strip() for z in text.splitlines() if z.startswith("## ")]
                self.assertEqual(ueberschriften, erwartet)
                self.assertIn("Hinweis, keine Rechtsberatung", text)

    def test_anleitungen(self):
        namen = ["profil", "fragen", "sammeln", "auswerten", "worte", "wettbewerb", "technik", "repo",
                 "entwuerfe", "wiederholen", "chat"]
        texte = {}
        for name in namen:
            with self.subTest(anleitung=name):
                pfad = SKILL_DIR / "anleitungen" / f"{name}.md"
                self.assertTrue(pfad.is_file(), f"{name}.md fehlt")
                texte[name] = pfad.read_text(encoding="utf-8")
                self.assertTrue(texte[name].strip())
        self.assertIn("anleitungen/claude-antworten.md", texte.get("sammeln", ""))
        self.assertIn("--ohne-crawler-test", texte.get("technik", ""))
        self.assertIn("laender/", texte.get("entwuerfe", ""))

    def test_skill_inhalt(self):
        text = SKILL_MD.read_text(encoding="utf-8")
        for anleitung in sorted((SKILL_DIR / "anleitungen").glob("*.md")):
            self.assertIn(f"anleitungen/{anleitung.name}", text)
        for skript in ("skripte/auswertung.py", "skripte/website_check.py"):
            self.assertIn(skript, text)
        for wort in ("sk_sichtbarkeit/", "Startlauf", "Chat"):
            self.assertIn(wort, text)
        self.assertLessEqual(len(text.splitlines()), 250)

    def test_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            kopie = Path(tmp) / "repo"
            shutil.copytree(REPO, kopie, ignore=shutil.ignore_patterns(".git", "dist", ".superpowers"))
            muell = kopie / "skills" / "schtbr" / "skripte" / "__pycache__"
            muell.mkdir(exist_ok=True)
            (muell / "auswertung.cpython-312.pyc").write_bytes(b"x")
            (kopie / "skills" / "schtbr" / "skripte" / "alt.pyc").write_bytes(b"x")
            skript = kopie / "werkzeuge" / "zip-bauen.sh"
            self.assertTrue(skript.is_file(), "werkzeuge/zip-bauen.sh fehlt")
            lauf = subprocess.run(["bash", str(skript)], cwd=tmp, capture_output=True, text=True, timeout=60)
            self.assertEqual(lauf.returncode, 0, lauf.stderr)
            ziel = kopie / "dist" / "schtbr.zip"
            self.assertIn(str(ziel), lauf.stdout)
            with zipfile.ZipFile(ziel) as z:
                namen = z.namelist()
            for pflicht in ("schtbr/SKILL.md", "schtbr/skripte/auswertung.py", "schtbr/skripte/website_check.py",
                            "schtbr/laender/de.md", "schtbr/anleitungen/chat.md"):
                self.assertIn(pflicht, namen)
            for name in namen:
                self.assertTrue(name.startswith("schtbr/"), name)
                self.assertNotIn("__pycache__", name)
                self.assertFalse(name.endswith(".pyc"), name)
                self.assertNotIn("tests", name.split("/"))

    def test_vorlage_ohne_gnu_timeout(self):
        # macOS hat kein „timeout“: Die Vorlage darf nicht daran scheitern.
        text = (SKILL_DIR / "anleitungen" / "claude-antworten.md").read_text(encoding="utf-8")
        self.assertNotIn("timeout 300 claude", text)
        self.assertIn("gtimeout", text)

    def test_prueflauf_scheitert_stoppt(self):
        # Scheitert schon der Prüflauf (nicht angemeldet, nur API-Schlüssel), wird nicht gesammelt.
        text = (SKILL_DIR / "anleitungen" / "claude-antworten.md").read_text(encoding="utf-8")
        abschnitt = text.split("## Prüflauf", 1)[1].split("\n## ", 1)[0]
        self.assertIn("Scheitert der Prüflauf", abschnitt)

    def test_plugin_validate(self):
        if shutil.which("claude") is None:
            self.skipTest("claude nicht im PATH")
        lauf = subprocess.run(["claude", "plugin", "validate", str(REPO)],
                              capture_output=True, text=True, timeout=120)
        self.assertEqual(lauf.returncode, 0, lauf.stdout + lauf.stderr)


if __name__ == "__main__":
    unittest.main()
