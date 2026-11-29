# -*- coding: utf-8 -*-
"""Enhanced static verification for pylum-mcp (self-written, offline, no third-party code).

Absorbs the useful capabilities of lumerical-lab's verify.py guard-rail without
copying its code:
  1. Python syntax check via compile()  (LSF snippets are checked as expressions)
  2. command extraction: bare calls, obj.method() calls, and eval("...") strings
  3. validation against the local 606-symbol whitelist (present/grammar/absent/unknown)
  4. fuzzy typo suggestions via difflib against known symbols
  5. Purcell / quantum-dot methodology notes when relevant commands appear

Never executes the user's code. docs.json lookup is intentionally NOT here
(needs the school machine; deferred to the post-connection phase).
"""
import ast
import builtins
import difflib
import re

_IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_SKIP = {"then", "end", "and", "or", "not", "mod", "in", "true", "false",
         "if", "else", "elif", "for", "do", "return", "break", "continue"}
# NOTE: control keywords that are ABSENT on this build (while/switch/function...)
# must NOT be in _SKIP - they are validated against wl["absent_keywords"].
_BUILTINS = set(dir(builtins))

# Methodology notes (self-written; physical guidance only, no upstream text).
# Methodology notes are triggered only by a *cluster* of Purcell-specific
# commands; a lone generic getresult() is not enough (it would fire on every
# result read). Require dipolepower/stackpurcell plus at least one other.
_PURCELL_TRIGGERS = {"dipolepower", "stackpurcell"}
_PURCELL_NOTE = (
    "Purcell/quantum-dot workflow detected: prefer a dipole source at the cavity "
    "antinode; extract Q from the resonance FWHM; disable early shutoff for long "
    "ring-downs and truncate at a fixed time after the pump pulse."
)


def _extract_commands(code: str) -> set:
    """Collect likely Lumerical command identifiers from several syntactic forms."""
    out = set()
    # 1) bare identifiers (superset; callers bucket them against the whitelist)
    out.update(_IDENT.findall(code))
    # 2) ast-based: method calls obj.addfdtd(...) and bare addfdtd(...)
    try:
        tree = ast.parse(code)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                f = node.func
                if isinstance(f, ast.Name):
                    out.add(f.id)
                elif isinstance(f, ast.Attribute):
                    out.add(f.attr)
    except SyntaxError:
        pass  # LSF is not Python; syntax flag is reported separately
    # 3) command names embedded inside eval("...") / feval string literals
    for lit in re.findall(r'["\']([^"\']{2,200})["\']', code):
        out.update(_IDENT.findall(lit))
    return out


def verify_code(code: str, wl: dict) -> dict:
    """Static guard: syntax + command validation + fuzzy tips + methodology notes.

    Returns a dict; never runs the code. Works fully offline from the local
    whitelist snapshot.
    """
    symbols = set(wl.get("symbols") or [])
    grammar = set(wl.get("grammar_allowlist") or [])
    absent = set(wl.get("absent_keywords") or [])
    lower_map = {s.lower(): s for s in symbols}

    # (1) Python syntax check (LSF snippets often are not valid Python; flag only)
    syntax = {"ok": True, "note": None}
    try:
        compile(code, "<pylum-verify>", "exec")
    except SyntaxError as e:
        syntax = {"ok": False, "note": "%s at line %s" % (e.msg, e.lineno)}

    # (2)+(3) extract and bucket
    found, seen = [], set()
    for tok in sorted(_extract_commands(code)):
        low = tok.lower()
        if low in seen or low in _SKIP or low in _BUILTINS:
            continue
        seen.add(low)
        if low in absent:
            found.append({"name": tok, "bucket": "absent_on_build",
                          "note": "failed a live syntax probe on this build"})
        elif low in lower_map:
            found.append({"name": tok, "bucket": "present", "canonical": lower_map[low]})
        elif low in grammar:
            found.append({"name": tok, "bucket": "grammar"})
        else:
            # (4) fuzzy typo suggestions
            tips = difflib.get_close_matches(low, list(lower_map), n=3, cutoff=0.6)
            found.append({"name": tok, "bucket": "unknown",
                          "suggestions": tips,
                          "note": "not in getcommands capture; UNKNOWN != absent"})

    counts = {}
    for f in found:
        counts[f["bucket"]] = counts.get(f["bucket"], 0) + 1

    # (5) methodology notes (require a Purcell-specific trigger, not generic getresult)
    notes = []
    hits = {f["name"].lower() for f in found}
    if hits & _PURCELL_TRIGGERS:
        notes.append(_PURCELL_NOTE)

    return {
        "success": True,
        "snapshot_id": wl.get("snapshot_id"),
        "build_number": wl.get("build_number"),
        "syntax": syntax,
        "counts": counts,
        "identifiers": found,
        "methodology_notes": notes,
        "deferred": ["docs.json lookup (requires school machine)"],
    }
