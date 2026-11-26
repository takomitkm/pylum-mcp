# 三层校验编排：官方 → pylum → knowledge

> 目标：写 Lumerical v241 仿真脚本时，**串行过三层校验**，每层兜住不同深度的问题。
> 这是给 agent 的工作流指引（不是代码）；三个 MCP 各自独立，按顺序调用即可。

## 三层各管什么（为什么是这个顺序）

| 顺序 | 层 | 回答的问题 | 工具 | 失败时暴露什么 |
|---|---|---|---|---|
| ① | **官方 ansys-lumerical-mcp** | 「这类仿真**标准怎么写**？」 | `get_guidelines_for`（先 `workflow`，再按任务取 `fdtd_workflow`/`geometry`/`materials`/`sweeps`/`fdtd_results`） | 方向错 / 用了官方不推荐的 API |
| ② | **pylum-mcp**（自研） | 「这些命令在**这个 build（v241 / 8.31.3633）真存在吗**？」 | `pylum_check_commands(code)` → 返回 `present`/`grammar`/`absent_on_build`/`unknown` | 拼写错 / `function`/`while`/`median` 这类 build 缺席关键字 |
| ③ | **lumerical-knowledge-mcp**（102） | 「知识库里有没有**现成兼容配方**兜底？」 | `lookup_lumerical_compatibility(feature, target_id="lumerical-2024r1-school-capture")`；必要时 `search_lumerical_docs` | 文档缺口 ≠ 能力缺口（68 条 docs.json 没有但原生可用）；build 特有的坑 |

**串行逻辑**：① 拿到「正确写法」→ ② 把脚本过一遍 build 级校验 → ③ 遇到 build 特有的坑（文档沉默、已知 bug）查知识库配方。上一层过了不代表下一层不用过——官方的通用指南**不知道 v241 的具体缺席关键字**，只有 ② 知道。

## 标准流程（可直接照做）

```
1. 官方 get_guidelines_for("workflow")            → 总体工作流
   官方 get_guidelines_for("fdtd_workflow" 等)     → 任务专属指南
2. 按指南写 LSF 脚本（用原生 v241 命令 addfdtd/addrect/...）
3. pylum_check_commands(script)                    → 静态校验
     absent_on_build > 0  → 改用替代命令（见 server.py 坑集）
     unknown              → 别当"不存在"，去 ③ 查
4. （可选，写之前）knowledge.lookup_lumerical_compatibility(feature)
   → 确认命令在本 build 存在，或取现成 recipe
5. 官方 open_session(product=..., hide=True)       → 展开/执行
   官方 execute_python_code(...)                   → 跑
   卡死 → 官方 restart_session（子进程逃生舱）
6. 用 pylum eval 跑错误敏感段，读返回里的
   assert_results（getassertresults 真错误缓冲）  → 改 → 重跑
7. 发现新的 build 差异 → 抓 getcommands 快照 → 回填 knowledge
```

## 为什么 pylum 和官方都要（不重复）

- **官方是高层抽象**：每次调用最终也经 `lumapi` 翻译成同一个 v241 引擎 → **v241 的坑两边都会撞**。官方的 `get_guidelines_for` 是「通用最佳实践」，**不含 build 专属缺席关键字**。
- **pylum 是 build 级校验**：`pylum_check_commands` 对照 2026-11-10 抓的 `getcommands` 快照（606 符号，build 8.31.3633），能报 `absent_on_build`——这是官方没有的。
- **knowledge 是知识库兜底**：兼容 registry + 4 集合 / 16418 chunks，专治「文档沉默」和「这个 build 的已知坑」。

## 状态与前提（2026-11-24 实测）

| 组件 | 状态 | 运行方式 |
|---|---|---|
| 官方 ansys-lumerical-mcp | ✅ stdio 通（6 工具） | `ssh.exe -T school-guest-pc2` + `D:\yzd\miniconda3\envs\py312\Scripts\ansys-lumerical-mcp.exe` |
| pylum-mcp（回退版） | ✅ SMOKE_OK（14 工具） | `ssh.exe -T school-guest-pc2` + `D:\yzd\miniconda3\envs\lumerical-lab\python.exe D:\yzd\pylum-mcp\server.py` |
| lumerical-knowledge-mcp | ⚠️ 服务活着（102:8901 返回 200），但 dsh profile 里 `disabled: true`，需启用才能调 |

**SSH 锚点**：本地 13401 常断，统一走 `school-guest-pc2`（经 102），bat 也是自动降级到它。
**pylum 版本**：已回退到 mcp 1.x 进程内版（单所有者线程 + prewarm），**必须用 `lumerical-lab`(py3.11, mcp 1.30) env 跑**；py312/official_venv 是 mcp 2.x，不兼容。子进程改造版已备份（`*.bak-before-rollback-*`），未删除。

## 坑集速查（pylum 校验重点抓这些）

- 命令名：`addmonitor→addpower/addprofile`、`addsource→adddipole/addmode`、`addsource→addgaussian/addplane/addimportedsource`
- LSF 无 `function`/`while`/`elseif`/`switch`/`continue`，循环只有 `for`；`median` 缺席（用排序 recipe 或 knowledge 的 `compat.median.sort.v241.exact`）
- `eval` 不回显 `?`：赋值 + `getv`；跑文件用 `fdtd.feval(path)`
- `fftw` 双边轴；FDTD 属性叫 `simulation time`；高 Q 腔关 `use early shutoff`
- 部署坑：`ANSYSLMD_LICENSE_FILE` 会被 MCP SDK 从子进程环境剥掉，需显式注入（pylum 已处理）

完整坑集见 `pylum-mcp/server.py` 的 `_SERVER_INSTRUCTIONS`（L31–L92，客户端一连上来自动注入）。
