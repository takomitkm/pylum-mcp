# -*- coding: utf-8 -*-
"""Raw stdio JSON-RPC smoke test for pylum-mcp (no MCP client lib needed).

Speaks the wire protocol directly: initialize -> initialized -> tools/list ->
tools/call (pylum_check_commands) -> tools/call (pylum_detect, real session) ->
shutdown. This mirrors exactly how dsh/magpie mount a stdio MCP server.
Writes one JSON-RPC request per line to the server's stdin, reads responses
with a hard timeout, so a hung server cannot hang the test.
"""
import json
import os
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
SERVER = os.path.join(HERE, "server.py")

ENV = {**os.environ, "PYTHONWARNINGS": "ignore"}
ENV.pop("LUMERICAL_HOME", None) if os.name != "nt" else None


class Client:
    def __init__(self):
        self.p = subprocess.Popen(
            [PY, SERVER], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, env=ENV, cwd=HERE,
        )
        self.buf = []
        self.err = []
        self._alive = True
        threading.Thread(target=self._pump_out, daemon=True).start()
        threading.Thread(target=self._pump_err, daemon=True).start()

    def _pump_out(self):
        for line in self.p.stdout:
            try:
                self.buf.append(json.loads(line.decode("utf-8", "replace")))
            except Exception:
                self.buf.append({"_raw": line.decode("utf-8", "replace")[:300]})
        self._alive = False

    def _pump_err(self):
        for line in self.p.stderr:
            self.err.append(line.decode("utf-8", "replace").rstrip())

    def notify(self, method, params=None):
        req = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            req["params"] = params
        self.p.stdin.write((json.dumps(req) + "\n").encode("utf-8"))
        self.p.stdin.flush()

    def rpc(self, method, params=None, _id=None, timeout=90):
        req = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            req["params"] = params
        if _id is not None:
            req["id"] = _id
        self.p.stdin.write((json.dumps(req) + "\n").encode("utf-8"))
        self.p.stdin.flush()
        deadline = time.time() + timeout
        while time.time() < deadline:
            for i, m in enumerate(self.buf):
                if m.get("id") == _id:
                    return m
            time.sleep(0.1)
        raise TimeoutError("no response to %s within %ss" % (method, timeout))

    def kill(self):
        try:
            self.p.kill()
        except Exception:
            pass


def main() -> int:
    failures = []
    c = Client()
    try:
        r = c.rpc("initialize", {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "raw-smoke", "version": "0"},
        }, _id=1, timeout=30)
        name = r["result"]["serverInfo"]["name"]
        print("INIT_OK", name, r["result"]["protocolVersion"])
        if name != "pylum-mcp":
            failures.append("server name %s" % name)

        c.notify("notifications/initialized")

        r = c.rpc("tools/list", {}, _id=2, timeout=30)
        names = [t["name"] for t in r["result"]["tools"]]
        print("TOOLS", len(names))
        need = {"pylum_detect", "pylum_open_session", "pylum_eval", "pylum_getv",
                "pylum_feval", "pylum_run", "pylum_check_commands"}
        missing = need - set(names)
        if missing:
            failures.append("missing tools: %s" % sorted(missing))

        r = c.rpc("tools/call", {"name": "pylum_check_commands", "arguments": {
            "code": "addfdtd; mm = median([1,2,4]); myfn = function(x){return x*2;}; frobnicate_xyz;"
        }}, _id=3, timeout=30)
        d = json.loads(r["result"]["content"][0]["text"])
        print("CHECK counts:", d["counts"])
        by = {i["name"].lower(): i["bucket"] for i in d["identifiers"]}
        for n, want in [("median", "absent_on_build"), ("function", "absent_on_build"),
                        ("addfdtd", "present"), ("frobnicate_xyz", "unknown")]:
            if by.get(n) != want:
                failures.append("check %s -> %s (want %s)" % (n, by.get(n), want))

        print("DETECT: opening a short-lived hidden session (may take ~10s)...")
        r = c.rpc("tools/call", {"name": "pylum_detect", "arguments": {}}, _id=4, timeout=180)
        d = json.loads(r["result"]["content"][0]["text"])
        print("DETECT success=%s build=%s lic=%s" % (
            d.get("success"), d.get("build_number"), d.get("licenseversion")))
        if not d.get("success"):
            failures.append("detect failed: %s" % d.get("error"))

        # a real eval with the automatic assert buffer
        r = c.rpc("tools/call", {"name": "pylum_open_session", "arguments": {"hide": True}},
                  _id=5, timeout=120)
        d = json.loads(r["result"]["content"][0]["text"])
        sid = d.get("session_id")
        print("OPEN", d.get("success"), sid, "lic:", d.get("licenseversion"))
        r = c.rpc("tools/call", {"name": "pylum_eval", "arguments": {
            "code": "r = 6*7;", "session_id": sid}}, _id=6, timeout=120)
        d = json.loads(r["result"]["content"][0]["text"])
        print("EVAL success=%s asserts=%d" % (d.get("success"), len(d.get("assert_results") or [])))
        r = c.rpc("tools/call", {"name": "pylum_getv", "arguments": {
            "name": "r", "session_id": sid}}, _id=7, timeout=60)
        d = json.loads(r["result"]["content"][0]["text"])
        print("GETV r =", d.get("value"))
        if d.get("value") != 42:
            failures.append("getv r != 42: %r" % d.get("value"))
        r = c.rpc("tools/call", {"name": "pylum_close_session", "arguments": {"session_id": sid}},
                  _id=8, timeout=60)
        d = json.loads(r["result"]["content"][0]["text"])
        print("CLOSE", d.get("success"))
    except TimeoutError as e:
        failures.append("TIMEOUT: %s" % e)
    finally:
        c.kill()
        if c.err:
            print("--- server stderr (tail) ---")
            for line in c.err[-6:]:
                print("  ", line)

    if failures:
        print("FAILURES:")
        for f in failures:
            print("  -", f)
        return 1
    print("SMOKE_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
