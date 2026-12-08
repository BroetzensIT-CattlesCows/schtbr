#!/usr/bin/env python3
"""Zählt, welche Angebote jede KI-Antwort nennt (in welcher Reihenfolge) und welche Seiten sie zitiert.

Aufruf: python3 -I auswertung.py sk_sichtbarkeit [--antworten DIR] [--out DATEI]

Liest sk_sichtbarkeit/profil.json, fragen.md und antworten/<quelle>/<id>.md.
Schreibt sk_sichtbarkeit/ergebnisse.json (mit --antworten X: ergebnisse-<X>.json).
Nach dem ersten Lauf wird je Antwort die Liste "empfohlen" von Hand gefüllt (die Angebote, die
die Antwort tatsächlich empfiehlt, in Reihenfolge; [] für keine). Ein neuer Lauf behält diese
Listen und rechnet Empfehlungsquote, ersten Platz und Anteil an Empfehlungen aus.

Port von score_answers.py aus OpenAEO (MIT, Copyright (c) 2026 openaeo contributors).
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import sys
import tempfile
from urllib.parse import urlparse

ID_RE = re.compile(r"^(f|n)\d{2,}(-s\d+)?$")
FRAGE_ID_RE = re.compile(r"^(f|n)\d{2,}$")
URL_RE = re.compile(r"https?://[^\s)\]>\"'<]+")
# Zitat-Etiketten wie "(plankiste.at)" oder "[docs.baulotse.de/start]": ein Zitat, keine Nennung.
LABEL_RE = re.compile(r"[(\[]\s*((?:www\.)?[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z]{2,})(?:/[^\s)\]]*)?\s*[)\]]", re.I)
SATZENDE = re.compile(r"(?<=[.!?])\s+|\n")
OHNE_ANGABE = "ohne_angabe"


# --- Bausteine -------------------------------------------------------------------------------------

def domain_of(url: str) -> str:
    netloc = urlparse(url).netloc.lower().split("@")[-1].split(":")[0]
    return netloc[4:] if netloc.startswith("www.") else netloc


def host(wert: str) -> str:
    """Nackter Host für eine beliebig geschriebene Domain: "https://www.x.de/", "x.de", "X.de" → "x.de"."""
    wert = (wert or "").strip()
    return domain_of(wert if re.match(r"^[a-z][a-z0-9+.-]*://", wert, re.I) else "https://" + wert.lstrip("/"))


def gehoert_zu(d: str, h: str) -> bool:
    return bool(h) and (d == h or d.endswith("." + h))


def _adresse(wert: str) -> str:
    """URL ohne Schema und ohne www., klein geschrieben: "https://www.GitHub.com/a/b/" → "github.com/a/b/"."""
    wert = (wert or "").strip().lower()
    wert = re.sub(r"^[a-z][a-z0-9+.-]*://", "", wert)
    return wert[4:] if wert.startswith("www.") else wert


def namensmuster(name: str) -> re.Pattern:
    """Trifft den Namen auch gebeugt (Genitiv -s, -es, Apostroph) und als Bindestrich-Kompositum
    ("Baulotse-App"), nicht aber mitten in einem anderen Wort ("Baulotsetechnik")."""
    return re.compile(r"(?<![\w.-])" + re.escape(name) + r"(?:es|s|['’])?(?!\w)", re.I)


def sentence_at(text: str, pos: int) -> str:
    start = 0
    for m in SATZENDE.finditer(text):
        if m.end() <= pos:
            start = m.end()
        elif m.start() >= pos:
            return text[start:m.start()]
    return text[start:]


def verwechslungswoerter(eintraege) -> list[str]:
    """nicht_verwechseln_mit: Namen oder Objekte {"name", "domain", "woerter"}."""
    woerter = []
    for e in eintraege or []:
        if isinstance(e, str):
            woerter.append(e)
        elif isinstance(e, dict):
            woerter += [e.get("name") or "", e.get("domain") or ""] + list(e.get("woerter") or [])
    return [w.strip().lower() for w in woerter if w and w.strip()]


def verwechslung_aufteilen(woerter: list[str], eigene_namen: list[str]) -> tuple[list[re.Pattern], list[str]]:
    """Trennt die Verwechslungswörter in brauchbare (als Muster, Treffer nur am Wortanfang: „Abbruch“ trifft
    „Abbrucharbeiten“, „lotse“ aber nicht „Baulotse“) und ignorierte: Ein Wort, das im Namen des Angebots oder
    einer Variante steckt („Baulotse“ für eine gleichnamige Firma), stünde in jedem Satz über das Angebot."""
    namen = [n.strip().lower() for n in eigene_namen if n and n.strip()]
    muster, ignoriert = [], []
    for w in dict.fromkeys(woerter):
        if any(w in n for n in namen):
            ignoriert.append(w)
        else:
            muster.append(re.compile(r"(?<!\w)" + re.escape(w), re.I))
    return muster, ignoriert


def eigene_seite(url: str, domain: str, eigene_adressen: list[str]) -> bool:
    """True, wenn die URL zur Domain des Angebots (oder einer Subdomain) gehört oder unter einer der
    eigenen Adressen liegt (z. B. "github.com/beispiel/baulotse" für ein Repo)."""
    if gehoert_zu(host(url), host(domain)):
        return True
    adresse = _adresse(url)
    for eintrag in eigene_adressen or []:
        e = _adresse(eintrag).rstrip("/")
        if e and (adresse == e or adresse.startswith((e + "/", e + "?", e + "#"))):
            return True
    return False


def _hat_pfad(wert: str) -> bool:
    return bool(urlparse(wert if "://" in wert else "https://" + wert).path.strip("/"))


def lade_profil(pfad: str) -> dict:
    with open(pfad, encoding="utf-8-sig") as f:
        profil = json.load(f)
    if not isinstance(profil, dict) or not str(profil.get("angebot") or "").strip():
        raise ValueError(f"{pfad}: Pflichtfeld „angebot“ fehlt.")
    profil.setdefault("varianten", [])
    profil.setdefault("eigene_adressen", [])
    profil.setdefault("nicht_verwechseln_mit", [])
    profil["varianten"] = list(profil["varianten"] or [])
    profil["eigene_adressen"] = list(profil["eigene_adressen"] or [])
    domain = str(profil.get("domain") or "").strip()
    # Eine Adresse mit Pfad (z. B. ein Repo auf github.com) ist keine eigene Domain: sonst zählte jede
    # Quelle auf github.com als eigene Seite.
    if domain and _hat_pfad(domain):
        if _adresse(domain).rstrip("/") not in [_adresse(a).rstrip("/") for a in profil["eigene_adressen"]]:
            profil["eigene_adressen"].append(_adresse(domain).rstrip("/"))
        domain = ""
    profil["domain"] = domain
    wettbewerber = {}
    for name, wert in (profil.get("wettbewerber") or {}).items():
        wert = dict(wert) if isinstance(wert, dict) else {"domain": wert or ""}
        wert["domain"] = str(wert.get("domain") or "").strip()
        wert["varianten"] = list(wert.get("varianten") or [])
        wert["adressen"] = [_adresse(a).rstrip("/") for a in (wert.get("adressen") or [])]
        # Wie beim Angebot: ein Wettbewerber, der nur als Repo existiert, belegt nicht ganz github.com.
        if wert["domain"] and _hat_pfad(wert["domain"]):
            wert["adressen"].append(_adresse(wert["domain"]).rstrip("/"))
            wert["domain"] = ""
        wettbewerber[name] = wert
    profil["wettbewerber"] = wettbewerber
    return profil


def lade_fragen(pfad: str) -> dict[str, dict]:
    fragen: dict[str, dict] = {}
    if not os.path.exists(pfad):
        return fragen
    with open(pfad, encoding="utf-8-sig") as f:
        for zeile in f:
            zellen = [z.strip() for z in zeile.strip().strip("|").split("|")]
            if len(zellen) >= 2 and FRAGE_ID_RE.fullmatch(zellen[0]):
                fragen[zellen[0]] = {
                    "frage": zellen[1],
                    "typ": zellen[2] if len(zellen) > 2 else "",
                    "worte": zellen[3] if len(zellen) > 3 else "",
                }
    return fragen


def lies_antwort(pfad: str) -> tuple[dict, str]:
    """Liest eine Antwortdatei: optionaler Kopf zwischen ---Zeilen (schluessel: wert), BOM und
    Windows-Zeilenenden werden entfernt."""
    with open(pfad, "rb") as f:
        text = f.read().decode("utf-8-sig", errors="replace")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    kopf: dict = {}
    zeilen = text.split("\n")
    if zeilen and zeilen[0].strip() == "---":
        for i, zeile in enumerate(zeilen[1:], start=1):
            if zeile.strip() == "---":
                for k in zeilen[1:i]:
                    if ":" in k:
                        schluessel, _, wert = k.partition(":")
                        kopf[schluessel.strip()] = wert.strip()
                text = "\n".join(zeilen[i + 1:])
                break
    return kopf, text.lstrip("\n")


def kurze_namen(profil: dict) -> list[str]:
    namen = [profil["angebot"]] + list(profil.get("varianten") or [])
    for name, wert in (profil.get("wettbewerber") or {}).items():
        namen += [name] + list((wert or {}).get("varianten") or [])
    gesehen, kurz = set(), []
    for n in namen:
        n = str(n).strip()
        if n and len(n) <= 3 and n.lower() not in gesehen:
            gesehen.add(n.lower())
            kurz.append(n)
    return kurz


# --- Auswertung ------------------------------------------------------------------------------------

def _quote(zeilen: list[dict], schluessel: str) -> str:
    return f"{sum(1 for z in zeilen if z[schluessel])}/{len(zeilen)}" if zeilen else "0/0"


def _antwortdateien(antworten_dir: str):
    """(quelle, dateiname, pfad) für alle .md/.txt in antworten/<quelle>/, sortiert."""
    for quelle in sorted(os.listdir(antworten_dir)):
        qdir = os.path.join(antworten_dir, quelle)
        if not os.path.isdir(qdir):
            continue
        for dateiname in sorted(os.listdir(qdir)):
            if dateiname.endswith((".md", ".txt")):
                yield quelle, dateiname, os.path.join(qdir, dateiname)


def google_treffer_ordner(ordner: str, antworten_dir: str) -> str:
    """antworten/ → google-treffer/, antworten-2026-12-21/ → google-treffer-2026-12-21/."""
    name = os.path.basename(os.path.normpath(antworten_dir))
    rest = name[len("antworten"):] if name.startswith("antworten") else ""
    return os.path.join(ordner, "google-treffer" + rest)


def lade_google_treffer(gdir: str) -> dict[str, list[str]]:
    """Je Frage-ID die URLs der von Hand kopierten Google-Treffer, in Reihenfolge."""
    treffer: dict[str, list[str]] = {}
    if not os.path.isdir(gdir):
        return treffer
    for dateiname in sorted(os.listdir(gdir)):
        stamm, endung = os.path.splitext(dateiname)
        if endung in (".md", ".txt") and FRAGE_ID_RE.fullmatch(stamm):
            _, text = lies_antwort(os.path.join(gdir, dateiname))
            treffer[stamm] = [u.rstrip(".,;:") for u in URL_RE.findall(text)]
    return treffer


def auswerten(ordner: str, antworten_dir: str, bisher: dict | None) -> dict:
    """Rechnet die Auswertung für einen Lauf; schreibt nichts.

    Alle Kennzahlen rechnen nur mit Stichprobe 1; weitere Stichproben stehen unter "stichproben".
    Startlauf (profil "oeffentlich": false): keine Quoten zum eigenen Angebot, dafür "name_bereits_genannt".
    """
    profil = lade_profil(os.path.join(ordner, "profil.json"))
    fragen = lade_fragen(os.path.join(ordner, "fragen.md"))
    if not os.path.isdir(antworten_dir):
        raise FileNotFoundError(f"Kein Antworten-Ordner unter {antworten_dir}")

    # Von Hand gefüllte Listen, auch solche, deren Antwortdatei beim letzten Lauf fehlte (verwaist).
    behalten = {}
    for z in (((bisher or {}).get("zusammenfassung") or {}).get("verwaiste_empfehlungen") or []) + list(
            (bisher or {}).get("antworten", []) or []):
        if isinstance(z, dict):
            behalten[(z.get("quelle"), z.get("id"), z.get("stichprobe", 1))] = z

    ich = profil["angebot"]
    startlauf = profil.get("oeffentlich") is False
    verfolgt = {ich: {"domain": host(profil.get("domain", "")), "varianten": profil["varianten"],
                      "adressen": profil["eigene_adressen"]}}
    for name, wert in profil["wettbewerber"].items():
        verfolgt[name] = {"domain": host(wert["domain"]), "varianten": wert["varianten"],
                          "adressen": wert["adressen"]}
    muster = {n: [namensmuster(n)] + [namensmuster(v) for v in w["varianten"]] for n, w in verfolgt.items()}
    nicht_ich, ignoriert = verwechslung_aufteilen(verwechslungswoerter(profil.get("nicht_verwechseln_mit")),
                                                  [ich] + list(profil["varianten"]))
    eigene_domain, eigene_adressen = profil["domain"], profil["eigene_adressen"]
    # Jede Schreibweise eines verfolgten Angebots, klein, für die von Hand gefüllten Listen.
    kanonisch: dict[str, str] = {}
    for n, w in verfolgt.items():
        for k in [n] + list(w["varianten"]) + ([w["domain"]] if w["domain"] else []) + list(w["adressen"]):
            kanonisch.setdefault(str(k).strip().lower(), n)
    # Namen mit Punkt („Bau.Kiste“) sehen aus wie Domains: in Klammern oder als Linktext sind sie eine Nennung.
    namen_klein = {str(k).strip().lower() for n, w in verfolgt.items() for k in [n] + list(w["varianten"])}

    zeilen, uebersprungen = [], []
    for quelle, dateiname, pfad in _antwortdateien(antworten_dir):
        stamm = os.path.splitext(dateiname)[0]
        if not ID_RE.fullmatch(stamm):
            uebersprungen.append(f"{quelle}/{dateiname}: Dateiname passt nicht (f01, n01, f01-s2 …)")
            continue
        kopf, text = lies_antwort(pfad)
        if not text.strip():
            uebersprungen.append(f"{quelle}/{dateiname}: leer")
            continue
        id_, _, sk = stamm.partition("-s")
        try:
            stichprobe = int(sk) if sk else int(kopf.get("stichprobe") or 1)
        except ValueError:
            stichprobe = 1
        # Namen nur im Fließtext suchen: URLs und Zitat-Etiketten ausblenden.
        prosa = URL_RE.sub(lambda m: " " * len(m.group(0)), text)
        etiketten = []

        def _etikett(m):
            if m.group(1).lower().removeprefix("www.") in namen_klein:
                return m.group(0)
            etiketten.append(m.group(1))
            return " " * len(m.group(0))

        prosa = LABEL_RE.sub(_etikett, prosa)
        erste, andere_firma = {}, []
        for name, pats in muster.items():
            treffer = []
            for p in pats:
                for m in p.finditer(prosa):
                    satz = sentence_at(prosa, m.start())
                    if name == ich and any(w.search(satz) for w in nicht_ich):
                        andere_firma.append(satz.strip()[:120])
                        continue
                    treffer.append(m.start())
            if treffer:
                erste[name] = min(treffer)
        reihenfolge = sorted(erste, key=erste.get)
        urls = sorted(set(u.rstrip(".,;:") for u in URL_RE.findall(text)))
        domains = sorted(set([domain_of(u) for u in urls if domain_of(u)] + [host(e) for e in etiketten]))
        fremd = set()
        for adresse in urls + ["https://" + e for e in etiketten]:
            d = domain_of(adresse)
            if d and not eigene_seite(adresse, eigene_domain, eigene_adressen) and not any(
                    eigene_seite(adresse, w["domain"], w["adressen"]) for n, w in verfolgt.items() if n != ich):
                fremd.add(d)
        meta = fragen.get(id_, {})
        alt = behalten.get((quelle, id_, stichprobe), {})
        zeilen.append({
            "quelle": quelle, "id": id_, "stichprobe": stichprobe, "modell": kopf.get("modell"),
            "frage": meta.get("frage", ""),
            "typ": meta.get("typ") or ("name" if id_.startswith("n") else ""),
            "worte": meta.get("worte", ""),
            "genannt_in_reihenfolge": reihenfolge,
            "angebot_genannt": ich in erste,
            "position_unter_genannten": (reihenfolge.index(ich) + 1) if ich in erste else None,
            "eigene_seite_zitiert": any(eigene_seite(u, eigene_domain, eigene_adressen) for u in urls)
            or any(eigene_seite(e, eigene_domain, eigene_adressen) for e in etiketten),
            "zitierte_domains": domains, "zitierte_urls": urls,
            "gesucht": bool(urls or etiketten),
            "uebersprungen_andere_firma": andere_firma,
            "keiner_genannt": not reihenfolge,
            # Von Hand füllen: Angebote, die diese Antwort empfiehlt, in Reihenfolge. [] heißt: keins.
            "empfohlen": alt.get("empfohlen"),
            "_fremd": sorted(fremd),
        })

    vorhanden = {(z["quelle"], z["id"], z["stichprobe"]) for z in zeilen}
    verwaist = [{"quelle": k[0], "id": k[1], "stichprobe": k[2], "empfohlen": z["empfohlen"]}
                for k, z in behalten.items() if k not in vorhanden and isinstance(z.get("empfohlen"), list)]

    sichtbar = [z for z in zeilen if z["typ"] != "name" and z["stichprobe"] == 1]
    zus: dict = {"startlauf": startlauf, "antworten": len(sichtbar)}
    if not startlauf:
        zus["angebot_genannt"] = _quote(sichtbar, "angebot_genannt")
        zus["eigene_seite_zitiert"] = _quote(sichtbar, "eigene_seite_zitiert")
        zus["zuerst_genannt"] = (f"{sum(1 for z in sichtbar if z['genannt_in_reihenfolge'][:1] == [ich])}"
                                 f"/{len(sichtbar)}")
    for feld, fach in (("quelle", "nach_quelle"), ("typ", "nach_typ"), ("worte", "nach_worte")):
        gruppen = collections.defaultdict(list)
        for z in sichtbar:
            gruppen[z[feld] or OHNE_ANGABE].append(z)
        zus[fach] = {k: ({"antworten": len(v)} if startlauf else
                         {"genannt": _quote(v, "angebot_genannt"),
                          "eigene_seite_zitiert": _quote(v, "eigene_seite_zitiert")})
                     for k, v in sorted(gruppen.items())}
    if startlauf:
        zus["name_bereits_genannt"] = [f"{z['quelle']}/{z['id']}" for z in sichtbar if z["angebot_genannt"]]
    stich = collections.defaultdict(list)
    for z in zeilen:
        if z["typ"] != "name":
            stich[(z["id"], z["quelle"])].append(z)
    zus["stichproben"] = {}
    for (id_, quelle), gruppe in sorted(stich.items()):
        if len(gruppe) > 1:
            zus["stichproben"].setdefault(id_, {})[quelle] = (len(gruppe) if startlauf else
                f"{sum(1 for z in gruppe if z['angebot_genannt'])}/{len(gruppe)}")
    zus["nennungen_je_angebot"] = dict(collections.Counter(
        n for z in sichtbar for n in z["genannt_in_reihenfolge"]).most_common())
    fremd = collections.Counter(d for z in sichtbar for d in z["_fremd"])
    zus["top_fremddomains"] = [[d, c] for d, c in fremd.most_common(15)]
    zus["antworten_ohne_bekannte_namen"] = [f"{z['quelle']}/{z['id']}" for z in sichtbar if z["keiner_genannt"]]

    # Empfehlungen, sobald die Listen von Hand gefüllt sind. Namen werden ohne Rücksicht auf
    # Groß/Klein über Varianten und Domains zugeordnet; die Liste selbst bleibt, wie sie ist.
    unbekannt = collections.Counter()
    for z in zeilen:
        liste = z["empfohlen"]
        if isinstance(liste, list):
            zugeordnet = []
            for eintrag in liste:
                k = kanonisch.get(str(eintrag).strip().lower())
                if k is None:
                    unbekannt[str(eintrag)] += 1
                    k = str(eintrag)
                if k not in zugeordnet:
                    zugeordnet.append(k)
            z["empfohlen_zugeordnet"] = zugeordnet
        else:
            z["empfohlen_zugeordnet"] = None
        z["einstufung"] = (None if startlauf or not isinstance(liste, list) else
                           "empfohlen" if ich in z["empfohlen_zugeordnet"] else
                           "genannt" if z["angebot_genannt"] else "nicht_genannt")
    gefuellt = [z for z in sichtbar if isinstance(z["empfohlen"], list)]
    zus["empfehlungslisten_gefuellt"] = f"{len(gefuellt)}/{len(sichtbar)}"
    if gefuellt:
        alle = collections.Counter(n for z in gefuellt for n in z["empfohlen_zugeordnet"])
        summe = sum(alle.values())
        meine = [z for z in gefuellt if ich in z["empfohlen_zugeordnet"]]
        if not startlauf:
            zus["angebot_empfohlen"] = f"{len(meine)}/{len(gefuellt)}"
            zus["genannt_nicht_empfohlen"] = (f"{sum(1 for z in gefuellt if z['einstufung'] == 'genannt')}"
                                              f"/{len(gefuellt)}")
            zus["zuerst_empfohlen"] = (f"{sum(1 for z in gefuellt if z['empfohlen_zugeordnet'][:1] == [ich])}"
                                       f"/{len(gefuellt)}")
            zus["positionen_wenn_empfohlen"] = [
                f"{z['empfohlen_zugeordnet'].index(ich) + 1} von {len(z['empfohlen_zugeordnet'])}" for z in meine]
        zus["anteil_empfehlungen"] = ({n: f"{100 * c / summe:.1f}%" for n, c in alle.most_common()}
                                      if summe else {})
        zus["keine_empfehlung"] = [f"{z['quelle']}/{z['id']}" for z in gefuellt if not z["empfohlen_zugeordnet"]]
        for feld, fach in (("quelle", "nach_quelle"), ("typ", "nach_typ"), ("worte", "nach_worte")):
            for k, v in zus[fach].items():
                gruppe = [z for z in gefuellt if (z[feld] or OHNE_ANGABE) == k]
                if not startlauf:
                    v["empfohlen"] = f"{sum(1 for z in gruppe if ich in z['empfohlen_zugeordnet'])}/{len(gruppe)}"
    zus["google_treffer"], zus["google_eigene_position"] = {}, {}
    for id_, urls in lade_google_treffer(google_treffer_ordner(ordner, antworten_dir)).items():
        domains: list[str] = []
        for u in urls:
            if domain_of(u) and domain_of(u) not in domains:
                domains.append(domain_of(u))
        zus["google_treffer"][id_] = domains
        zus["google_eigene_position"][id_] = next(
            (i for i, u in enumerate(urls, 1) if eigene_seite(u, eigene_domain, eigene_adressen)), None)
    zus["unbekannte_empfohlene_namen"] = dict(unbekannt.most_common())
    zus["uebersprungene_dateien"] = uebersprungen
    zus["kurze_namen"] = kurze_namen(profil)
    zus["verwechslungswoerter_ignoriert"] = ignoriert
    zus["verwaiste_empfehlungen"] = sorted(verwaist, key=lambda v: (v["quelle"], v["id"], v["stichprobe"]))

    for z in zeilen:
        del z["_fremd"]
    return {"angebot": ich, "zusammenfassung": zus, "antworten": zeilen}


# --- Kommandozeile ---------------------------------------------------------------------------------

def _schreiben(pfad: str, daten: dict) -> None:
    """Schreibt erst in eine Temp-Datei daneben und ersetzt dann: von Hand gefüllte Listen gehen nie
    durch einen halb geschriebenen Lauf verloren."""
    ordner = os.path.dirname(os.path.abspath(pfad))
    fd, tmp = tempfile.mkstemp(prefix=".ergebnisse-", suffix=".json", dir=ordner)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(daten, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(tmp, pfad)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def _ausgeben(ergebnis: dict, pfad: str) -> None:
    zus, zeilen, ich = ergebnis["zusammenfassung"], ergebnis["antworten"], ergebnis["angebot"]
    print(f"{'quelle':<10} {'id':<7} {'typ':<12} {'worte':<8} {'pos':<4} {'zitiert':<8} genannt (Reihenfolge)")
    for z in zeilen:
        id_ = z["id"] + (f"-s{z['stichprobe']}" if z["stichprobe"] != 1 else "")
        pos = str(z["position_unter_genannten"] or "-")
        print(f"{z['quelle']:<10} {id_:<7} {z['typ']:<12} {z['worte']:<8} {pos:<4} "
              f"{'ja' if z['eigene_seite_zitiert'] else 'nein':<8} "
              f"{', '.join(z['genannt_in_reihenfolge']) or '(keiner der bekannten)'}")
    print(f"\nAntworten ohne Namensfragen: {zus['antworten']}"
          + (f" | genannt: {zus['angebot_genannt']} | eigene Seite zitiert: {zus['eigene_seite_zitiert']}"
             f" | zuerst genannt: {zus['zuerst_genannt']}" if "angebot_genannt" in zus else ""))
    if zus["startlauf"]:
        print("Startlauf: keine Quoten zum eigenen Angebot. Geplanter Name schon genannt in: "
              + (", ".join(zus["name_bereits_genannt"]) or "keiner Antwort"))
    print("Nennungen je Angebot:", zus["nennungen_je_angebot"])
    if zus["stichproben"]:
        print("Weitere Stichproben " + ("(Anzahl):" if zus["startlauf"] else "(Angebot genannt):"),
              zus["stichproben"])
    if zus["google_treffer"]:
        print("Google-Treffer, eigene Position:", zus["google_eigene_position"])
    print("Häufigste fremde Quellen:", zus["top_fremddomains"][:10])
    if zus["uebersprungene_dateien"]:
        print("Übersprungen:", "; ".join(zus["uebersprungene_dateien"]))
    n_andere = sum(len(z["uebersprungen_andere_firma"]) for z in zeilen)
    if n_andere:
        print(f"{n_andere} Nennung(en) von {ich} in Sätzen über eine gleichnamige andere Firma nicht gezählt "
              "(siehe uebersprungen_andere_firma in der Ergebnisdatei).")
    if zus["verwechslungswoerter_ignoriert"]:
        print("\nWARNUNG: Diese Wörter aus nicht_verwechseln_mit stecken im Namen des Angebots und werden ignoriert: "
              + ", ".join(zus["verwechslungswoerter_ignoriert"])
              + ". Für eine gleichnamige Firma lieber Ort, Rechtsform oder Branche als Wörter eintragen.")
    if zus["verwaiste_empfehlungen"]:
        print("\nWARNUNG: Gefüllte Listen 'empfohlen' ohne Antwortdatei (umbenannt oder gelöscht?): "
              + ", ".join(f"{v['quelle']}/{v['id']}" + (f"-s{v['stichprobe']}" if v["stichprobe"] != 1 else "")
                          for v in zus["verwaiste_empfehlungen"])
              + ". Sie bleiben unter verwaiste_empfehlungen erhalten und kehren zurück, sobald die Datei wieder da ist.")
    if zus["kurze_namen"]:
        print(f"\nHinweis: Sehr kurze Namen treffen leicht andere Wörter: {', '.join(zus['kurze_namen'])}. "
              "Treffer von Hand prüfen oder längere Varianten ins Profil schreiben.")
    unbekannt = zus["unbekannte_empfohlene_namen"]
    if unbekannt:
        print("\n" + "!" * 72)
        print("WARNUNG: Diese Namen in den Listen 'empfohlen' passen zu keinem Angebot im Profil:")
        for n, c in unbekannt.items():
            print(f"  {n!r} in {c} Antwort(en)")
        print("Sie zählen als eigene Angebote. Ist einer ein Tippfehler oder eine andere Schreibweise, korrigiere")
        print("ihn oder trage ihn als Variante ein. Ist es ein echter Wettbewerber: ins Profil und neu laufen lassen.")
        print("!" * 72)
    offen = zus["antworten"] - int(zus["empfehlungslisten_gefuellt"].split("/")[0])
    if offen > 0:
        print(f"\nGespeichert: {pfad}. Bei {offen} von {zus['antworten']} Antworten fehlt noch die Liste "
              "'empfohlen': Antwort lesen, empfohlene Angebote in Reihenfolge eintragen ([] für keins), "
              "dann erneut laufen lassen – die Listen bleiben erhalten.")
    elif "angebot_empfohlen" in zus:
        print(f"\nGespeichert: {pfad}. Empfohlen: {zus['angebot_empfohlen']} | zuerst: {zus['zuerst_empfohlen']}"
              f" | Anteil an Empfehlungen: {zus['anteil_empfehlungen'].get(ich, '0%')}")
    else:
        print(f"\nGespeichert: {pfad}.")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Wertet die gesammelten Antworten eines schtbr-Laufs aus.")
    ap.add_argument("ordner", help="der Ordner sk_sichtbarkeit/")
    ap.add_argument("--antworten", help="Antworten-Ordner (Standard: <ordner>/antworten)")
    ap.add_argument("--out", help="Ergebnisdatei (Standard: ergebnisse.json bzw. ergebnisse-<antworten>.json)")
    args = ap.parse_args(argv)

    antworten_dir = args.antworten or os.path.join(args.ordner, "antworten")
    if args.out:
        pfad = args.out
    elif args.antworten:
        pfad = os.path.join(args.ordner, f"ergebnisse-{os.path.basename(os.path.normpath(antworten_dir))}.json")
    else:
        pfad = os.path.join(args.ordner, "ergebnisse.json")

    bisher = None
    if os.path.exists(pfad):
        try:
            with open(pfad, encoding="utf-8-sig") as f:
                bisher = json.load(f)
            if not isinstance(bisher, dict):
                raise ValueError("kein JSON-Objekt")
        except (ValueError, UnicodeDecodeError) as fehler:
            print(f"FEHLER: {pfad} ist kein gültiges JSON ({fehler}). Bitte reparieren oder wegschieben – "
                  "die Datei kann von Hand gefüllte Listen enthalten. Nichts geändert.", file=sys.stderr)
            return 2
    try:
        ergebnis = auswerten(args.ordner, antworten_dir, bisher)
    except (OSError, ValueError) as fehler:
        print(f"FEHLER: {fehler}", file=sys.stderr)
        return 1
    _schreiben(pfad, ergebnis)
    _ausgeben(ergebnis, pfad)
    return 0


if __name__ == "__main__":
    sys.exit(main())
