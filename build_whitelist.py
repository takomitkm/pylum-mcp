# -*- coding: utf-8 -*-
"""Build pylum-mcp whitelist.json from the rag-102 capability snapshot (evidence, not guesses).

Inputs (read-only):
  rag-102/capabilities/snapshots/lumerical-2024r1-school-20261110/commands.json      (606 getcommands symbols)
  rag-102/capabilities/snapshots/lumerical-2024r1-school-20261110/syntax_probes.json (keyword truth)
  rag-102/capabilities/snapshots/lumerical-2024r1-school-20261110/environment.json   (build number)

Output: pylum-mcp/whitelist.json
"""
import json
import sys
from pathlib import Path

SNAP = Path(r"S:\apps\llm\agentwork\rag-102\capabilities\snapshots\lumerical-2024r1-school-20261110")
OUT = Path(r"S:\apps\llm\agentwork\repos\pylum-mcp\whitelist.json")

cmds = json.loads((SNAP / "commands.json").read_text(encoding="utf-8-sig"))
probes = json.loads((SNAP / "syntax_probes.json").read_text(encoding="utf-8-sig"))
env = json.loads((SNAP / "environment.json").read_text(encoding="utf-8-sig"))

symbols = [s["name"] for s in cmds.get("symbols", []) if s.get("presence") == "present"]

absent_keywords, keyword_rows = [], []
for p in probes.get("probes", []):
    row = {"probe_id": p.get("probe_id"), "status": p.get("status"),
           "error_text": (p.get("error_text") or "")[:200]}
    keyword_rows.append(row)
    pid = p.get("probe_id") or ""
    sym = pid.split(".")[-2] if pid.count(".") >= 2 else pid  # probe.iso.while.v241 -> while
    if p.get("status") == "failed" and pid.startswith("probe.iso."):
        absent_keywords.append(sym)

# LSF language keywords that are grammar, not commands — never report them as unknown
LSF_GRAMMAR = {"for", "if", "else", "elseif", "break", "continue", "return", "switch",
               "case", "while", "function", "end", "then", "substr", "findstring",
               "length", "transpose", "real", "imag", "abs", "sum", "max", "min",
               "pin", "pold", "extend", "int", "float", "string", "num2str", "str2num",
               "str2var", "var2str", "cos", "sin", "tan", "exp", "sqrt", "log", "log10",
               "ceil", "floor", "round", "rand", "randpeak", "prod", "interp", "mesh",
               "zeros", "ones", "linspace", "eye", "diag", "dot", "cross", "conj",
               "m", "pi", "c", "eps0", "mu0", "eta0", "i", "true", "false", "inf", "nan"}

wl = {
    "snapshot_id": cmds.get("snapshot_id"),
    "captured_at": cmds.get("captured_at"),
    "build_number": env.get("build_number"),
    "version_label": env.get("version_label"),
    "source": "getcommands runtime capture (evidence-based; doc gaps do NOT mean absence)",
    "symbol_count": len(symbols),
    "symbols": sorted(symbols),
    "grammar_allowlist": sorted(LSF_GRAMMAR),
    "absent_keywords": sorted(set(absent_keywords)),
    "keyword_probes": keyword_rows,
    "notes": [
        "absent_keywords come from live syntax probes (pure syntax errors on this build).",
        "A symbol missing from 'symbols' may still exist (getcommands lists commands; some",
        "methods/keywords are not listed) — treat 'not in whitelist' as UNKNOWN, not absent.",
    ],
}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(wl, ensure_ascii=False, indent=1), encoding="utf-8")
print("wrote", OUT, "symbols:", len(symbols), "absent_keywords:", sorted(set(absent_keywords)))
