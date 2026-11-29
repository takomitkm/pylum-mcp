# lab 功能 vs pylum 现状：能力覆盖审计

> 2026-11-29。依据：`lab-migration/TOOL_INVENTORY.md`（100 工具逐条决策）、校机实测的
> `pylum/server.py`（17 工具）、`pylum/lum_session.py`（**只开 `lumapi.FDTD`**，L182/L206）。
> 判定口径：**看能力面能否实现，不是看有没有同名工具**。

## 结论先行

**不能。pylum 现在做不到 lab 的全部功能。** 覆盖约 **66/100**（FDTD 能力面 + 已迁移的支撑工具），
缺口 **34 项**，其中 22 项是"真做不到"（产品会话/专有生态），12 项是"故意砍掉且官方替代"。

## 按模块对照

| lab 模块 | 工具数 | 决策 | pylum 现在能否做到 | 依据 / 缺口 |
|---|---|---|---|---|
| `geometry.py` | 10 | KEEP | ✅ 能力覆盖 | `pylum_eval` 发 addrect/addcircle…；双跑对照已证 3 对象行为一致 |
| `material.py` | 6 | KEEP | ✅ | 原生 addmaterial/getmaterial/set |
| `source_monitor.py` | 4 | KEEP | ✅（FDTD 部分）| adddipole/addpower/…；**DEVICE 专属监视器（addchargemonitor 等）不可达** |
| `solver.py` | 7 | KEEP | ✅（FDTD）| addfdtd/set/run；MODE 的 FDE/varFDTD 需 MODE 会话 |
| `results.py` | 9 | KEEP | ✅（FDTD）| `pylum_getdata`/`pylum_getresult` |
| `optimization.py` | 6 | KEEP | ⚠️ 部分 | 通用扫描可用（for 循环）；lab 的专用优化编排未逐项验证 |
| `simulation.py` | 12 | KEEP | ✅（FDTD）| 会话/运行/保存/加载：`pylum_open/run/save/load` |
| `script.py` | 4 | KEEP | ✅ | `pylum_eval`/`pylum_feval`/`pylum_getv` |
| `session.py` | 4 | KEEP | ⚠️ 部分 | 只 FDTD；lab 的 4 产品会话管理不可达 |
| `docs.py` | 6 | KEEP | ✅ | `pylum_doc_lookup`（运行时读 665 命令）|
| `verify.py` | 2 | KEEP | ✅ | `pylum_verify_code`（compile/AST/difflib/Purcell）|
| `guidance.py` | 1 | KEEP-rw | ✅ | `pylum_guidance`（8 主题自写）|
| `interconnect.py` | 6 | KEEP | ❌ **做不到** | lab 明确写「INTERCONNECT API 与 FDTD 根本不同，不能通过 eval 调用」；pylum 无 INTERCONNECT 会话 |
| `inverse_design.py` | 4 | KEEP-rw | ❌ 做不到 | lumopt 伴随优化需 MODE/lumopt 运行时，pylum 只有 FDTD eval |
| `mpi.py` | 5 | KEEP-rw | ⚠️ 部分 | `get_config` 类可做；并行运行（run_batch/sweep）pylum 无对应 |
| `ai.py` | 5 | 1 keep / 4 cut | ❌ | AALI 生态，v241 未装；pylum 无 |
| `cml_compiler.py` | 5 | 1 keep / 4 cut | ❌ | CML Compiler 是 v261/独立工具；pylum 无 |
| `environment.py` | 3 | CUT | ⚠️ 部分 | `pylum_detect` 覆盖安装/license 探测；**GUI 启动/作业查看没有** |

## 明确做不到 / 只能部分的 34 项

| 类别 | 数量 | 说明 |
|---|---|---|
| INTERCONNECT 专属 | 6 | API 根本不同，eval 发不通；pylum 无该产品会话 |
| MODE / 伴随优化 | 4 | lumopt 需 MODE 运行时 |
| AALI / CML 生态 | 9 | v261/外部工具，v241 未装（已 CUT） |
| MPI 并行运行 | 4 | 配置查询可做，批量/扫描运行无对应 |
| GUI 启动/作业 | 2 | `pylum_detect` 只探测不启动 |
| 产品会话管理（MODE/DEVICE/IC） | 3 | pylum 会话硬编码 FDTD |
| 专用优化编排（未逐项验证） | 6 | 通用 for 能近似，行为未对照 |

## 若要补齐，需做什么（按价值排序）

1. **`pylum_open_session(product=)`**：让 `LumSession` 支持 `FDTD/MODE/DEVICE/INTERCONNECT`（改 L182/L206）。这是解锁 MODE/DEVICE/IC 全部能力的**总闸门**。
2. **INTERCONNECT 专用路径**：lab 已证 eval 不可用，要单独的脚本文件执行 + 僵尸进程清理。
3. **并行/扫描编排**：把 for 循环封装成工具，或复用 knowledge 层的 compat recipe。
4. GUI/作业/AI/CML：按需求决定是否要（多数在 v241 上无价值）。

## 边界声明

- 本审计基于**能力面推断 + 已做的双跑对照**（只覆盖 FDTD 建模类 3 对象/属性）。
- 标"❌ 做不到"的是有直接代码证据的（如 INTERCONNECT 的 API 不兼容、pylum 只开 FDTD）。
- 标"⚠️ 部分"的是未被实测逐项验证的，**不能当作已验证可用**。
