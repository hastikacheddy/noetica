"""Verify every DOI in papers/literature/registry.yaml against Crossref.

For each reference the script:
  1. resolves the DOI via the public Crossref REST API;
  2. compares the registered title with the Crossref title (normalised, fuzzy);
  3. compares the registered year with the Crossref publication year (+/- 1,
     to tolerate online-first vs. issue dates).

Results are written to papers/literature/verification.json. The process exits
non-zero if any reference fails, so it can gate CI or pre-release checks.

Usage:
    python scripts/verify_literature.py [--registry PATH] [--out PATH]

Network access is required; this script is intentionally NOT part of the
unit-test suite.
"""

from __future__ import annotations

import argparse
import datetime as dt
import difflib
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
CROSSREF = "https://api.crossref.org/works/"
USER_AGENT = "noetica-literature-verifier/0.1"
TITLE_THRESHOLD = 0.85


def _normalise(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text)  # strip JATS/HTML tags
    text = text.lower()
    text = re.sub(r"[^a-z0-9 ]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _fetch(doi: str) -> dict[str, Any] | None:
    url = CROSSREF + urllib.parse.quote(doi, safe="")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            payload: dict[str, Any] = json.load(resp)
            return payload["message"]
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise


def _year(message: dict[str, Any]) -> int | None:
    for field in ("published-print", "published-online", "issued", "created"):
        parts = message.get(field, {}).get("date-parts")
        if parts and parts[0] and parts[0][0]:
            return int(parts[0][0])
    return None


def verify(ref: dict[str, Any]) -> dict[str, Any]:
    result: dict[str, Any] = {"key": ref["key"], "doi": ref.get("doi")}
    if not ref.get("doi"):
        result.update(status="no_doi", ok=False)
        return result
    try:
        msg = _fetch(ref["doi"])
    except Exception as exc:  # network errors are reported, not hidden
        result.update(status="error", ok=False, detail=repr(exc))
        return result
    if msg is None:
        result.update(status="doi_not_found", ok=False)
        return result

    cr_title = (msg.get("title") or [""])[0]
    subtitle = (msg.get("subtitle") or [""])[0]
    if subtitle:  # Crossref stores subtitles separately for some publishers
        cr_title = f"{cr_title}: {subtitle}"
    ratio = difflib.SequenceMatcher(
        None, _normalise(ref["title"]), _normalise(cr_title)
    ).ratio()
    cr_year = _year(msg)
    year_ok = cr_year is not None and abs(cr_year - int(ref["year"])) <= 1
    ok = ratio >= TITLE_THRESHOLD and year_ok
    result.update(
        status="verified" if ok else "mismatch",
        ok=ok,
        crossref_title=cr_title,
        crossref_year=cr_year,
        crossref_container=(msg.get("container-title") or [""])[0],
        title_similarity=round(ratio, 3),
    )
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--registry", type=Path, default=ROOT / "papers/literature/registry.yaml"
    )
    parser.add_argument(
        "--out", type=Path, default=ROOT / "papers/literature/verification.json"
    )
    args = parser.parse_args()

    refs = yaml.safe_load(args.registry.read_text(encoding="utf-8"))["references"]
    results = []
    for ref in refs:
        res = verify(ref)
        results.append(res)
        flag = "OK " if res["ok"] else "FAIL"
        print(f"[{flag}] {res['key']:<20} {res['status']}", flush=True)
        time.sleep(0.2)  # be polite to the public API

    report = {
        "checked_at": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"),
        "source": "Crossref REST API",
        "title_threshold": TITLE_THRESHOLD,
        "n_total": len(results),
        "n_verified": sum(r["ok"] for r in results),
        "results": results,
    }
    args.out.write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"\n{report['n_verified']}/{report['n_total']} verified -> {args.out}")
    return 0 if report["n_verified"] == report["n_total"] else 1


if __name__ == "__main__":
    sys.exit(main())
