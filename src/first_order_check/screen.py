"""Screen a party against a downloaded copy of the Consolidated Screening List.

The list is published by the U.S. International Trade Administration as a file you download;
this module reads it from disk and never sends a name anywhere. A match is a reason to
review, never a decision: a human checks every candidate against the full entry.
"""

from __future__ import annotations

import csv
import re
import unicodedata
from dataclasses import dataclass
from difflib import SequenceMatcher
from pathlib import Path

STOP = {"inc", "llc", "ltd", "co", "corp", "corporation", "company", "gmbh", "sa", "the", "limited"}


def normalize(name: str) -> str:
    text = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    words = re.findall(r"[a-z0-9]+", text)
    return " ".join(w for w in words if w not in STOP)


@dataclass(frozen=True)
class Entry:
    name: str
    alt_names: tuple[str, ...]
    source: str


@dataclass(frozen=True)
class Candidate:
    entry: Entry
    matched_name: str
    score: float


def read_list(path: Path) -> list[Entry]:
    """Read a CSV with at least a `name` column; `alt_names` (separated by ;) and `source`
    are used when present."""
    out = []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            alts = tuple(a.strip() for a in (row.get("alt_names") or "").split(";") if a.strip())
            out.append(Entry(row["name"].strip(), alts, (row.get("source") or "").strip()))
    return out


def screen(party: str, entries: list[Entry], threshold: float = 0.88) -> list[Candidate]:
    """Every entry whose name or alias is close to the party's name, best first."""
    target = normalize(party)
    found: list[Candidate] = []
    for e in entries:
        best_name, best = "", 0.0
        for name in (e.name, *e.alt_names):
            score = SequenceMatcher(None, target, normalize(name)).ratio()
            if score > best:
                best_name, best = name, score
        if best >= threshold:
            found.append(Candidate(e, best_name, round(best, 3)))
    return sorted(found, key=lambda c: -c.score)
