# -*- coding: utf-8 -*-
"""pylum-mcp — driver-layer MCP for Lumerical v241 (2024 R1) on the school machine.

Position in the two-layer stack (see rag-102/DRIVER_MCP_ADVISORY.md):
  - knowledge layer: lumerical-knowledge-mcp @ 102:8901 (RAG + compat registry)
  - driver layer:    pylum-mcp (this server), stdio, runs on the school machine
    next to the v241 install; started on demand by the agent client.

Design constraints (advisory §3/§4):
  - stdio only; no resident service; nothing new on 102.
  - Single backend: v241's bundled lumapi.py (loaded via LUMERICAL_HOME).
  - Small toolset (12+2). add*/monitor wrappers are NOT provided — agents send
    native v241 commands through pylum_eval.
  - Every eval automatically follows up with getassertresults so the agent sees
    the session's error/prompt buffer (advisory §1/§4; evidence in
    rag-102/compat/undocumented_probe.json).
  - Unknown commands are checked against whitelist.json (the 2026-11-10 runtime
    capture of this exact build). "Not in whitelist" is reported as UNKNOWN —
    never as absent (doc gaps != capability gaps).
"""
import json
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from lum_session import LumSession
from whitelist_check import check_commands
from verify_enhanced import verify_code
from guidance_v241 import TOPICS as GUIDANCE_TOPICS, get_guidance
from doc_lookup import doc_lookup

_SERVER_INSTRUCTIONS = """\
pylum-mcp: driver layer for Lumerical v241 (2024 R1) on the school machine.

WORKFLOW (with lumerical-knowledge-mcp):
  1. BEFORE writing a script: call knowledge-mcp lookup_lumerical_compatibility
     (target_id="lumerical-2024r1-school-capture") to confirm the command exists
     on this build. 68 commands missing from docs.json exist natively — do not
     trust doc silence.
  2. Build geometry with pylum_eval using NATIVE v241 commands (addfdtd, addrect,
     ...). There are no add* wrappers here by design.
  3. Run with pylum_run, then always check auto-shutoff (early shutoff truncates
     long ring-downs; for Q>~100 cavities set "use early shutoff" to 0 first).
  4. On any eval failure, the response already carries assert_results
     (getassertresults) — read the real error there, fix, re-run.

HARD FACTS on this build (runtime-captured, 2026-11-10):
  - LSF has NO function/while/elseif/switch/continue keywords. Loops: for only.
    No user-defined functions. median is absent; use compat recipe
    "compat.median.sort.v241.exact" from knowledge-mcp instead.
  - lumapi eval does not relay `?` printing: assign to a variable, then
    pylum_getv("var"). File execution is the OBJECT method fdtd.feval(path).
  - fftw returns a two-sided axis (0..1/dt) — cut 1:n/2 yourself for spectra.
  - FDTD property is "simulation time" (not "time span"). Enumerate names with
    p = set; then pylum_getv("p") before calling set().
  - New objects get default names: dipole->"source", time monitor->"monitor";
    select them by that handle right after adding.
  - getlicenseversion returns the build (2024.0104). pylum_detect reports it.
"""

mcp = FastMCP("pylum-mcp", instructions=_SERVER_INSTRUCTIONS)

_sess = LumSession()
_whitelist_path = Path(__file__).with_name("whitelist.json")


@mcp.tool()
def pylum_detect() -> dict:
    """Detect the v241 install and open a short-lived probe session.

    Returns install paths, lumapi import status, the engine build number
    (via getlicenseversion, e.g. 2024.0104) and whether a license is currently
    usable. Use this first when a session seems broken.
    """
    return _sess.detect()


@mcp.tool()
def pylum_open_session(hide: bool = True) -> dict:
    """Open one persistent Lumerical session (per client connection).

    Args:
        hide: hide the GUI window (default true; set false to watch it live).
    Returns:
        dict with session_id (use it in every later call) and build info.
    """
    return _sess.open_session(hide=hide)


@mcp.tool()
def pylum_close_session(session_id: str = "") -> dict:
    """Close a session (empty string closes the current one)."""
    return _sess.close_session(session_id)


@mcp.tool()
def pylum_eval(code: str, session_id: str = "") -> dict:
    """Evaluate LSF code in the session. On failure the assert buffer is attached.

    The code runs through lumapi eval. Every call (success or failure) is
    automatically followed by getassertresults, whose rows (buffer/message/
    result) are returned under "assert_results" — that is where the REAL error
    text lives when lumapi only says 'Failed to evaluate code'.
    Known build facts: no function/while/elseif/switch/continue keywords;
    `?` console printing is not relayed (assign + pylum_getv instead).

    Args:
        code: LSF source to evaluate.
        session_id: from pylum_open_session; empty = current session.
    """
    return _sess.eval_with_asserts(code, session_id)


@mcp.tool()
def pylum_getv(name: str, session_id: str = "") -> dict:
    """Fetch a workspace variable back from the session (pylum_eval companion).

    Args:
        name: variable name, e.g. "r" after `r = getcommands;`.
        session_id: empty = current session.
    """
    return _sess.getv(name, session_id)


@mcp.tool()
def pylum_feval(path: str, session_id: str = "") -> dict:
    """Run a .lsf script FILE in the session (object method fdtd.feval(path)).

    Args:
        path: absolute path to the .lsf file, visible to the school machine.
        session_id: empty = current session.
    """
    return _sess.feval(path, session_id)


@mcp.tool()
def pylum_run(session_id: str = "") -> dict:
    """Run the current FDTD simulation. Long runs: disable early shutoff first
    (see pylum_eval notes) and prefer polling pylum_get_status."""
    return _sess.run(session_id)


@mcp.tool()
def pylum_stop(session_id: str = "") -> dict:
    """Stop the running simulation; partial results up to the stop point are kept."""
    return _sess.stop(session_id)


@mcp.tool()
def pylum_get_status(session_id: str = "") -> dict:
    """Poll simulation progress (percent complete, elapsed time, ETA)."""
    return _sess.get_status(session_id)


@mcp.tool()
def pylum_save(path: str, session_id: str = "") -> dict:
    """Save the current project to an absolute .fsp path on the school machine."""
    return _sess.save(path, session_id)


@mcp.tool()
def pylum_load(path: str, session_id: str = "") -> dict:
    """Load an absolute .fsp project path on the school machine."""
    return _sess.load(path, session_id)


@mcp.tool()
def pylum_getdata(dataset: str, attribute: str, session_id: str = "") -> dict:
    """Read one attribute from a monitor/analysis dataset (handle.getdata()).

    Examples: dataset="monitor_name", attribute="E"; FDE modes use
    dataset="FDE::data::mode1", attribute="neff".

    Args:
        dataset: monitor or analysis-group dataset name.
        attribute: attribute name (E, Ex, T, neff, ...).
        session_id: empty = current session.
    """
    return _sess.getdata(dataset, attribute, session_id)


@mcp.tool()
def pylum_getresult(name: str, result_name: str = "", session_id: str = "") -> dict:
    """Get results from a monitor or analysis group (handle.getresult()).

    Args:
        name: monitor/analysis-group name; empty string = list available results.
        result_name: specific result (T, E, ...); empty = list all for `name`.
        session_id: empty = current session.
    """
    return _sess.getresult(name, result_name, session_id)


@mcp.tool()
def pylum_check_commands(code: str) -> dict:
    """Statically check LSF/Python code against this build's runtime whitelist.

    Extracts identifiers from the code and reports for each: present (in the
    606-symbol getcommands capture), grammar (LSF keywords/math builtins),
    absent_on_build (failed a live syntax probe on THIS build), or unknown
    (not in the capture — getcommands does not list everything; UNKNOWN is NOT
    absence). Use before pylum_eval to catch typos and build-missing keywords
    like function/while/median.
    """
    try:
        wl = json.loads(_whitelist_path.read_text(encoding="utf-8-sig"))
    except Exception as e:  # noqa: BLE001
        return {"success": False, "error": "whitelist unavailable: %s" % e}
    return check_commands(code, wl)


@mcp.tool()
def pylum_verify_code(code: str) -> dict:
    """Static guard-rail: check LSF/Python code BEFORE running it (never executes).

    Adds to pylum_check_commands: Python compile() syntax check, command
    extraction from bare calls / obj.method() / eval("...") strings, fuzzy typo
    suggestions (difflib), and Purcell/quantum-dot methodology notes. Validates
    against the same 606-symbol v241 snapshot. Does NOT execute the code.
    """
    try:
        wl = json.loads(_whitelist_path.read_text(encoding="utf-8-sig"))
    except Exception as e:  # noqa: BLE001
        return {"success": False, "error": "whitelist unavailable: %s" % e}
    r = verify_code(code, wl)
    r["note"] = "docs.json key check is available via pylum_doc_lookup (runtime reading)"
    return r


@mcp.tool()
def pylum_guidance(topic: str = "") -> dict:
    """Self-written v241 workflow playbook. Empty topic returns the topic list.

    Topics: workflow, fdtd_solver, geometry, materials, sources_monitors,
    results_data, sweeps, purcell_qd. Text is original (v241 runtime-evidenced),
    not copied from lumerical-lab or the official repo.
    """
    if not topic.strip():
        return {"success": True, "available": sorted(GUIDANCE_TOPICS)}
    return get_guidance(topic)


@mcp.tool()
def pylum_doc_lookup(command: str) -> dict:
    """Return the v241 documentation text + link for one command.

    Reads docs.json at runtime from the user's own Lumerical install
    (LUMERICAL_HOME or a common path). Ansys documentation is NEVER bundled in
    this repo. If no install is found, returns a clean error + hint.
    """
    return doc_lookup(command)


def main() -> None:
    # lumapi must be imported on the main thread BEFORE the stdio loop starts;
    # lazy import inside an anyio worker deadlocks (see LumSession.prewarm).
    _prewarm = _sess.prewarm()
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
