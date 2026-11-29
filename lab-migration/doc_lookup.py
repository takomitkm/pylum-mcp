# -*- coding: utf-8 -*-
"""Runtime docs lookup for pylum-mcp - reads docs.json from the user's OWN
Lumerical installation; never bundles or redistributes Ansys documentation.

The school machine has C:\\Program Files\\Lumerical\\v241\\api\\python\\docs.json
(665 commands, each {link, text}). We resolve it from LUMERICAL_HOME /
LUMERICAL_INSTALL_DIR / common install paths. If absent, calls degrade cleanly.

Rationale for runtime reading instead of vendoring: docs.json is copyrighted
Ansys documentation. Reading it at runtime from a legitimately installed copy
is use, not redistribution - consistent with UPSTREAM.md's copyright stance.
"""
import json
import os
from functools import lru_cache
from pathlib import Path

_CANDIDATES = [
    lambda: os.environ.get("LUMERICAL_HOME"),
    lambda: os.environ.get("LUMERICAL_INSTALL_DIR"),
    lambda: r"C:\Program Files\Lumerical\v241",
    lambda: r"D:\ENV\Lumerical\v241",
]


def _install_root():
    for f in _CANDIDATES:
        try:
            v = f()
            if v and Path(v).exists():
                return Path(v)
        except Exception:  # noqa: BLE001
            pass
    return None


@lru_cache(maxsize=1)
def _load():
    """Return (docs_dict, source_path) or ({}, reason). Cached per process."""
    root = _install_root()
    if root is None:
        return {}, "no Lumerical install dir found"
    p = root / "api" / "python" / "docs.json"
    if not p.exists():
        # some installs put docs.json at the root
        p2 = root / "docs.json"
        if p2.exists():
            p = p2
        else:
            return {}, "docs.json not found under %s" % root
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(d, dict):
            return {}, "docs.json is not an object"
        return d, str(p)
    except Exception as e:  # noqa: BLE001
        return {}, "docs.json load failed: %s" % e


def doc_keys():
    """Return the set of documented command names (lowercased)."""
    d, _ = _load()
    return {k.lower() for k in d}


def doc_lookup(command: str) -> dict:
    """Return {text, link} for a command, or a clean miss envelope.

    Never raises: failure to find the install/docs is reported as a normal
    result so the MCP call stays responsive.
    """
    d, src = _load()
    if not d:
        return {"success": False, "command": command,
                "error": "docs.json unavailable: %s" % src,
                "hint": "set LUMERICAL_HOME to the version root (e.g. C:\\Program Files\\Lumerical\\v241)"}
    key = command.strip().lower()
    hit = d.get(key)
    if hit is None:
        # case-insensitive fallback already covered by lowercasing the query;
        # docs keys are lowercase, so no further scan needed.
        return {"success": False, "command": command,
                "error": "not in docs.json", "documented_commands": len(d), "source": src}
    if isinstance(hit, dict):
        text = hit.get("text", "")
        link = hit.get("link", "")
    else:
        text, link = str(hit), ""
    return {"success": True, "command": command, "text": text, "link": link,
            "documented_commands": len(d), "source": src}


if __name__ == "__main__":
    print("keys:", len(doc_keys()))
    print(json.dumps(doc_lookup("addfdtd"), ensure_ascii=False)[:400])
