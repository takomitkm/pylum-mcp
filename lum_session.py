# -*- coding: utf-8 -*-
"""Session lifecycle for pylum-mcp: v241 lumapi backend on the school machine.

Why a dedicated worker thread (learned the hard way, 2026-11-12, school machine):
  * v241 `lumapi` wraps native Windows code through ctypes/COM. The session handle
    is *apartment-thread-affine*: creating it on one thread and calling `eval` on
    another deadlocks (observed: `detect` — create+use+close in one tool call —
    worked, while `open_session` followed by `pylum_eval` hung forever, because
    FastMCP runs each sync tool in an arbitrary worker thread).
  * Therefore every lumapi call is funnelled through ONE owning thread via a
    command queue. `prewarm()` starts that thread and imports lumapi on it, so
    the COM apartment is initialised on the same thread that later owns sessions.

Evidence trail (see .tmp elim_a..elim_e on the school machine):
  C = top-level import + tool uses it ....... OK 3.7 s
  E = lazy import inside the tool .......... HUNG
  D = LumSession (lazy import) ............. HUNG
  probe = same code, one plain thread ...... OK 4 s
  => thread affinity + import-time COM init, not FastMCP itself.
"""
import json
import os
import queue
import sys
import threading
from pathlib import Path

_DEFAULT_TIMEOUT = 900.0


class LumSession:
    """Owns Lumerical sessions on a single dedicated thread (thread-affine API)."""

    def __init__(self) -> None:
        self._api_dir = self._resolve_api()
        self._lumapi = None
        self._queue = queue.Queue()
        self._thread = None
        self._ready = threading.Event()
        self._sessions = {}
        self._current = None

    # ---------- path resolution ----------
    def _resolve_api(self):
        home = os.environ.get("LUMERICAL_HOME")
        candidates = []
        if home:
            candidates.append(Path(home) / "api" / "python")
        candidates += [
            Path(r"C:\Program Files\Lumerical\v241\api\python"),
            Path(r"D:\ENV\Lumerical\v241\api\python"),
        ]
        for c in candidates:
            if (c / "lumapi.py").exists():
                return c
        return None

    # ---------- owning thread ----------
    def _load_lumapi(self):
        if self._lumapi is not None:
            return self._lumapi
        if not self._api_dir:
            raise RuntimeError(
                "lumapi.py not found. Install Lumerical v241 or set LUMERICAL_HOME "
                "to the version root (e.g. C:\\Program Files\\Lumerical\\v241)."
            )
        api_dir = Path(self._api_dir)
        bin_dir = api_dir.parent.parent / "bin"
        # Register DLL dirs before import: the MCP client sanitises the child env,
        # so PATH may not contain the Lumerical bin directory.
        if str(api_dir) not in sys.path:
            sys.path.insert(0, str(api_dir))
        if hasattr(os, "add_dll_directory"):
            for d in (api_dir, bin_dir):
                if d.exists():
                    try:
                        os.add_dll_directory(str(d))
                    except OSError:
                        pass
        import lumapi  # noqa: PLC0415  (deliberate: imported on the owning thread)
        self._lumapi = lumapi
        return lumapi

    def _worker_loop(self):
        try:
            self._load_lumapi()
        except Exception:  # noqa: BLE001 - detect() reports this properly later
            pass
        self._ready.set()
        while True:
            item = self._queue.get()
            if item is None:
                break
            fn, box, done = item
            try:
                box["result"] = fn()
            except BaseException as e:  # noqa: BLE001 - re-raised on the caller side
                box["error"] = e
            finally:
                done.set()

    def _ensure_worker(self):
        if self._thread is not None and self._thread.is_alive():
            return
        self._thread = threading.Thread(target=self._worker_loop, name="lum-owner", daemon=True)
        self._thread.start()
        self._ready.wait(60)

    def _submit(self, fn, timeout=_DEFAULT_TIMEOUT):
        """Run fn() on the owning thread and wait for its result."""
        self._ensure_worker()
        box, done = {}, threading.Event()
        self._queue.put((fn, box, done))
        if not done.wait(timeout):
            raise TimeoutError("Lumerical call exceeded %.0fs on the owning thread" % timeout)
        if "error" in box:
            raise box["error"]
        return box["result"]

    # ---------- helpers (run on the owning thread) ----------
    def _sid(self, session_id: str) -> str:
        if session_id and session_id in self._sessions:
            return session_id
        if session_id:
            raise KeyError("unknown session_id: %s (open one with pylum_open_session)" % session_id)
        if not self._sessions:
            raise KeyError("no session open — call pylum_open_session first")
        return self._current or sorted(self._sessions)[-1]

    def _h(self, session_id: str = ""):
        return self._sessions[self._sid(session_id)]

    def _new_sid(self) -> str:
        n = len(self._sessions) + 1
        while ("lum_%d" % n) in self._sessions:
            n += 1
        return "lum_%d" % n

    def _asserts(self, fdtd) -> list:
        """Session error/prompt buffer via getassertresults (undocumented but callable
        on build 8.31.3633 — evidence: rag-102/compat/undocumented_probe.json)."""
        try:
            fdtd.eval("pylum_asserts = getassertresults;")
            rows = fdtd.getv("pylum_asserts")
            if not rows:
                return []
            out = []
            for r in rows if isinstance(rows, (list, tuple)) else [rows]:
                try:
                    out.append({k: (v if isinstance(v, (int, float)) else str(v))
                                for k, v in dict(r).items()})
                except Exception:  # noqa: BLE001
                    out.append({"raw": str(r)[:500]})
            return out[-20:]
        except Exception as e:  # noqa: BLE001
            return [{"note": "getassertresults unavailable: %s" % str(e)[:200]}]

    # ---------- public API (all dispatched to the owning thread) ----------
    def prewarm(self):
        """Start the owning thread (imports lumapi on it) BEFORE the stdio loop runs."""
        self._ensure_worker()
        return {"api_dir": str(self._api_dir) if self._api_dir else None,
                "owner_thread": self._thread.is_alive() if self._thread else False}

    def detect(self) -> dict:
        return self._submit(self._detect_impl)

    def _detect_impl(self) -> dict:
        out = {"success": False,
               "api_dir": str(self._api_dir) if self._api_dir else None,
               "lumerical_home": os.environ.get("LUMERICAL_HOME")}
        if not self._api_dir:
            out["error"] = "lumapi.py not found (set LUMERICAL_HOME)"
            return out
        try:
            lumapi = self._load_lumapi()
        except Exception as e:  # noqa: BLE001
            out["error"] = "lumapi import failed: %s" % e
            return out
        fdtd = None
        try:
            fdtd = lumapi.FDTD(hide=True)
            out["python"] = sys.version.split()[0]
            out["build_number"] = str(fdtd.version())
            try:
                fdtd.eval("r = getlicenseversion;")
                out["licenseversion"] = str(fdtd.getv("r"))
            except Exception:  # noqa: BLE001
                out["licenseversion"] = None
            out["success"] = True
        except Exception as e:  # noqa: BLE001
            out["error"] = "probe session failed: %s" % e
        finally:
            if fdtd is not None:
                try:
                    fdtd.close()
                except Exception:  # noqa: BLE001
                    pass
        return out

    def open_session(self, hide: bool = True) -> dict:
        return self._submit(lambda: self._open_impl(hide))

    def _open_impl(self, hide: bool) -> dict:
        lumapi = self._load_lumapi()
        fdtd = lumapi.FDTD(hide=hide)
        sid = self._new_sid()
        self._sessions[sid] = fdtd
        self._current = sid
        info = {"success": True, "session_id": sid, "hide": hide}
        try:
            fdtd.eval("r = getlicenseversion;")
            info["licenseversion"] = str(fdtd.getv("r"))
        except Exception:  # noqa: BLE001
            info["licenseversion"] = None
        return info

    def close_session(self, session_id: str = "") -> dict:
        return self._submit(lambda: self._close_impl(session_id))

    def _close_impl(self, session_id: str) -> dict:
        sid = self._sid(session_id)
        fdtd = self._sessions.pop(sid)
        if self._current == sid:
            self._current = sorted(self._sessions)[-1] if self._sessions else None
        try:
            fdtd.close()
            return {"success": True, "session_id": sid, "closed": True}
        except Exception as e:  # noqa: BLE001
            return {"success": False, "session_id": sid, "closed": True, "error": str(e)[:500]}

    def eval_with_asserts(self, code: str, session_id: str = "") -> dict:
        return self._submit(lambda: self._eval_impl(code, session_id))

    def _eval_impl(self, code: str, session_id: str) -> dict:
        fdtd = self._h(session_id)
        sid = self._sid(session_id)
        try:
            fdtd.eval(code)
            ok, err = True, None
        except Exception as e:  # noqa: BLE001
            ok, err = False, str(e)
        out = {"success": ok, "session_id": sid, "assert_results": self._asserts(fdtd)}
        if err:
            out["error"] = err
        return out

    def getv(self, name: str, session_id: str = "") -> dict:
        return self._submit(lambda: self._getv_impl(name, session_id))

    def _getv_impl(self, name: str, session_id: str) -> dict:
        fdtd = self._h(session_id)
        try:
            return {"success": True, "name": name, "value": _jsonable(fdtd.getv(name)),
                    "session_id": self._sid(session_id)}
        except Exception as e:  # noqa: BLE001
            return {"success": False, "name": name, "error": str(e)[:500],
                    "session_id": self._sid(session_id)}

    def feval(self, path: str, session_id: str = "") -> dict:
        return self._submit(lambda: self._feval_impl(path, session_id))

    def _feval_impl(self, path: str, session_id: str) -> dict:
        fdtd = self._h(session_id)
        sid = self._sid(session_id)
        try:
            fdtd.feval(path)  # object method; LSF `feval(...)` inside eval() would fail
            return {"success": True, "path": path, "session_id": sid,
                    "assert_results": self._asserts(fdtd)}
        except Exception as e:  # noqa: BLE001
            return {"success": False, "path": path, "error": str(e)[:500],
                    "session_id": sid, "assert_results": self._asserts(fdtd)}

    def run(self, session_id: str = "") -> dict:
        # A real run can take minutes; give the owning thread a generous window.
        return self._submit(lambda: self._run_impl(session_id), timeout=24 * 3600)

    def _run_impl(self, session_id: str) -> dict:
        fdtd = self._h(session_id)
        try:
            fdtd.run()
            return {"success": True, "session_id": self._sid(session_id),
                    "assert_results": self._asserts(fdtd)}
        except Exception as e:  # noqa: BLE001
            return {"success": False, "error": str(e)[:500], "session_id": self._sid(session_id)}

    def stop(self, session_id: str = "") -> dict:
        return self._submit(lambda: self._stop_impl(session_id))

    def _stop_impl(self, session_id: str) -> dict:
        fdtd = self._h(session_id)
        try:
            fdtd.stop()
            return {"success": True, "session_id": self._sid(session_id)}
        except Exception as e:  # noqa: BLE001
            return {"success": False, "error": str(e)[:500]}

    def get_status(self, session_id: str = "") -> dict:
        return self._submit(lambda: self._status_impl(session_id))

    def _status_impl(self, session_id: str) -> dict:
        fdtd = self._h(session_id)
        try:
            return {"success": True, "status": _jsonable(fdtd.getstatus()),
                    "session_id": self._sid(session_id)}
        except Exception as e:  # noqa: BLE001
            return {"success": False, "error": str(e)[:500]}

    def save(self, path: str, session_id: str = "") -> dict:
        return self._submit(lambda: self._save_impl(path, session_id))

    def _save_impl(self, path: str, session_id: str) -> dict:
        fdtd = self._h(session_id)
        try:
            fdtd.save(path)
            return {"success": True, "path": path, "session_id": self._sid(session_id)}
        except Exception as e:  # noqa: BLE001
            return {"success": False, "path": path, "error": str(e)[:500]}

    def load(self, path: str, session_id: str = "") -> dict:
        return self._submit(lambda: self._load_impl(path, session_id))

    def _load_impl(self, path: str, session_id: str) -> dict:
        fdtd = self._h(session_id)
        try:
            fdtd.load(path)
            return {"success": True, "path": path, "session_id": self._sid(session_id)}
        except Exception as e:  # noqa: BLE001
            return {"success": False, "path": path, "error": str(e)[:500]}

    def getdata(self, dataset: str, attribute: str, session_id: str = "") -> dict:
        return self._submit(lambda: self._getdata_impl(dataset, attribute, session_id))

    def _getdata_impl(self, dataset: str, attribute: str, session_id: str) -> dict:
        fdtd = self._h(session_id)
        try:
            return {"success": True, "dataset": dataset, "attribute": attribute,
                    "value": _jsonable(fdtd.getdata(dataset, attribute)),
                    "session_id": self._sid(session_id)}
        except Exception as e:  # noqa: BLE001
            return {"success": False, "dataset": dataset, "attribute": attribute,
                    "error": str(e)[:500]}

    def getresult(self, name: str, result_name: str = "", session_id: str = "") -> dict:
        return self._submit(lambda: self._getresult_impl(name, result_name, session_id))

    def _getresult_impl(self, name: str, result_name: str, session_id: str) -> dict:
        fdtd = self._h(session_id)
        try:
            val = fdtd.getresult(name, result_name) if result_name else fdtd.getresult(name)
            return {"success": True, "name": name, "result": _jsonable(val),
                    "session_id": self._sid(session_id)}
        except Exception as e:  # noqa: BLE001
            return {"success": False, "name": name, "error": str(e)[:500]}


def _jsonable(v):
    """Best-effort conversion of lumapi return values into JSON-safe structures."""
    try:
        import numpy as np  # noqa: PLC0415
        if isinstance(v, np.ndarray):
            if v.size > 20000:
                return {"_array": True, "shape": list(v.shape), "dtype": str(v.dtype),
                        "note": "too large to inline; fetch subsets via pylum_eval"}
            return v.tolist()
    except Exception:  # noqa: BLE001
        pass
    if isinstance(v, (str, int, float, bool)) or v is None:
        return v
    if isinstance(v, (list, tuple)):
        return [_jsonable(x) for x in v[:500]]
    if isinstance(v, dict):
        return {str(k): _jsonable(x) for k, x in list(v.items())[:200]}
    return str(v)[:2000]