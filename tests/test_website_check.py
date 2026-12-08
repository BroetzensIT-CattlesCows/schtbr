"""Tests für skills/schtbr/skripte/website_check.py – nur gegen einen lokalen Server, kein Internet."""
from __future__ import annotations

import contextlib
import functools
import http.server
import io
import json
import shutil
import sys
import tempfile
import threading
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKRIPTE = REPO / "skills" / "schtbr" / "skripte"
WEBSITE = Path(__file__).resolve().parent / "fixtures" / "website"
sys.path.insert(0, str(SKRIPTE))

import website_check as wc  # noqa: E402


class _Leise(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class _Umleitung(_Leise):
    """Unbekannte Pfade → 301 auf die Startseite (wie manche WordPress-Plugins und Baukästen)."""

    def do_GET(self):
        if self.path != "/" and not Path(self.translate_path(self.path)).exists():
            self.send_response(301)
            self.send_header("Location", "/")
            self.end_headers()
            return
        super().do_GET()


class _Soft404(_Leise):
    """Unbekannte Pfade → 200 mit der Startseite (Soft-404, Umschreibung bei Single-Page-Apps)."""

    def do_GET(self):
        if not Path(self.translate_path(self.path)).exists():
            self.path = "/"
        super().do_GET()


def server_starten(testfall: unittest.TestCase, ordner: Path, handler_klasse=_Leise) -> str:
    """Startet einen lokalen Server über `ordner` und gibt die Basis-URL zurück."""
    handler = functools.partial(handler_klasse, directory=str(ordner))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    testfall.addCleanup(srv.server_close)
    testfall.addCleanup(srv.shutdown)
    return f"http://127.0.0.1:{srv.server_address[1]}"


def website_kopie(testfall: unittest.TestCase) -> tuple[str, Path]:
    """Kopie der Fixture-Website mit eingesetztem Host in der Sitemap; gibt (Basis-URL, Temp-Ordner)."""
    tmp = tempfile.TemporaryDirectory()
    testfall.addCleanup(tmp.cleanup)
    ordner = Path(tmp.name) / "site"
    shutil.copytree(WEBSITE, ordner)
    basis = server_starten(testfall, ordner)
    sitemap = ordner / "sitemap.xml"
    sitemap.write_text(sitemap.read_text(encoding="utf-8").replace("HOST", basis.removeprefix("http://")),
                       encoding="utf-8")
    return basis, Path(tmp.name)


def leise(funktion, *args):
    with contextlib.redirect_stdout(io.StringIO()):
        return funktion(*args)


class TestBausteine(unittest.TestCase):
    def test_preise_finden(self):
        faelle = {
            "ab 49,00 € pro Monat": ["49,00 €"],
            "49 € / Monat": ["49 €"],
            "nur € 49,– netto": ["€ 49,–"],
            "nur € 49,- netto": ["€ 49,-"],
            "EUR 49 zzgl. MwSt.": ["EUR 49"],
            "49 EUR": ["49 EUR"],
            "CHF 49.– pro Jahr": ["CHF 49.–"],
            "Fr. 49.50": ["Fr. 49.50"],
            "1.250,00 € einmalig": ["1.250,00 €"],
            "1'250.00 CHF": ["1'250.00 CHF"],
            "für 49 Euro im Monat": ["49 Euro"],
            "$19/mo": ["$19"],
            "Version 2.1 und 3 Nutzer": [],
        }
        for eingabe, erwartet in faelle.items():
            with self.subTest(eingabe=eingabe):
                self.assertEqual(wc.preise_finden(eingabe), erwartet)

    def test_preise_geschuetztes_leerzeichen(self):
        # Schreibweisungen der Bundeskanzlei: Tausender mit geschütztem Leerzeichen.
        self.assertEqual(wc.preise_finden("nur Fr.\u00a01\u00a0250.– im Jahr"), ["Fr.\u00a01\u00a0250.–"])
        self.assertEqual(wc.preise_finden("1\u202f250,00\u00a0€"), ["1\u202f250,00\u00a0€"])
        # Auch mit normalem Leerzeichen nicht „CHF 1“ melden.
        self.assertEqual(wc.preise_finden("CHF 1 250.– im Jahr"), ["CHF 1 250.–"])
        self.assertEqual(wc.preise_finden("1 250 € pro Jahr, seit 2020 120 € im Monat"), ["1 250 €", "120 €"])

    def test_fr_als_wochentag_kein_preis(self):
        for text in ("Mo.–Fr. 8–17 Uhr", "Mo. - Fr. 08:00 - 17:00 Uhr", "Fr. 8.00 – 12.00 Uhr", "Fr. 9 Uhr",
                     "Mo bis Fr. 7.30–16 Uhr"):
            with self.subTest(text=text):
                self.assertEqual(wc.preise_finden(text), [])
        self.assertEqual(wc.preise_finden("Fr. 20.– bis Fr. 30.– im Monat"), ["Fr. 20.–", "Fr. 30.–"])

    def test_preise_kein_datum(self):
        # „Fr. 12.12.“ ist Freitag, der 12. Dezember – kein Preis.
        self.assertEqual(wc.preise_finden("Geöffnet bis Fr. 12.12. um 18 Uhr"), [])

    def test_crawl_order_deutsch(self):
        pflicht = ["impressum", "datenschutz", "agb", "ueber-uns", "kontakt", "karriere"]
        wichtig = ["preise", "leistungen/fotodoku", "vergleich/kranwerk", "ratgeber/maengel", "blog/a"]
        urls = ["https://x.de/"] + [f"https://x.de/{p}" for p in pflicht + wichtig + ["news/b"]]
        order = wc.crawl_order(urls)
        for w in wichtig:
            for p in pflicht:
                self.assertLess(order.index(f"https://x.de/{w}"), order.index(f"https://x.de/{p}"), (w, p))
        self.assertEqual(set(order[-6:]), {f"https://x.de/{p}" for p in pflicht})
        # Deutsche wichtige Seiten kommen auch vor gewöhnlichen Seiten wie /news/b.
        for w in wichtig:
            self.assertLess(order.index(f"https://x.de/{w}"), order.index("https://x.de/news/b"), w)

    def test_robots_port(self):
        robots = "User-agent: *\nDisallow: /docs\n\nUser-agent: GPTBot\nDisallow: /\n"
        pfade = ["/", "/blog/", "/docs/", "/pricing"]
        gesperrt = wc.check_robots(wc.robots_rules(robots), pfade)
        self.assertEqual(gesperrt["OAI-SearchBot"], ["/docs/"])
        self.assertEqual(gesperrt["GPTBot"], pfade)
        probleme = wc.robots_problems("Die Website", gesperrt)
        self.assertTrue(any("Googlebot" in p and "/docs/" in p for p in probleme))
        self.assertTrue(any("Google-Extended" in p and "Gemini" in p for p in probleme))
        self.assertFalse(any("GPTBot" in p for p in probleme))

    def test_domain_normalisieren(self):
        self.assertEqual(wc.domain_normalisieren("https://www.baulotse.de/"), "www.baulotse.de")
        self.assertEqual(wc.domain_normalisieren("Baulotse.de"), "baulotse.de")
        self.assertEqual(wc.domain_normalisieren("baulotse.de/preise"), "baulotse.de")

    def test_erste_erreichbare(self):
        basis, _ = website_kopie(self)
        self.assertEqual(wc.erste_erreichbare(basis, ["/pricing", "/preise", "/kosten"]), "/preise")
        self.assertIsNone(wc.erste_erreichbare(basis, ["/pricing", "/tarife"]))


class TestLauf(unittest.TestCase):
    def lauf(self, *extra) -> tuple[int, dict]:
        basis, tmp = website_kopie(self)
        out = tmp / "technik.json"
        rc = leise(wc.main, ["baulotse.de", "--basis", basis, "--crawl", "10", "--out", str(out), *extra])
        return rc, json.loads(out.read_text(encoding="utf-8"))

    def test_lauf_gegen_fixture(self):
        rc, technik = self.lauf()
        self.assertEqual(rc, 0)
        self.assertEqual(technik["preisseite"]["pfad"], "/preise")
        self.assertIn("29,00 €", technik["preisseite"]["preise"])
        self.assertIn("CHF 32.–", technik["preisseite"]["preise"])
        self.assertTrue(any("OAI-SearchBot" in p and "/preise" in p for p in technik["probleme"]))
        self.assertFalse(any("GPTBot" in p for p in technik["probleme"]))
        self.assertTrue(technik["crawl"][-1]["url"].endswith("/impressum/"))
        self.assertEqual(technik["leistungsseite"]["pfad"], "/leistungen")
        self.assertIn("crawler_abruf", technik)
        self.assertIn("IP", technik["crawler_hinweis"])

    def test_ohne_crawler_test(self):
        rc, technik = self.lauf("--ohne-crawler-test")
        self.assertEqual(rc, 0)
        self.assertNotIn("crawler_abruf", technik)
        self.assertIs(technik["crawler_abruf_uebersprungen"], True)

    def test_keine_preisseite(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        ordner = Path(tmp.name) / "site"
        ordner.mkdir()
        shutil.copy(WEBSITE / "index.html", ordner / "index.html")
        basis = server_starten(self, ordner)
        out = Path(tmp.name) / "technik.json"
        rc = leise(wc.main, ["baulotse.de", "--basis", basis, "--out", str(out)])
        self.assertEqual(rc, 0)
        technik = json.loads(out.read_text(encoding="utf-8"))
        self.assertIsNone(technik["preisseite"]["pfad"])
        self.assertTrue(any("--preise" in p for p in technik["probleme"]))

    def _lauf_mit(self, handler_klasse, mit_unterseiten: bool) -> dict:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        ordner = Path(tmp.name) / "site"
        if mit_unterseiten:
            shutil.copytree(WEBSITE, ordner)
        else:
            ordner.mkdir()
            shutil.copy(WEBSITE / "index.html", ordner / "index.html")
        basis = server_starten(self, ordner, handler_klasse)
        out = Path(tmp.name) / "technik.json"
        self.assertEqual(leise(wc.main, ["baulotse.de", "--basis", basis, "--out", str(out)]), 0)
        return json.loads(out.read_text(encoding="utf-8"))

    def test_weiterleitung_auf_startseite_ist_keine_preisseite(self):
        technik = self._lauf_mit(_Umleitung, mit_unterseiten=False)
        self.assertIsNone(technik["preisseite"]["pfad"])
        self.assertIsNone(technik["leistungsseite"]["pfad"])
        self.assertFalse(any("Im rohen HTML" in p for p in technik["probleme"]), technik["probleme"])
        self.assertTrue(any("--preise" in p for p in technik["probleme"]))

    def test_soft_404(self):
        technik = self._lauf_mit(_Soft404, mit_unterseiten=False)
        self.assertIsNone(technik["preisseite"]["pfad"])
        self.assertIsNone(technik["leistungsseite"]["pfad"])
        self.assertFalse(any("Im rohen HTML" in p for p in technik["probleme"]), technik["probleme"])
        # Echte Unterseiten werden auf einer Soft-404-Website trotzdem gefunden.
        technik = self._lauf_mit(_Soft404, mit_unterseiten=True)
        self.assertEqual(technik["preisseite"]["pfad"], "/preise")
        self.assertEqual(technik["leistungsseite"]["pfad"], "/leistungen")

    def test_nicht_erreichbar(self):
        # Ein Port, auf dem niemand lauscht: Exit 2, keine Ausgabedatei, kein Absturz.
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Leise)
        port = srv.server_address[1]
        srv.server_close()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "technik.json"
            rc = leise(wc.main, ["baulotse.de", "--basis", f"http://127.0.0.1:{port}", "--out", str(out)])
            self.assertEqual(rc, 2)
            self.assertFalse(out.exists())


class TestMetaUndBilder(unittest.TestCase):
    def test_seiten_meta(self):
        meta = wc.seiten_meta((WEBSITE / "index.html").read_text(encoding="utf-8"))
        self.assertEqual(meta["titel"], "Baulotse – Baustellenfotos für Handwerker")
        self.assertTrue(meta["beschreibung"])
        self.assertEqual(meta["canonical"], "/")
        self.assertGreater(meta["text_zeichen"], 500)
        ohne = wc.seiten_meta((WEBSITE / "preise" / "index.html").read_text(encoding="utf-8"))
        self.assertEqual(ohne["beschreibung"], "")

    def test_bilder_pruefen(self):
        bilder = wc.bilder_pruefen((WEBSITE / "index.html").read_text(encoding="utf-8"))
        befunde = {b["src"].rsplit("/", 1)[-1]: b["befunde"] for b in bilder}
        self.assertEqual(befunde, {
            "IMG_1234.jpg": ["alt_nichtssagend", "dateiname_nichtssagend"],
            "baustelle-maengel.jpg": ["alt_fehlt"],
            "deko.svg": ["dekorativ"],
            "team-baustelle.jpg": [],
        })

    def test_bilder_sonderfaelle(self):
        html = ('<img src="data:image/gif;base64,R0lGOD">'
                '<img src="/p.gif" width="1" height="1" alt="">'
                '<img src="/bilder/WhatsApp%20Image%202026-11-02.jpeg" alt="Baustelle Küche">'
                '<img src="/bilder/3f9a0c7e5b1d4a2f8e6c.png" alt="3f9a0c7e5b1d4a2f8e6c">'
                '<img src="/bilder/schild.png" alt="Foto">')
        befunde = {b["src"].rsplit("/", 1)[-1]: b["befunde"] for b in wc.bilder_pruefen(html)}
        self.assertEqual(befunde, {
            "WhatsApp%20Image%202026-11-02.jpeg": ["dateiname_nichtssagend"],
            "3f9a0c7e5b1d4a2f8e6c.png": ["alt_nichtssagend", "dateiname_nichtssagend"],
            "schild.png": ["alt_nichtssagend"],
        })
        self.assertEqual(len(wc.bilder_pruefen('<img src="/a.jpg" alt="x">' * 40)), 30)

    def test_lauf_meta_und_bilder(self):
        basis, tmp = website_kopie(self)
        out = tmp / "technik.json"
        self.assertEqual(leise(wc.main, ["baulotse.de", "--basis", basis, "--crawl", "10", "--out", str(out)]), 0)
        technik = json.loads(out.read_text(encoding="utf-8"))
        probleme = technik["probleme"]
        self.assertTrue(any("/preise" in p and "Meta-Beschreibung" in p for p in probleme), probleme)
        self.assertIn("2 Bilder ohne oder mit nichtssagendem Alt-Text auf /", probleme)
        self.assertEqual(technik["startseite"]["titel"], "Baulotse – Baustellenfotos für Handwerker")
        self.assertEqual(technik["preisseite"]["titel"], "Preise – Baulotse")
        self.assertEqual(technik["leistungsseite"]["beschreibung"],
                         "Leistungen – Baulotse: Baustellenfotos und Mängel für Handwerksbetriebe.")
        self.assertEqual(len(technik["bilder"]["/"]), 4)
        self.assertTrue(all("titel" in z and "beschreibung" in z for z in technik["crawl"] if z["status"] == 200))


if __name__ == "__main__":
    unittest.main()
