# 阶段 0：lumerical-lab 来源审计台账

> 只读审计，2026-11-29。依据：`lumerical-lab/README.md` §1 + 每文件头部/全文标记扫描。

| 文件 | 来源 | 许可状态 | 计划处置 | 证据 marker |
|---|---|---|---|---|
| `deploy_verify.py` | 本项目新增 | 自有 | 保留 | leisymqaz, v261 |
| `e2e_school_test.py` | 本项目集成 (调用 lumapi/Ansys API) | 自有集成代码 | 保留，逐工具校验 v241 | lumapi |
| `fdtd_smoke_test.py` | 本项目集成 (调用 lumapi/Ansys API) | 自有集成代码 | 保留，逐工具校验 v241 | license, lumapi, v241 |
| `install.py` | 本项目集成 (调用 lumapi/Ansys API) | 自有集成代码 | 保留，逐工具校验 v241 | lumapi |
| `lumapi_compat_test.py` | 本项目集成 (调用 lumapi/Ansys API) | 自有集成代码 | 保留，逐工具校验 v241 | license, lumapi, v241 |
| `mcp_server/__init__.py` | 本项目新增 | 自有 | 保留 | — |
| `mcp_server/command_docs.py` | docs.json from Lumerical install (v261) | Ansys 专有数据 | 不复制；改运行时读或省 | ported, v261 |
| `mcp_server/server.py` | 本项目集成 (调用 lumapi/Ansys API) | 自有集成代码 | 保留，逐工具校验 v241 | ansys, lumapi, v241, v261 |
| `mcp_server/session_manager.py` | 本项目集成 (调用 lumapi/Ansys API) | 自有集成代码 | 保留，逐工具校验 v241 | ansys, lumapi, v241, v261 |
| `mcp_server/tools/__init__.py` | 本项目新增 | 自有 | 保留 | — |
| `mcp_server/tools/ai.py` | v261-only / AALI | Ansys 生态 | 砍（v241 降级桩） | ansys |
| `mcp_server/tools/cml_compiler.py` | v261-only / CML CLI | Ansys 生态 | 砍（v241 降级桩） | ansys, v261 |
| `mcp_server/tools/docs.py` | zxqcreations base (ported/derived) | 无 license（民间库） | 保留代码待重写/标注 | derived, v241 |
| `mcp_server/tools/environment.py` | leisymqaz (ported/adapted) | 无 license | 砍/重写 | derived, leisymqaz, lumapi, ported, v241 |
| `mcp_server/tools/geometry.py` | zxqcreations base (ported/derived) | 无 license（民间库） | 保留代码待重写/标注 | ported |
| `mcp_server/tools/guidance.py` | ansys/pylumerical-mcp (adapted) + zxqcreations base | 官方 Apache-2.0；民间无 license | 自己重写 | lumapi, pylumerical, v241, zxqcreations |
| `mcp_server/tools/interconnect.py` | 本项目新增 | 自有 | 保留 | — |
| `mcp_server/tools/inverse_design.py` | v261-only / lumopt | Ansys 生态 | 砍（v241 降级桩） | lumopt, v261 |
| `mcp_server/tools/material.py` | zxqcreations base (ported/derived) | 无 license（民间库） | 保留代码待重写/标注 | ported |
| `mcp_server/tools/mpi.py` | v261-only / Intel MPI | Ansys 生态 | 砍（v241 降级桩） | v261 |
| `mcp_server/tools/optimization.py` | 本项目新增 | 自有 | 保留 | lumopt |
| `mcp_server/tools/results.py` | 本项目集成 (调用 lumapi/Ansys API) | 自有集成代码 | 保留，逐工具校验 v241 | lumapi |
| `mcp_server/tools/script.py` | 本项目集成 (调用 lumapi/Ansys API) | 自有集成代码 | 保留，逐工具校验 v241 | lumapi |
| `mcp_server/tools/session.py` | 本项目新增 | 自有 | 保留 | — |
| `mcp_server/tools/simulation.py` | 本项目新增 | 自有 | 保留 | — |
| `mcp_server/tools/solver.py` | zxqcreations base (ported/derived) | 无 license（民间库） | 保留代码待重写/标注 | lumapi, ported, v261 |
| `mcp_server/tools/source_monitor.py` | zxqcreations base (ported/derived) | 无 license（民间库） | 保留代码待重写/标注 | ported, v261 |
| `mcp_server/tools/verify.py` | 本项目新增 (guard-rail) | 自有 | 迁移能力到 pylum_check_commands | lumapi, ported, v241 |
| `serve_http.py` | 本项目新增 | 自有 | 保留 | v241 |
| `test_http_client.py` | 本项目新增 | 自有 | 保留 | — |
| `tests/__init__.py` | 本项目新增 | 自有 | 保留 | — |
| `tests/test_server.py` | zxqcreations base (ported/derived) | 无 license（民间库） | 保留代码待重写/标注 | ansys, ported, v261 |

## No-loss 检查（阶段 0）

- 扫描文件总数：**32**（`mcp_server/` 下 27 + 根目录脚本 5）
- 台账覆盖：**32 / 32**（每个文件都有来源/许可/处置一行）
- 未归属文件：**0**（0 才算通过）
- 结论：**无遗漏**

## 关键发现

1. `environment.py` 头部明确写了 `Ported and adapted from leisymqaz's publish bundle` —— 这是唯一自认来自无 license 民间库的文件。
2. `guidance.py` 头部写了 `adapted from the official pylumerical-mcp contexts` —— 来自官方 Apache-2.0，合法但需署名；按目标改为自己重写。
3. `ai`/`cml_compiler`/`inverse_design`/`mpi` 是 v261-only 桩，在 v241 上优雅降级——无真实能力，可砍（阶段 1 再逐工具确认）。
4. `verify.py` 是本项目新增的 guard-rail，不是第三方代码——其能力必须在迁移中保留（阶段 2a 检查）。
