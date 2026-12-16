#!/usr/bin/env python3
"""Add new papers from ORCID to publications.yml.

Reads the ORCID iD from publications-config.yml, lists the DOIs on that public
ORCID record, and for every DOI not already in publications.yml looks up the
citation on Crossref and adds a new entry at the top of the file. The GitHub
workflow then opens a pull request so a person can check the entry (for
example, mark the student coauthors) before it goes live.

Run by hand with:  python scripts/update_publications.py
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PUBS = ROOT / "publications.yml"
CONFIG = ROOT / "publications-config.yml"
UA = "cannonlab-website-publication-sync/1.0"


def get_json(url, accept="application/json"):
    req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def orcid_dois(orcid):
    data = get_json(f"https://pub.orcid.org/v3.0/{orcid}/works")
    dois = set()
    for group in data.get("group", []):
        for ext in group.get("external-ids", {}).get("external-id", []):
            if ext.get("external-id-type") == "doi":
                dois.add(normalize(ext.get("external-id-value", "")))
    return {d for d in dois if d}


def normalize(doi):
    doi = doi.strip().lower()
    return re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", doi)


def crossref_entry(doi):
    msg = get_json(f"https://api.crossref.org/works/{doi}")["message"]
    return entry_from_crossref(msg, doi)


def entry_from_crossref(msg, doi):
    authors = []
    for a in msg.get("author", []):
        name = " ".join(x for x in [a.get("given"), a.get("family")] if x) or a.get("name", "")
        authors.append(name)
    title = re.sub(r"<[^>]+>", "", (msg.get("title") or [""])[0]).strip()
    journal = (msg.get("short-container-title") or msg.get("container-title") or [""])[0]
    parts = (msg.get("issued") or msg.get("published") or {}).get("date-parts", [[None]])
    year = parts[0][0]
    entry = {
        "title": title,
        "authors": ", ".join(authors),
        "students": [],
        "journal": journal,
        "year": year,
    }
    if msg.get("volume"):
        entry["volume"] = str(msg["volume"])
    pages = msg.get("page") or msg.get("article-number")
    entry["pages"] = str(pages).replace("-", "–") if pages else "ASAP"
    entry["doi"] = doi
    entry["section"] = "oxy"
    return entry


def to_yaml_block(entry):
    text = yaml.safe_dump([entry], sort_keys=False, allow_unicode=True, width=1000)
    note = "# NEW from ORCID: check the author list, add * after corresponding authors,\n# and list Oxy undergraduate coauthors under students.\n"
    abbrev = re.sub(r"[^a-z]", "", (entry.get("journal") or "paper").lower())[:12] or "paper"
    image = (
        f"  # GRAPHICAL ABSTRACT: save the TOC graphic from https://doi.org/{entry['doi']}\n"
        f"  # into assets/pubs/{entry['year']}-{abbrev}.png, then remove the # below:\n"
        f"  # image: /assets/pubs/{entry['year']}-{abbrev}.png\n"
    )
    return note + text + image


def main():
    config = yaml.safe_load(CONFIG.read_text()) or {}
    orcid = (config.get("orcid") or "").strip()
    if not orcid:
        print("No ORCID iD set in publications-config.yml; nothing to do.")
        return 0
    ignore = {normalize(d) for d in config.get("ignore_dois") or []}
    text = PUBS.read_text()
    existing = {normalize(p["doi"]) for p in yaml.safe_load(text) or [] if p.get("doi")}
    new = sorted(orcid_dois(orcid) - existing - ignore)
    if not new:
        print("No new publications.")
        return 0
    blocks = []
    for doi in new:
        try:
            blocks.append(to_yaml_block(crossref_entry(doi)))
            print("Added", doi)
        except Exception as exc:  # keep going if one DOI fails
            print("Could not look up", doi, exc, file=sys.stderr)
    if not blocks:
        return 0
    # insert the new entries above the first existing entry, keeping the header comments
    idx = text.find("\n- ")
    head, tail = (text[: idx + 1], text[idx + 1 :]) if idx >= 0 else (text + "\n", "")
    PUBS.write_text(head + "\n".join(blocks) + "\n" + tail)
    return 0


if __name__ == "__main__":
    sys.exit(main())
