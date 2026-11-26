# -*- coding: utf-8 -*-
"""Static identifier check against the runtime whitelist (see build_whitelist.py).

Buckets:
  present         — in the 606-symbol getcommands capture of build 8.31.3633
  grammar         — LSF keywords / math builtins that getcommands does not list
  absent_on_build — failed a live syntax probe on THIS build (function, while,
                    elseif, switch, continue, median)
  unknown         — not in the capture; UNKNOWN is not absence (getcommands
                    does not list every method/keyword)
"""
import re

_IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")

# words that appear in code but are not LSF commands to check
_SKIP = {"then", "end", "and", "or", "not", "mod", "in", "true", "false"}


def check_commands(code: str, wl: dict) -> dict:
    symbols = set(wl.get("symbols") or [])
    grammar = set(wl.get("grammar_allowlist") or [])
    absent = set(wl.get("absent_keywords") or [])

    found = []
    seen = set()
    for tok in _IDENT.findall(code):
        low = tok.lower()
        if low in seen or low in _SKIP:
            continue
        seen.add(low)
        if low in absent:
            found.append({"name": tok, "bucket": "absent_on_build",
                          "note": "failed a live syntax probe on this build"})
        elif low in symbols:
            found.append({"name": tok, "bucket": "present"})
        elif low in grammar:
            found.append({"name": tok, "bucket": "grammar"})
        else:
            found.append({"name": tok, "bucket": "unknown",
                          "note": "not in the getcommands capture; UNKNOWN != absent — "
                                  "verify with knowledge-mcp lookup_lumerical_compatibility "
                                  "(target_id=lumerical-2024r1-school-capture)"})

    counts = {}
    for f in found:
        counts[f["bucket"]] = counts.get(f["bucket"], 0) + 1
    return {
        "success": True,
        "snapshot_id": wl.get("snapshot_id"),
        "build_number": wl.get("build_number"),
        "counts": counts,
        "identifiers": found,
    }
