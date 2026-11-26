# 来源、版权与指针（UPSTREAM / ATTRIBUTION）

> 这份文件说明 `pylum-mcp` 里每样东西从哪来、谁拥有版权、与上游的关系。
> 目标：可审计、不冒用、可回溯到官方仓库。

## 一句话

**`pylum-mcp` 是本项目独立编写的实现**，不是任何仓库的 fork。它只依赖
**Lumerical v241 安装自带的 `lumapi.py`**（软件本身归 Ansys/Synopsys，本项目不复制、不分发它）。

## 1. 代码来源矩阵

| 文件 | 来源 | 版权/许可 |
|---|---|---|
| `server.py`、`lum_session.py`、`whitelist_check.py`、`build_whitelist.py`、`smoke_raw.py`、`smoke_test.py` | **本项目原创**（2026-11-11/12 编写，实测驱动 v241） | 本项目 MIT（见 `LICENSE`） |
| `whitelist.json` | 数据文件：从 `lumerical-2024r1-school-20261110` 运行时 `getcommands` 快照（606 符号 + 语法探针）生成 | 事实数据（命令名/版本号），非版权表达；生成脚本 `build_whitelist.py` 在本项目 |
| `README.md`、`WORKFLOW-three-layer.md`、`ARCHIVED_session-ec8e8869-notes.md`、两份 `mcp-config*.yml` | 本项目文档 | 本项目 MIT |

**本项目不包含任何来自下列仓库的源码拷贝**（已逐文件核对，见 §3）。

## 2. 上游指针（「指针 + diff」的指针部分）

| 项目 | 角色 | 仓库 / 许可 | 本项目与它的关系（diff） |
|---|---|---|---|
| `ansys/pylumerical-mcp` | **官方 MCP server** | https://github.com/ansys/pylumerical-mcp — **Apache-2.0** | **不复制代码**。只参考其设计思想（stdio、多会话、guidelines）。差异：本项目用 v241 自带 `lumapi.py` 而非 pip 版 PyLumerical；专注单 build（8.31.3633）的**能力白名单校验** + `getassertresults` 真错误反馈；工具面 14 个而非官方 6 个。 |
| `ansys/pylumerical` | **官方 Python API** | https://github.com/ansys/pylumerical — **MIT** | 不导入、不打包。本项目直接调用 v241 安装自带的 `lumapi.py`；官方库要求的 Python 3.12+ 与校机 mcp 1.x 环境不兼容（详见 WORKFLOW）。 |
| `zxqcreations/Lumerical_MCP_Skill` | 民间库 | https://github.com/zxqcreations/Lumerical_MCP_Skill — **仓库未标注 license** | **不在 pylum-mcp 中使用**。其代码被合并到**另一个项目** `lumerical-lab`（见该项目 README §1）；因未标注许可，`lumerical-lab` 的分发需另行评估，与本项目无关。 |
| `leisymqaz/lumerical-fdtd-mcp` | 民间库 | https://github.com/leisymqaz/lumerical-fdtd-mcp — **仓库未标注 license** | 同上，仅用于 `lumerical-lab` 的 environment 模块；未进入本项目。 |
| `rag-102/DRIVER_MCP_ADVISORY.md` | 设计建议文档 | 本项目工作区内部文档，未公开 | 本项目采纳其架构约束（stdio/随用随起、单后端、12 工具集、eval 后查 assert），属**设计启发**，非代码拷贝。 |

## 3. 为什么说是「指针 + diff」而不是 fork

用户要求「把官方的改为指针 + diff，能指向官方 repo」。具体做法：

- **指针**：§2 表格给出官方仓库 URL + 精确许可证 + 本项目差异。
- **diff**：本项目与官方不是同源代码，无法用 `git diff` 表达。因此差异以**语义清单**（§2 最后一列 + `WORKFLOW-three-layer.md`「为什么 pylum 和官方都要」）逐条列明：后端、Python 版本、工具面、校验方式、错误反馈。
- **可核对**：`grep -r "ansys" *.py` → 无匹配（本项目源码不 import 官方包）；`whitelist.json` 是从运行时快照生成的数据，不含源码。

## 4. 第三方运行时依赖（不随本项目分发）

- **Lumerical v241 / `lumapi.py`**：专有软件，归 Ansys, Inc. and/or its affiliates。用户须自行安装合法授权的版本；本项目只在运行时通过 `LUMERICAL_HOME` 定位它。
- **Python `mcp` / `FastMCP`**：采用官方 distribution 的许可证（MIT / Apache），由 pip 安装，不在仓库内。

## 5. 版权声明（本项目部分）

Copyright (c) 2026 takomitkm. 本项目自写部分以 MIT 许可发布（见 `LICENSE`）。
上游 Ansys/Synopsys 的软件与文档版权归原作者；本项目不主张其所有权，也不在其上施加 MIT。
