#!/usr/bin/env python3
"""Technische Prüfung der eigenen Website: robots.txt je KI-Crawler, Abruf mit Crawler-Kennungen,
Text ohne JavaScript, Preise als Text (DACH-Formate), Schema, Canonical, llms.txt, Sitemap, Stichproben-Crawl.
Nur Standardbibliothek.

Aufruf: python3 -I website_check.py baulotse.de [--preise /preise] [--leistungen /leistungen]
        [--crawl 20] [--out sk_sichtbarkeit/technik.json] [--ohne-crawler-test]

Port von site_check.py aus OpenAEO (MIT, Copyright (c) 2026 openaeo contributors).
"""
from __future__ import annotations

import argparse
import json
import re
import ssl
import sys
import urllib.error
import urllib.request
import zlib
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlparse

BROWSER_UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")

# robots.txt-Kennungen und was sie tun. "suche": holt Seiten, wenn eine Maschine antwortet (oder baut den
# Index, aus dem sie antwortet) – sperren ist ein Problem. "grounding": Google-Extended ist kein eigener
# Crawler, steuert aber, ob Gemini-Apps und Vertex-AI-Grounding die Seite nutzen dürfen (und Gemini-Training);
# sperren kann die Seite aus den Gemini-Zitaten nehmen. "training": nur Training, sperren ist eine Wahl.
ROBOTS_TOKENS = {
    "OAI-SearchBot": "suche", "ChatGPT-User": "suche", "GPTBot": "training",
    "PerplexityBot": "suche", "Perplexity-User": "suche",
    "Claude-SearchBot": "suche", "Claude-User": "suche", "ClaudeBot": "training",
    "Googlebot": "suche", "Google-Extended": "grounding", "Bingbot": "suche",
    "DuckAssistBot": "suche", "MistralAI-User": "suche",
    "Meta-ExternalAgent": "training", "Amazonbot": "training", "Applebot-Extended": "training",
}

# Kennungen für den Test, ob ein CDN oder eine Firewall KI-Crawler anders behandelt.
CRAWLER_UAS = {
    "OAI-SearchBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; OAI-SearchBot/1.0; +https://openai.com/searchbot",
    "ChatGPT-User": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; ChatGPT-User/1.0; +https://openai.com/bot",
    "GPTBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; GPTBot/1.1; +https://openai.com/gptbot",
    "PerplexityBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot)",
    "Perplexity-User": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Perplexity-User/1.0; +https://perplexity.ai/perplexity-user)",
    "ClaudeBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; ClaudeBot/1.0; +claudebot@anthropic.com)",
    "Claude-User": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Claude-User/1.0; +Claude-User@anthropic.com)",
    "Googlebot": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
    "Bingbot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm) Chrome/116.0.1938.76 Safari/537.36",
    "Meta-ExternalAgent": "meta-externalagent/1.1 (+https://developers.facebook.com/docs/sharing/webmasters/crawler)",
    "Amazonbot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Amazonbot/0.1; +https://developer.amazon.com/support/amazonbot) Chrome/119.0.6045.214 Safari/537.36",
    "DuckAssistBot": "DuckAssistBot/1.2; (+http://duckduckgo.com/duckassistbot.html)",
    "MistralAI-User": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; MistralAI-User/1.0; +https://docs.mistral.ai/robots)",
}

CRAWLER_HINWEIS = (
    "Der Crawler-Test schickt die Kennung jedes KI-Crawlers von deiner eigenen IP-Adresse aus; die Abrufe "
    "erscheinen so in den Logs der Website. Cloudflare und andere CDNs erkennen echte Bots an ihren IP-Adressen, "
    "daher kann das Ergebnis in beide Richtungen täuschen: Ein CDN sperrt vielleicht den nachgemachten Bot und lässt "
    "den echten durch (häufig bei Googlebot und Bingbot) oder umgekehrt. Eine Sperre vor dem Beheben in den "
    "Bot-Einstellungen des CDN oder in den Server-Logs bestätigen.")

# Stichproben-Crawl: Seiten, die Käufer und KI zuerst brauchen, vorn; Pflichtseiten zuletzt.
WICHTIGE_SEITE = re.compile(
    r"/(pricing|plans?|blogs?|articles|resources|learn|docs?|documentation|guides?|compare|comparisons?|vs|"
    r"alternatives?|products?|features?|solutions?|platform|integrations?|use-cases?|customers?|"
    r"preise|kosten|tarife|pakete|leistungen|angebot|produkte?|funktionen|loesungen|lösungen|l%c3%b6sungen|"
    r"vergleich|alternativen?|referenzen|kunden|ratgeber|wissen|faq|hilfe|doku)(/|$|-)"
    r"|-vs-|-alternatives?(/|$)|-alternativen?(/|$)|-vergleich(/|$)")
PFLICHTSEITE = re.compile(
    r"/(terms|tos|privacy|legal|cookies?|careers|jobs|security|trust|our-team|team|about|about-us|"
    r"company|imprint|impressum|gdpr|dpa|accessibility|press|brand|contact|"
    r"datenschutz|datenschutzerklaerung|datenschutzerklärung|datenschutzerkl%c3%a4rung|datenschutzhinweise|"
    r"agb|widerruf|widerrufsbelehrung|kontakt|karriere|ueber-uns|über-uns|%c3%bcber-uns|barrierefreiheit|"
    r"cookie-richtlinie)(/|$|[-.])")

PREIS_PFADE = ["/preise", "/pricing", "/kosten", "/tarife"]
LEISTUNGS_PFADE = ["/leistungen", "/angebot", "/produkt", "/funktionen"]

# Preise in DACH-Formaten: 49 €, 49,00 €, € 49,–, EUR 49, 49 Euro, CHF 49.–, Fr. 49.50, 1.250,00 €,
# 1'250.00 CHF; dazu $ und £ wie im Original.
# Tausendertrenner: Punkt, Apostroph oder Leerzeichen, auch geschützt/schmal („1 250“, Schreibweisungen der
# Bundeskanzlei).
_ZAHL = r"(?:\d{1,3}(?:[.'’ \u00a0\u202f\u2009]\d{3})+|\d+)(?:[.,](?:\d{1,2}|[–-]{1,2}))?"
_VORN = r"(?:€|EUR|CHF|SFr\.|Fr\.|\$|£|USD|GBP)"
_HINTEN = r"(?:€|EUR(?!\w)|Euro(?!\w)|CHF(?!\w)|Fr\.|Franken(?!\w)|USD(?!\w)|GBP(?!\w)|\$|£)"
PREIS_RE = re.compile(rf"(?<![\w.,'’])(?:{_VORN}\s?{_ZAHL}(?![\d])|{_ZAHL}\s?{_HINTEN})")

CTX = ssl.create_default_context()


# „Fr.“ als Freitag in Öffnungszeiten: „Mo.–Fr. 8–17 Uhr“, „Fr. 08:00“, „Fr. 8.00 – 12.00 Uhr“.
_WOCHENTAG_DAVOR = re.compile(r"\b(?:Mo|Di|Mi|Do|Sa|So)\.?\s*(?:[–-]|bis)\s*$")
_UHRZEIT_DANACH = re.compile(r"\s*(?:Uhr\b|h\b|:\d{2}|[–-]\s*\d{1,2}(?:[:.]\d{2})?\s*(?:Uhr\b|h\b))")


def preise_finden(text: str) -> list[str]:
    preise = []
    for m in PREIS_RE.finditer(text or ""):
        treffer = m.group(0)
        if treffer.startswith("Fr."):
            # „Fr. 12.12.“ ist ein Datum (Freitag), kein Preis in Franken; ebenso Öffnungszeiten.
            if (text[m.end():m.end() + 1] == "." or _WOCHENTAG_DAVOR.search(text[max(0, m.start() - 12):m.start()])
                    or _UHRZEIT_DANACH.match(text, m.end())):
                continue
        if treffer not in preise:
            preise.append(treffer)
    return preise


def domain_normalisieren(eingabe: str) -> str:
    """"https://www.Baulotse.de/preise" → "www.baulotse.de": ohne Schema, Pfad und Schrägstrich, klein."""
    wert = (eingabe or "").strip()
    wert = re.sub(r"^[a-z][a-z0-9+.-]*://", "", wert, flags=re.I)
    return wert.split("/")[0].split("?")[0].split("#")[0].lower()


def fetch(url, ua=BROWSER_UA, limit=5_000_000, tries=2):
    """(status, headers, text, final_url). status ist None, wenn keine Antwort kam."""
    result = (None, {}, "ERROR: kein Versuch", url)
    for _ in range(tries):
        result = _fetch_once(url, ua, limit)
        if result[0] is not None:
            return result
    return result


def _fetch_once(url, ua, limit):
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "*/*", "Accept-Encoding": "gzip",
                                               "Accept-Language": "de-DE,de;q=0.9,en;q=0.5"})
    try:
        with urllib.request.urlopen(req, timeout=20, context=CTX) as r:
            body = r.read(limit)
            if r.headers.get("Content-Encoding") == "gzip" or body[:2] == b"\x1f\x8b":
                try:
                    # decompressobj verträgt einen am Limit abgeschnittenen Body, gzip.decompress nicht.
                    body = zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(body)
                except Exception:
                    pass
            return r.status, dict(r.headers), body.decode("utf-8", "replace"), r.geturl()
    except urllib.error.HTTPError as e:
        body = e.read(200_000).decode("utf-8", "replace") if e.fp else ""
        return e.code, dict(e.headers or {}), body, url
    except Exception as e:  # Netzfehler, TLS, Zeitüberschreitung
        return None, {}, f"ERROR: {e}", url


def _fehlertext(body: str) -> str:
    return body.removeprefix("ERROR: ")


NICHTSSAGENDE_ALT = {"bild", "image", "foto", "photo", "grafik", "logo", "img"}
NICHTSSAGENDER_DATEINAME = re.compile(
    r"^(img|dsc|dscn|image|bild|foto|photo|screenshot|pxl|whatsapp image)[-_ ]?\d+", re.I)


class TextAndMeta(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text, self.skip, self.jsonld, self.canonical, self.robots = [], 0, [], None, ""
        self._in_ld = False
        self._ld_buf = []
        self.titel, self._in_titel, self._titel_fertig = [], False, False
        self.beschreibung = None
        self.bilder: list[dict] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title" and not self.skip and not self._titel_fertig:
            self._in_titel = True
        if tag == "meta" and (a.get("name") or "").lower() == "description" and self.beschreibung is None:
            self.beschreibung = a.get("content") or ""
        if tag == "img":
            self.bilder.append(a)
        if tag in ("script", "style", "noscript", "svg", "template"):
            self.skip += 1
            if tag == "script" and (a.get("type") or "").lower() == "application/ld+json":
                self._in_ld, self._ld_buf = True, []
        if tag == "link" and (a.get("rel") or "").lower() == "canonical":
            self.canonical = a.get("href")
        if tag == "meta" and (a.get("name") or "").lower() in ("robots", "googlebot"):
            self.robots += " " + (a.get("content") or "").lower()

    def handle_endtag(self, tag):
        if tag == "title" and self._in_titel:
            self._in_titel, self._titel_fertig = False, True
        if tag in ("script", "style", "noscript", "svg", "template"):
            self.skip = max(0, self.skip - 1)
            if tag == "script" and self._in_ld:
                self.jsonld.append("".join(self._ld_buf))
                self._in_ld = False

    def handle_data(self, data):
        if self._in_titel:
            self.titel.append(data)
        if self._in_ld:
            self._ld_buf.append(data)
        elif not self.skip:
            self.text.append(data)


def _parser(html: str) -> TextAndMeta:
    p = TextAndMeta()
    try:
        p.feed(html)
    except Exception:
        pass
    return p


def parse_html(html):
    p = _parser(html)
    text = re.sub(r"\s+", " ", " ".join(p.text)).strip()
    types = set()
    for blob in p.jsonld:
        try:
            data = json.loads(blob)
        except Exception:
            continue
        stack = [data]
        while stack:
            item = stack.pop()
            if isinstance(item, list):
                stack.extend(item)
            elif isinstance(item, dict):
                t = item.get("@type")
                if isinstance(t, list):
                    types.update(map(str, t))
                elif t:
                    types.add(str(t))
                stack.extend(v for v in item.values() if isinstance(v, (dict, list)))
    return text, sorted(types), p.canonical


def _leerzeichen(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def seiten_meta(html: str) -> dict:
    """Seitentitel, Meta-Beschreibung, Textlänge (rohes HTML ohne Skripte), Canonical und Meta-Robots."""
    p = _parser(html)
    return {"titel": _leerzeichen("".join(p.titel)), "beschreibung": _leerzeichen(p.beschreibung or ""),
            "text_zeichen": len(_leerzeichen(" ".join(p.text))), "canonical": p.canonical, "robots": p.robots}


def bilder_pruefen(html: str) -> list[dict]:
    """Je <img> (höchstens 30, ohne data:-Quellen und Zählpixel) die Befunde zu Alt-Text und Dateiname:
    alt_fehlt, dekorativ (alt="" – kein Problem), alt_nichtssagend, dateiname_nichtssagend."""
    ergebnis = []
    for a in _parser(html).bilder:
        src = (a.get("src") or "").strip()
        if not src or src.startswith("data:"):
            src = (a.get("data-src") or "").strip()
        if not src or src.startswith("data:") or "1" in (a.get("width"), a.get("height")):
            continue
        datei = unquote(urlparse(src).path.rsplit("/", 1)[-1]).lower()
        stamm = datei.rsplit(".", 1)[0] if "." in datei else datei
        alt = a.get("alt")
        befunde = []
        if alt is None:
            befunde.append("alt_fehlt")
        elif not alt.strip():
            befunde.append("dekorativ")
        elif _leerzeichen(alt).lower() in NICHTSSAGENDE_ALT | {datei, stamm}:
            befunde.append("alt_nichtssagend")
        if NICHTSSAGENDER_DATEINAME.match(stamm) or re.fullmatch(r"[0-9a-f]{16,}", re.sub(r"[-_]", "", stamm)):
            befunde.append("dateiname_nichtssagend")
        ergebnis.append({"src": src, "alt": alt, "befunde": befunde})
        if len(ergebnis) == 30:
            break
    return ergebnis


def _meta_probleme(pfad: str, meta: dict) -> list[str]:
    probleme = []
    if not meta["titel"]:
        probleme.append(f"{pfad} hat keinen Seitentitel (<title>).")
    if not meta["beschreibung"]:
        probleme.append(f"{pfad} hat keine Meta-Beschreibung – Google und KI-Suche nehmen dann irgendeinen Textanfang.")
    return probleme


def _bild_problem(pfad: str, bilder: list[dict]) -> list[str]:
    n = sum(1 for b in bilder if {"alt_fehlt", "alt_nichtssagend"} & set(b["befunde"]))
    if not n:
        return []
    return [f"{n} {'Bild' if n == 1 else 'Bilder'} ohne oder mit nichtssagendem Alt-Text auf {pfad}"]


def norm(url):
    url = (url or "").split("#")[0].split("?")[0].rstrip("/").lower()
    return re.sub(r"^https?://(www\.)?", "", url)


def soft_404_text(basis: str) -> str | None:
    """Text einer sicher nicht vorhandenen Seite, wenn die Website darauf mit 200 antwortet (Soft-404, z. B.
    Single-Page-Apps oder „404 → Startseite“-Plugins); sonst None."""
    status, _, html, _ = fetch(basis + "/schtbr-pruefseite-gibt-es-nicht-7f3a9c", tries=1)
    return parse_html(html)[0] if status == 200 else None


def erste_erreichbare(basis: str, pfade: list[str], soft404: str | None = None) -> str | None:
    """Erster Pfad, der mit 200 antwortet und dabei nicht woandershin weiterleitet (etwa auf die Startseite);
    ein vorangestelltes Sprachkürzel („/de/preise“) und ein Schrägstrich am Ende sind in Ordnung. Auf
    Soft-404-Websites zählt eine Seite nur, wenn ihr Text sich von dem der Fehlerseite unterscheidet."""
    for pfad in pfade:
        status, _, html, final = fetch(basis + pfad, tries=1)
        if status != 200 or not urlparse(final).path.rstrip("/").endswith(pfad.rstrip("/")):
            continue
        if soft404 is not None and parse_html(html)[0] == soft404:
            continue
        return pfad
    return None


def crawl_order(urls):
    """Wichtige Seiten (Preise, Leistungen, Vergleiche, Ratgeber, Blog, Doku) zuerst, dann übrige, dann
    Pflichtseiten (Impressum, Datenschutz …). Innerhalb einer Stufe reihum eine Seite je Bereich, kürzeste
    zuerst, damit 300 Blogartikel die Leistungsseiten nicht verdrängen."""
    tiers = ([], [], [])
    for u in sorted(urls, key=lambda u: (urlparse(u).path.rstrip("/").count("/"), len(u))):
        path = urlparse(u).path.lower()
        tiers[2 if PFLICHTSEITE.search(path) else 0 if WICHTIGE_SEITE.search(path) else 1].append(u)
    ordered = []
    for tier in tiers:
        sections = {}
        for u in tier:
            sections.setdefault((urlparse(u).path.strip("/").split("/") or [""])[0], []).append(u)
        queues = list(sections.values())
        while queues:
            ordered += [q.pop(0) for q in queues]
            queues = [q for q in queues if q]
    return ordered


def crawl(urls, limit):
    urls = list(dict.fromkeys(urls))
    picked = (urls[:2] + crawl_order(urls[2:]))[:limit]
    rows, problems, unreachable = [], [], []
    for u in picked:
        status, headers, html, final = fetch(u)
        if status is None:
            unreachable.append(f"{u}: {_fehlertext(html)}")
            rows.append({"url": u, "status": None, "fehler": html})
            continue
        h = {k.lower(): v for k, v in headers.items()}
        meta = seiten_meta(html) if status == 200 else {"titel": "", "beschreibung": "", "text_zeichen": 0,
                                                         "canonical": None, "robots": ""}
        chars, canonical = meta["text_zeichen"], meta["canonical"]
        noindex = "noindex" in meta["robots"] or "noindex" in (h.get("x-robots-tag") or "").lower()
        rows.append({"url": u, "status": status, "titel": meta["titel"], "beschreibung": meta["beschreibung"],
                     "text_zeichen": chars, "canonical": canonical, "noindex": noindex})
        if status != 200:
            problems.append(f"{u} antwortet mit Status {status}.")
            continue
        if noindex:
            problems.append(f"{u} hat ein noindex – Suchmaschinen und KI-Suche zeigen die Seite nicht.")
        if not canonical:
            problems.append(f"{u} hat kein Canonical-Tag.")
        elif norm(urljoin(final, canonical)) != norm(final):
            problems.append(f"{u} hat ein Canonical auf eine andere Seite ({canonical}).")
        if chars < 200:
            problems.append(f"{u} hat im rohen HTML nur {chars} Zeichen Text (Inhalt braucht JavaScript).")
    return rows, problems, unreachable


def robots_rules(robots_txt):
    """{Kennung klein: [(erlaubt?, pfad), …]} aus einer robots.txt."""
    groups, current, last_was_agent = {}, [], False
    for raw in robots_txt.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        key, val = [s.strip() for s in line.split(":", 1)]
        key = key.lower()
        if key == "user-agent":
            if not last_was_agent:
                current = []
            current.append(val.lower())
            groups.setdefault(val.lower(), [])
            last_was_agent = True
        elif key in ("allow", "disallow"):
            last_was_agent = False
            for agent in current:
                groups[agent].append((key == "allow", val))
        else:
            last_was_agent = False
    return groups


def blocked(groups, token, path="/"):
    rules = groups.get(token.lower())
    if rules is None:
        rules = groups.get("*", [])
    best = None  # längste passende Regel gewinnt; bei Gleichstand gewinnt Allow
    for allow, rule_path in rules:
        if rule_path == "":
            continue
        pattern = re.escape(rule_path).replace(r"\*", ".*")
        if pattern.endswith(r"\$"):
            pattern = pattern[:-2] + "$"
        if re.match(pattern, path):
            if best is None or len(rule_path) > len(best[1]) or (len(rule_path) == len(best[1]) and allow):
                best = (allow, rule_path)
    return bool(best and not best[0])


def related_hosts(domain, urls):
    """docs.- und blog.-Subdomains der Website aus Sitemap oder Links der Startseite."""
    root = domain.removeprefix("www.")
    found = set()
    for u in urls:
        h = urlparse(u).netloc.lower().split(":")[0]
        if h.startswith(("docs.", "blog.")) and h.endswith("." + root):
            found.add(h)
    return sorted(found)


def check_robots(groups, paths):
    """{Kennung: [gesperrte Pfade]} für jede Kennung in ROBOTS_TOKENS."""
    return {token: [p for p in paths if blocked(groups, token, p)] for token in ROBOTS_TOKENS}


def robots_problems(wo, blocked_paths):
    problems = []
    for token, paths in blocked_paths.items():
        if not paths:
            continue
        art, gezeigt = ROBOTS_TOKENS[token], ", ".join(paths)
        if art == "suche":
            problems.append(f"{wo}: robots.txt sperrt {token} für {gezeigt}. {token} holt Seiten für Antworten "
                            "(oder baut den Index, aus dem geantwortet wird) – dieser Dienst kann die Seiten dann "
                            "nicht lesen.")
        elif art == "grounding":
            problems.append(f"{wo}: robots.txt sperrt Google-Extended für {gezeigt}. Damit dürfen auch Gemini-Apps "
                            "und Vertex-AI-Grounding die Seiten nicht nutzen; die Website kann so aus den "
                            "Gemini-Zitaten fallen.")
    return problems


def looks_challenged(status, headers, body):
    h = {k.lower(): v for k, v in headers.items()}
    if status in (403, 429, 503):
        return True
    if "cf-mitigated" in h:
        return True
    return bool(re.search(r"just a moment|attention required|verify you are human|captcha", body[:5000], re.I))


def sitemap_info(base, robots_txt):
    urls = re.findall(r"(?im)^\s*sitemap:\s*(\S+)", robots_txt) or [base + "/sitemap.xml"]
    seen, locs, lastmods, children_read, all_locs, errors, found = set(), 0, [], 0, [], [], []
    queue = list(urls)
    while queue and children_read < 8:
        sm = queue.pop(0)
        if sm in seen:
            continue
        seen.add(sm)
        status, _, body, _ = fetch(sm)
        children_read += 1
        if status is None:
            errors.append(f"{sm}: {_fehlertext(body)}")
            continue
        if status != 200:
            continue
        found.append(sm)
        if "<sitemapindex" in body:
            queue.extend(re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", body))
            continue
        entries = re.findall(r"<url>(.*?)</url>", body, re.S)
        locs += len(entries)
        for e in entries:
            m_loc = re.search(r"<loc>\s*([^<\s]+)", e)
            if m_loc:
                all_locs.append(m_loc.group(1))
            m = re.search(r"<lastmod>\s*([^<\s]+)", e)
            if m:
                lastmods.append(m.group(1)[:10])
    return {
        "gefunden": found,
        "abruffehler": errors,
        "urls": locs,
        "urls_mit_lastmod": len(lastmods),
        "neuestes_lastmod": max(lastmods) if lastmods else None,
        "verschiedene_lastmod_daten": len(set(lastmods)),
        "hinweis": "aus bis zu 8 Sitemap-Dateien gezählt" if children_read >= 8 else "",
    }, all_locs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Technische Prüfung der eigenen Website für schtbr.")
    ap.add_argument("domain", help="Domain des Angebots, z. B. baulotse.de")
    ap.add_argument("--preise", help="Pfad der Preisseite (Standard: /preise, /pricing, /kosten, /tarife probieren)")
    ap.add_argument("--leistungen", help="Pfad der Leistungsseite (Standard: /leistungen, /angebot, /produkt, "
                                         "/funktionen probieren)")
    ap.add_argument("--crawl", type=int, default=0, help="zusätzlich bis zu N Seiten aus der Sitemap prüfen")
    ap.add_argument("--out", help="Ergebnisdatei (z. B. sk_sichtbarkeit/technik.json)")
    ap.add_argument("--ohne-crawler-test", action="store_true",
                    help="keine Abrufe mit den Kennungen der KI-Crawler")
    ap.add_argument("--basis", help="Basis-URL statt https://<domain> (für Tests und Entwicklung)")
    args = ap.parse_args(argv)

    domain = domain_normalisieren(args.domain)
    base = args.basis.rstrip("/") if args.basis else "https://" + domain
    site_host = (urlparse(base).hostname or domain).lower()
    schema = urlparse(base).scheme or "https"
    report, problems, unreachable = {"domain": domain}, [], []

    # Startseite wie ein Browser
    status, headers, html, final_url = fetch(base + "/")
    if status is None:
        print(f"{base} ist nicht erreichbar: {_fehlertext(html)}")
        print("Domain und Internetverbindung prüfen. Es wurde nichts geprüft – nichts hier sagt, dass die Website "
              "ein Problem hat.")
        return 2
    text, schema_types, canonical = parse_html(html) if status == 200 else ("", [], None)
    start_meta = seiten_meta(html) if status == 200 else {"titel": "", "beschreibung": ""}
    report["startseite"] = {"status": status, "finale_url": final_url, "titel": start_meta["titel"],
                            "beschreibung": start_meta["beschreibung"], "text_zeichen": len(text),
                            "schema_typen": schema_types, "canonical": canonical}
    report["bilder"] = {}
    if status == 200:
        problems.extend(_meta_probleme("Die Startseite (/)", start_meta))
        report["bilder"]["/"] = bilder_pruefen(html)
        problems.extend(_bild_problem("/", report["bilder"]["/"]))
    if status != 200:
        problems.append(f"Die Startseite antwortet einem normalen Browser mit Status {status}.")
    else:
        if len(text) < 500:
            problems.append(f"Das rohe HTML der Startseite hat nur {len(text)} Zeichen Text. KI-Crawler, die kein "
                            "JavaScript ausführen, sehen eine fast leere Seite.")
        if not schema_types:
            problems.append("Kein JSON-LD-Schema auf der Startseite (Organization / LocalBusiness / "
                            "SoftwareApplication).")
        if not canonical:
            problems.append("Kein Canonical-Tag auf der Startseite.")

    # Preis- und Leistungsseite
    soft404 = soft_404_text(base) if not (args.preise and args.leistungen) else None
    report["soft_404"] = soft404 is not None
    if args.preise:
        preis_pfad = "/" + args.preise.lstrip("/")
    else:
        preis_pfad = erste_erreichbare(base, PREIS_PFADE, soft404)
    if args.leistungen:
        leistungs_pfad = "/" + args.leistungen.lstrip("/")
    else:
        leistungs_pfad = erste_erreichbare(base, LEISTUNGS_PFADE, soft404)
    soft404_hinweis = (" Die Website antwortet auch auf nicht vorhandene Adressen mit Status 200 (Soft-404); "
                       "eine Seite, die nur die Fehler- oder Startseite zeigt, zählt nicht." if soft404 else "")

    # robots.txt
    r_status, _, robots_txt, _ = fetch(base + "/robots.txt")
    if r_status is None:
        unreachable.append(f"{base}/robots.txt: {_fehlertext(robots_txt)}")
    robots_txt = robots_txt if r_status == 200 else ""
    groups = robots_rules(robots_txt)
    key_paths = list(dict.fromkeys(["/", "/blog/", "/docs/", preis_pfad or PREIS_PFADE[0]]
                                   + ([leistungs_pfad] if leistungs_pfad else [])))
    blocked_paths = check_robots(groups, key_paths)
    report["robots_txt"] = {"status": r_status, "gepruefte_pfade": key_paths,
                            "gesperrte_pfade": {t: p for t, p in blocked_paths.items() if p}}
    problems.extend(robots_problems("Website", blocked_paths))

    # CDN/Firewall: dieselbe Startseite mit den Kennungen der KI-Crawler
    if args.ohne_crawler_test:
        report["crawler_abruf_uebersprungen"] = True
    else:
        report["crawler_abruf"] = {}
        for name, ua in CRAWLER_UAS.items():
            c_status, c_headers, c_body, _ = fetch(base + "/", ua=ua)
            if c_status is None:
                report["crawler_abruf"][name] = {"status": None, "fehler": c_body}
                unreachable.append(f"Startseite als {name}: {_fehlertext(c_body)}")
                continue
            challenged = looks_challenged(c_status, c_headers, c_body)
            report["crawler_abruf"][name] = {"status": c_status, "herausforderung": challenged}
            if status == 200 and challenged:
                problems.append(f"Die Startseite lädt für einen Browser, aber {name} bekommt Status {c_status} oder "
                                "eine Prüfseite. CDN oder Firewall sperren ihn vielleicht, obwohl robots.txt es "
                                "erlaubt (siehe crawler_hinweis).")
    report["crawler_hinweis"] = CRAWLER_HINWEIS

    # llms.txt
    l_status, _, l_body, _ = fetch(base + "/llms.txt", limit=500_000)
    has_llms = l_status == 200 and not l_body.lstrip().lower().startswith(("<!doctype", "<html"))
    report["llms_txt"] = {"status": l_status, "vorhanden": has_llms,
                          "zeilen": len(l_body.splitlines()) if has_llms else 0}

    # Preisseite
    if preis_pfad is None:
        report["preisseite"] = {"pfad": None, "status": None, "text_zeichen": 0, "preise": []}
        problems.append(f"Keine Preisseite unter {', '.join(PREIS_PFADE)} gefunden. Gibt es eine unter anderem Pfad, "
                        "erneut mit --preise <pfad> prüfen; gibt es keine, nennen KI-Antworten eher die Preise der "
                        "Wettbewerber." + soft404_hinweis)
    else:
        p_status, _, p_html, p_url = fetch(base + preis_pfad)
        p_text = parse_html(p_html)[0] if p_status == 200 else ""
        preise = preise_finden(p_text)
        p_meta = seiten_meta(p_html) if p_status == 200 else {"titel": "", "beschreibung": ""}
        report["preisseite"] = {"pfad": preis_pfad, "url": p_url, "status": p_status, "titel": p_meta["titel"],
                                "beschreibung": p_meta["beschreibung"], "text_zeichen": len(p_text),
                                "preise": preise[:12]}
        if p_status == 200:
            problems.extend(_meta_probleme(preis_pfad, p_meta))
            report["bilder"][preis_pfad] = bilder_pruefen(p_html)
            problems.extend(_bild_problem(preis_pfad, report["bilder"][preis_pfad]))
        if p_status == 200 and not preise:
            problems.append(f"Im rohen HTML von {preis_pfad} stehen keine Preise. Zeigt die Seite Preise, stecken sie "
                            "in Bildern oder JavaScript – KI kann sie nicht zitieren.")
        elif p_status is None:
            unreachable.append(f"{p_url}: {_fehlertext(p_html)}")
        elif p_status != 200:
            problems.append(f"{preis_pfad} antwortet mit Status {p_status}. Liegen die Preise woanders, erneut mit "
                            "--preise <pfad> prüfen.")

    # Leistungsseite
    if leistungs_pfad is None:
        report["leistungsseite"] = {"pfad": None, "status": None}
        problems.append(f"Keine Leistungsseite unter {', '.join(LEISTUNGS_PFADE)} gefunden. Gibt es eine unter "
                        "anderem Pfad, erneut mit --leistungen <pfad> prüfen." + soft404_hinweis)
    else:
        s_status, _, s_html, s_url = fetch(base + leistungs_pfad)
        s_meta = seiten_meta(s_html) if s_status == 200 else {"titel": "", "beschreibung": ""}
        report["leistungsseite"] = {"pfad": leistungs_pfad, "url": s_url, "status": s_status,
                                    "titel": s_meta["titel"], "beschreibung": s_meta["beschreibung"]}
        if s_status == 200:
            problems.extend(_meta_probleme(leistungs_pfad, s_meta))
            report["bilder"][leistungs_pfad] = bilder_pruefen(s_html)
            problems.extend(_bild_problem(leistungs_pfad, report["bilder"][leistungs_pfad]))
        if s_status is None:
            unreachable.append(f"{s_url}: {_fehlertext(s_html)}")
        elif s_status != 200:
            problems.append(f"{leistungs_pfad} antwortet mit Status {s_status}.")

    # Sitemap
    report["sitemap"], sitemap_urls = sitemap_info(base, robots_txt)
    sm = report["sitemap"]
    unreachable.extend(sm["abruffehler"])
    if sm["urls"] == 0 and sm["abruffehler"] and not sm["gefunden"]:
        pass  # nicht abrufbar: steht unter nicht_abrufbar, ist kein Befund über die Website
    elif sm["urls"] == 0:
        problems.append("Keine Sitemap gefunden (robots.txt und /sitemap.xml geprüft).")
    elif sm["urls_mit_lastmod"] == 0:
        problems.append("Die Sitemap hat keine Änderungsdaten (lastmod).")
    elif sm["verschiedene_lastmod_daten"] == 1 and sm["urls"] > 20:
        problems.append("Alle Sitemap-Adressen haben dasselbe Änderungsdatum – die Daten sagen nichts aus.")

    # robots.txt auf docs.- und blog.-Subdomains aus Sitemap oder Startseite
    links = [urljoin(final_url, h) for h in re.findall(r"""href\s*=\s*["']([^"']+)""", html)] if status == 200 else []
    report["subdomain_robots_txt"] = {}
    for sub in related_hosts(site_host, sitemap_urls + links):
        s_status, _, s_txt, _ = fetch(f"{schema}://{sub}/robots.txt")
        if s_status is None:
            unreachable.append(f"{schema}://{sub}/robots.txt: {_fehlertext(s_txt)}")
            continue
        s_blocked = check_robots(robots_rules(s_txt if s_status == 200 else ""), ["/"])
        report["subdomain_robots_txt"][sub] = {"status": s_status,
                                               "gesperrte_pfade": {t: p for t, p in s_blocked.items() if p}}
        problems.extend(robots_problems(sub, s_blocked))

    if args.crawl:
        wurzel = site_host.removeprefix("www.")
        same_site = [u for u in sitemap_urls
                     if (urlparse(u).hostname or "").lower().removeprefix("www.").endswith(wurzel)]
        must = [base + "/"] + ([base + preis_pfad] if preis_pfad else [])
        rows, crawl_problems, crawl_unreachable = crawl(
            must + [u for u in same_site if norm(u) not in {norm(m) for m in must}], args.crawl)
        report["crawl"] = rows
        problems.extend(crawl_problems)
        haupt = {norm(base + p) for p in ["/", preis_pfad, leistungs_pfad] if p}
        weitere = [r for r in rows if r.get("status") == 200 and norm(r["url"]) not in haupt]
        for feld, was in (("titel", "Seitentitel"), ("beschreibung", "Meta-Beschreibung")):
            ohne = [r["url"] for r in weitere if not r[feld]]
            if ohne:
                problems.append(f"Weitere geprüfte Seiten ohne {was}: {', '.join(ohne[:5])}"
                                + (f" und {len(ohne) - 5} mehr" if len(ohne) > 5 else "") + ".")
        unreachable.extend(crawl_unreachable)

    report["probleme"] = problems
    report["nicht_abrufbar"] = unreachable

    out = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(out + "\n")
        print(f"Gespeichert: {args.out}")
    else:
        print(out)
    print("\nGefundene Probleme:" if problems else "\nDie automatischen Prüfungen haben keine Probleme gefunden.")
    for p in problems:
        print(" -", p)
    if not args.ohne_crawler_test:
        print("\nHinweis:", CRAWLER_HINWEIS)
    if unreachable:
        print("\nNicht abrufbar (Netzfehler oder Zeitüberschreitung, kein Befund über die Website; mit curl prüfen "
              "oder erneut laufen lassen):")
        for u in unreachable:
            print(" -", u)
    return 0


if __name__ == "__main__":
    sys.exit(main())
