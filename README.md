# pylum-mcp —— Lumerical v241 驱动层 MCP（校机 stdio）

> **版权 / 来源**：本项目为独立实现（MIT），**不是 fork**。与官方 `ansys/pylumerical-mcp`
> （Apache-2.0）、`ansys/pylumerical`（MIT）的关系、逐条差异（指针 + diff）、以及未标注
> 许可的民间库仅用于*另一个*项目 `lumerical-lab` 的说明，见 [UPSTREAM.md](UPSTREAM.md)。
> 本项目不复制、不分发任何上游源码或 Lumerical 专有的 `lumapi.py`。

两库闭环的**驱动层**。知识层是 102 上的 `lumerical-knowledge-mcp`（`http://10.101.54.192:8901/mcp`，
已挂 dsh）；本服务负责**真正把 Lumerical 跑起来**。

```
agent ──stdio──▶ pylum-mcp（校机，随用随起）
                     │ lumapi（v241 自带，线程亲和）
                     ▼
               Lumerical v241 引擎（build 8.31.3633）
```

设计依据：`rag-102/DRIVER_MCP_ADVISORY.md`（知识层会话给的建议）。

## 硬约束（来自建议文档，别违反）

- **stdio、随用随起，不做常驻服务**；102 不装 Lumerical、不加进程。
- **单后端** = v241 自带 `lumapi.py`（经 `LUMERICAL_HOME` 或 `v241\api\python` 解析）。
- **不封装 `add*` 家族**：agent 用 `pylum_eval` 直发 v241 原生命令，省 30 个工具。
- **每次 eval 自动跟一次 `getassertresults`**，把会话错误缓冲附加到返回值。

## 工具（17 个）

| 工具 | 作用 |
|---|---|
| `pylum_detect` | 探安装/导入/引擎 build（`getlicenseversion` 得 2024.0104）/license 可用性 |
| `pylum_open_session` | 开一个会话（每连接一个），返回 `session_id` |
| `pylum_close_session` | 关会话（空串=当前会话） |
| `pylum_eval` | 跑 LSF 代码；**自动附带 `assert_results`**（真报错在这儿） |
| `pylum_getv` | 取回工作区变量（eval 不回传 `?` 打印，必须「赋值 + getv」） |
| `pylum_feval` | 跑 `.lsf` **文件**（对象方法 `fdtd.feval(path)`，不是 LSF 的 `feval(...)`） |
| `pylum_run` / `pylum_stop` / `pylum_get_status` | 跑/停/查进度 |
| `pylum_save` / `pylum_load` | 存/读 `.fsp` |
| `pylum_getdata` / `pylum_getresult` | 读监视器/分析组数据 |
| `pylum_check_commands` | 静态查命令：`present`(606 符号) / `grammar` / `absent_on_build` / `unknown` |
| `pylum_verify_code` | 强化静态护栏（新增）：`compile()` 语法检查 + 方法调用/`eval("...")` 命令抽取 + difflib 拼写建议 + Purcell 方法学提示；不执行代码 |
| `pylum_guidance` | 自写 v241 工作流指导（新增）：8 主题，空参数列主题；文本原创，见 `lab-migration/GUIDANCE_MIGRATION.md` |
| `pylum_doc_lookup` | 单命令文档查询（新增）：**运行时**从用户自己的 Lumerical 安装读 `docs.json`（665 命令），不打包 Ansys 文档 |

## 这个 build 的硬事实（agent 必读，会写错的地方）

- **LSF 没有 `function` / `while` / `elseif` / `switch` / `continue`**；循环只有 `for`，
  没有用户函数。`median` 也**缺席**（用知识层 `compat.median.sort.v241.exact` 兜底）。
  → 写模板脚本前先过 `pylum_check_commands`。
- `lumapi` 的 `eval` **不回传 `?` 打印**：一律「`r = ...;` 赋值 → `pylum_getv("r")`」。
- `fftw` 返回**双边轴**（0→1/dt 全长），做频谱要自己切 `1:n/2`。
- FDTD 属性名是 **`simulation time`**（不是 `time span`）；`set()` 前先 `p = set;` 枚举名字。
- 新建对象默认名：dipole→`source`、time monitor→`monitor`；`add*` 后立刻按默认名 `select`。
- **early shutoff 会砍长仿真**（Q≈200 的腔 870fs 被截断）；跑环 down 前 `set("use early shutoff",0)`，
  且从**脉冲结束后**固定时刻截（如 300fs），否则 FWHM 全错。
- `getassertresults` 未文档化但**实测可用**（build 8.31.3633）——比 lumapi 的
  `Failed to evaluate code` 详细一个量级。

## 关键实现坑：lumapi 是**线程亲和**的（2026-11-12 实测定位）

FastMCP 把每个**同步** tool 丢进**任意 anyio 工作线程**执行。而 v241 `lumapi` 经 ctypes/COM
包装原生库，**会话句柄绑定创建它的线程**：一个线程 `FDTD()`、另一个线程 `eval()` → **永久挂死**。

症状（很迷惑人）：`pylum_detect` 正常（创建→使用→关闭都在同一次调用=同一线程），
但 `pylum_open_session` 之后 `pylum_eval` 永远不返回。

消元实验（校机实跑，`.tmp/elim_*.py`）：

| 实验 | 做法 | 结果 |
|---|---|---|
| C | 顶层 `import lumapi`，tool 里直接用 | ✅ 3.7 s |
| E | `import lumapi` 放 tool 内部（懒加载） | ❌ 挂死 |
| D | `LumSession`（懒加载 + 锁） | ❌ 挂死 |
| probe | 同样的代码，单个普通线程 + 无 anyio loop | ✅ 4 s |

**修复**：`LumSession` 起**一个专用所有者线程**，`prewarm()` 在该线程 import lumapi
（COM 套间在那里初始化），此后**所有** lumapi 调用经命令队列投递到该线程执行。
`server.py::main()` 在 `mcp.run()` **之前**调 `prewarm()`。

修好后 `smoke_raw.py` 全绿：

```
INIT_OK pylum-mcp 2025-06-18
TOOLS 14
DETECT success=True build=8.31.3633 lic=2024.0104
OPEN True lum_1 lic: 2024.0104
EVAL success=True asserts=0
GETV r = 42.0
CLOSE True
SMOKE_OK
```

## 部署

校机（Windows，部署在用户自己的用户目录，无管理员）：

```
D:\yzd\pylum-mcp\
  server.py  lum_session.py  whitelist_check.py  whitelist.json
  smoke_raw.py  smoke_test.py  README.md
```

Python 用校机的 conda 环境（已含 `mcp==1.30.0`）：

```
D:\yzd\miniconda3\envs\lumerical-lab\python.exe
```

自检（校机上跑）：

```
D:\yzd\miniconda3\envs\lumerical-lab\python.exe D:\yzd\pylum-mcp\smoke_raw.py
```
→ 末尾 `SMOKE_OK` 即通。

## 挂载配置（**已备好，暂未应用**）

见 `mcp-config.dsh.pylum.yml`。要点：

- `command` **必须写绝对路径**的 python：magpie/DSH 的 stdio 子进程环境会被清洗，
  裸 `python` / `node` 解析不到（这正是 firefox-devtools 被 magpie 冲坏的同一根因，
  cf. yetone/magpie#5201 / #5776）。
- `failOnStartupError: false`：启动失败不要判死，让面板继续可用。
- `toolCallTimeoutMs` 给大一点（真跑仿真要几分钟）。
- `LUMERICAL_HOME` 显式指到 v241（`LUMERICAL_HOME` 不在清洗名单里，能传进去）。

**不要通过 magpie 的 Library 添加本服务**：magpie 会把 stdio 条目物化成裸解释器命令，
并在同步时覆盖手写配置。手写进 dsh profile 才稳（同 firefox-devtools 的处置）。

## 与知识层的闭环工作流

1. **写脚本前**：`lumerical-knowledge-mcp.lookup_lumerical_compatibility(
     feature, target_id="lumerical-2024r1-school-capture")` —— 确认这条命令在这个 build 上存在。
     68 条"docs.json 缺失"的命令其实原生存在（**文档缺口 ≠ 能力缺口**）。
2. **本地静态检查**：`pylum_check_commands(code)` —— 抓拼写、抓 `function/while/median` 这类
   build 上真缺席的东西；`unknown` ≠ 缺席。
3. **建模型**：`pylum_eval` 直发原生 `add*`（没有 wrapper）。
4. **跑**：`pylum_run`；环 down 类先关 early shutoff，并检查 auto shutoff 是否提前触发。
5. **失败**：直接看返回里的 `assert_results`（`getassertresults`）→ 改 → 重跑。
6. **发现新版本差异**：抓 `getcommands` 快照 → 知识层 `import_capability_snapshot.py` 入库。

## 边界（诚实）

- 校机无可用 license 会话时，一切 L2+ 验证 = blocked；**不要发明运行时证据**。
- 拓扑优化四件套（`topoparams*`）是 lumopt 内部函数，官方明说签名会变，别承诺行为。
- `pylum_check_commands` 的白名单来自 2026-11-10 的 `getcommands` 快照（606 符号，
  build 8.31.3633）；换 build 要重抓快照并重建 `whitelist.json`（`build_whitelist.py`）。