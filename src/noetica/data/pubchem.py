"""Minimal PubChem PUG-REST client for CID -> SMILES lookup, with a CSV cache.

SMILES from PubChem are reference data (``DERIVED`` from the CID). The cache
records the retrieval date so the lookup can be audited and repeated.
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import urllib.request
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any

PUG = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{ids}/property/SMILES,ConnectivitySMILES/JSON"
USER_AGENT = "noetica/0.1"
# PubChem renamed properties in 2025: IsomericSMILES -> SMILES,
# CanonicalSMILES -> ConnectivitySMILES. Accept either generation.
_SMILES_KEYS = ("SMILES", "IsomericSMILES", "ConnectivitySMILES", "CanonicalSMILES")


def parse_properties(payload: dict[str, Any]) -> dict[int, str]:
    out: dict[int, str] = {}
    for row in payload["PropertyTable"]["Properties"]:
        smi = next((row[k] for k in _SMILES_KEYS if row.get(k)), None)
        if smi is None:
            raise ValueError(f"no SMILES returned for CID {row.get('CID')}")
        out[int(row["CID"])] = str(smi)
    return out


def fetch_smiles(cids: Sequence[int], *, batch: int = 100) -> dict[int, str]:
    """Look up SMILES for ``cids`` (network)."""
    out: dict[int, str] = {}
    for i in range(0, len(cids), batch):
        ids = ",".join(str(int(c)) for c in cids[i : i + batch])
        req = urllib.request.Request(
            PUG.format(ids=ids), headers={"User-Agent": USER_AGENT}
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            out.update(parse_properties(json.load(resp)))
    missing = set(map(int, cids)) - set(out)
    if missing:
        raise ValueError(f"PubChem returned no SMILES for CIDs {sorted(missing)}")
    return out


def read_cache(path: Path) -> dict[int, str]:
    if not path.is_file():
        return {}
    with path.open(encoding="utf-8", newline="") as fh:
        return {int(r["cid"]): r["smiles"] for r in csv.DictReader(fh)}


def write_cache(path: Path, smiles: dict[int, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    today = dt.date.today().isoformat()
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["cid", "smiles", "source", "retrieved"])
        for cid in sorted(smiles):
            w.writerow([cid, smiles[cid], "pubchem-pug-rest", today])


def smiles_for(cids: Iterable[int], cache: Path) -> dict[int, str]:
    """Return SMILES for ``cids``, fetching only those not already cached."""
    wanted = sorted({int(c) for c in cids})
    cached = read_cache(cache)
    todo = [c for c in wanted if c not in cached]
    if todo:
        cached.update(fetch_smiles(todo))
        write_cache(cache, cached)
    return {c: cached[c] for c in wanted}
