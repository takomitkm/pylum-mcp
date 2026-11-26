# -*- coding: utf-8 -*-
"""Local stdio smoke test for pylum-mcp (no Lumerical session needed).

Covers: initialize handshake, tools/list (13 tools), and pylum_check_commands
semantics against whitelist.json (present / grammar / absent_on_build / unknown).
Run with the same python that will run the server on the school machine.
"""
import asyncio
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mcp import ClientSession, StdioServerParameters  # noqa: E402
from mcp.client.stdio import stdio_client  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

EXPECTED_TOOLS = {
    "pylum_detect", "pylum_open_session", "pylum_close_session", "pylum_eval",
    "pylum_getv", "pylum_feval", "pylum_run", "pylum_stop", "pylum_get_status",
    "pylum_save", "pylum_load", "pylum_getdata", "pylum_getresult",
    "pylum_check_commands",
}


def _text(res):
    return "".join(getattr(c, "text", "") or "" for c in res.content)


async def main() -> int:
    params = StdioServerParameters(
        command=sys.executable,
        args=[os.path.join(HERE, "server.py")],
        env={**os.environ, "PYTHONWARNINGS": "ignore"},
    )
    failures = []
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            init = await s.initialize()
            print("INIT_OK", init.serverInfo.name, init.protocolVersion)
            if init.serverInfo.name != "pylum-mcp":
                failures.append("server name mismatch: %s" % init.serverInfo.name)

            tools = await s.list_tools()
            names = {t.name for t in tools.tools}
            print("TOOLS", len(names))
            missing = EXPECTED_TOOLS - names
            extra = names - EXPECTED_TOOLS
            if missing:
                failures.append("missing tools: %s" % sorted(missing))
            if extra:
                print("extra tools (informational):", sorted(extra))

            res = await s.call_tool("pylum_check_commands", {
                "code": "addfdtd; addrect; for(i=1:3){}\n"
                        "myfn = function(x){return x*2;};\n"
                        "mm = median([1,2,4]);\n"
                        "w = 0; while(w<3){w=w+1;}\n"
                        "totally_made_up_cmd;"
            })
            d = json.loads(_text(res))
            buckets = d.get("counts", {})
            print("CHECK counts:", buckets)
            if buckets.get("absent_on_build", 0) < 3:
                failures.append("absent_on_build should flag function/median/while")
            if buckets.get("present", 0) < 2:
                failures.append("addfdtd/addrect should be present")
            byname = {i["name"].lower(): i["bucket"] for i in d.get("identifiers", [])}
            for name, want in [("function", "absent_on_build"), ("median", "absent_on_build"),
                               ("while", "absent_on_build"), ("addfdtd", "present"),
                               ("totally_made_up_cmd", "unknown")]:
                got = byname.get(name)
                if got != want:
                    failures.append("%s -> %s (want %s)" % (name, got, want))

            res = await s.call_tool("pylum_detect", {})
            d = json.loads(_text(res))
            print("DETECT (no LUMERICAL_HOME here):", d.get("success"), d.get("error", "")[:80])
            # on a machine without Lumerical this must fail GRACEFULLY, not crash
            if not d.get("success") and "not found" not in (d.get("error") or "") \
                    and "probe session failed" not in (d.get("error") or ""):
                failures.append("detect should fail gracefully, got: %s" % d)

    if failures:
        print("FAILURES:")
        for f in failures:
            print("  -", f)
        return 1
    print("SMOKE_OK")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
