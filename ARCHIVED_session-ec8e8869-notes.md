# 归档笔记：会话 session-ec8e8869-6a0e-4ec3-a69d-faac06a56abb

- **标题**：数据给lummcp
- **时间**：2026-11-13 凌晨（最后更新 2026-11-22 归档前补记）
- **工作目录**：`S:\apps\llm\agentwork`
- **会话规模**：14 轮
- **主题**：校机安装官方 `ansys-lumerical-mcp` 实测、pylum-mcp 与官方的关系、`_pylum_close` 修复与验证

> 归档目的：把会话里**有长期价值、且尚未落码/落记忆**的**结论与状态**固化下来。
> 纯技术踩坑已落在 `pylum-mcp/server.py` 的 `_SERVER_INSTRUCTIONS`（L31–L92），不在此重复。

## 一、核心结论（设计关系，长期有效）

**pylum-mcp 与官方 `ansys-lumerical-mcp` 是「互补的两层」，不是「谁替代谁」。**

| | pylum-mcp（自研） | 官方 ansys-lumerical-mcp |
|---|---|---|
| 进程模型 | **进程内**（MCP server 与 Lumerical 引擎同进程） | **子进程**（持久 Python subprocess 托管所有会话） |
| 定位 | 结构化、带校验、带指导、带 AI 的工具面 | 标准「库 + 壳」（Ansys/Synopsys 维护，面向最新版） |
| 强项 | `pylum_check_commands`（build 白名单校验）、`getassertresults` 真错误反馈、`_SERVER_INSTRUCTIONS` 坑集 | 官方维护、工具面标准、跨平台、`restart_session` 逃生舱 |

**关键判断**：官方每次调用最终也要通过 `lumapi` 翻译成同一个 v241 引擎，
所以**v241 的坑两边都会撞**——用官方写脚本，但把 LSF 丢给引擎前先过校验
（`pylum_check_commands` 或命令对照表）。推荐管线：**官方 helper 写脚本 → pylum 校验 → 跑 → 读 assert_results 改**。

## 二、复用结论（用户洞察，已验证）

**不用重写 pylum-mcp，可直接复用官方的子进程类。**

- 官方的「持久 Python 子进程会话」是一个**独立、公开可导入的类**，不在那 6 个工具里，是单独的共享包。
- 已在校机官方 venv 里实测验证：可以直接拿来用，不必把 pylum-mcp 整体重写成子进程模型。
- 含义：pylum-mcp 的「进程内 + 线程亲和」是当初的实现选择，**子进程模型是更稳的替代**，可按需切换。

## 三、`_pylum_close` 修复（已验证、已同步）

- **毛病**：`pylum_close_session` 对 `_pylum_current` 漏写 `global` → Python 当局部变量 → 关闭时 `UnboundLocalError`。
- **修法**：在 `_pylum_startup.py` 的 `_pylum_open` / `_pylum_close` 补 `global _pylum_current`。
- **验证**：两层验证都过（本地假引擎 + 校机实际落地文件跑功能验证）。
- **同步**：本地仓库副本 + 校机都已是修版，逐字核对一致，两边都留了备份。
- **落码**：`server.py` L89–L91 已备注此修复。

## 四、归档时状态清单（截至 2026-11-13 凌晨）

| 项 | 状态 | 说明 |
|---|---|---|
| 验证 `_pylum_close` 修好 | ✅ 完成 | 两层验证都过 |
| 同步回本地 + 校机 | ✅ 完成 | 逐字一致，两边留备份 |
| 真机端到端跑一遍 | ❌ 当时没跑成 | 卡在「程序启动不了」，**与本次修复无关** |

> 注：「程序启动不了」的**真正根因**，在后续会话（2026-11-18）才定位——是 **lumapi 线程亲和（COM/STA）挂死**，
> 已用「单一所有者线程 + prewarm」修复，pylum-mcp stdio 冒烟 `SMOKE_OK`。此为归档后补充，非本会话结论。

## 五、其他值得记住的点

- **官方包对 v241 的支持原话**（从校机 venv 逐字抠出，非杜撰）：`ansys\lumerical\core\autodiscovery.py` 中的自动发现逻辑——官方走 `ansys-tools-path` 自动发现安装目录，`LUMERICAL_INSTALL_DIR` 显式传最稳。
- **pwsh 工具在 runner 层挂死**：`Windows Job runner exited with exit code 1`，连 `Write-Host "hi"` 都报，是 harness 环境问题，非脚本问题。
- **踩坑全集已落码**：`server.py` `_SERVER_INSTRUCTIONS`（L31–L92）覆盖命令名坑、LSF 语言限制、eval 怪癖、数值/属性、部署坑五类，客户端一连上来自动注入。

## 六、相关落点

- 技术踩坑 + 工作流：`repos/pylum-mcp/server.py` `_SERVER_INSTRUCTIONS`
- 驱动层说明：`repos/pylum-mcp/README.md`
- 官方栈实测（2026-11-18，归档后补）：见 deja 记忆 + 本会话记录
- 挂载配置（未应用）：`repos/pylum-mcp/mcp-config.dsh.pylum.yml`
