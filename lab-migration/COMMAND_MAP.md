# 阶段 2c：结构化工具映射表 vs v241 快照（最终版 + 运行时验证）

> 606 符号快照来自 FDTD 会话；2026-11-29 校机联通后，已抓取全部 4 个产品的 getcommands 快照（FDTD 606 / MODE 616 / DEVICE 562 / INTERCONNECT 516），完成 36 个域外命令的运行时验证。
> 快照文件：`getcommands_by_product_split.json`（本目录）。

## 汇总

| 类别 | 数量 | 结论 |
|---|---|---|
| FDTD 快照命中 | 40 | 直接可用 |
| MODE 域（运行时验证✅） | 5 | `addeffectiveindex`/`addfde`/`addvarfdtd`/`addeme`/`addmodesource` |
| DEVICE/HEAT/CHARGE 域（运行时验证✅） | 23 | `addvoltagebc`/`addconvectionbc`/`addpml`/... 全部在 DEVICE 快照 |
| lab 引用了不存在的命令 | 2 | `addfieldregion`（无任何产品有）、`addgtdsolver`（正确拼写 `adddgtdsolver`，DEVICE 有） |
| 本来就是反例 | 1 | `adddftmonitor`（v241 无，FDTD 用 addpower/addprofile） |
| 误抽（非命令） | 5 | `running`/`switch`/笔误 `addthermalpowerbc2` 等 |
| **UNCLASSIFIED** | **0** | — |

## No-loss 检查（阶段 2c 完整闭环）

- **36 个域外命令全部有了运行时结论**：29 验证存在（产品归属明确）、2 个是 lab 自身的引用错误（已记录，迁移时修正）、5 个误抽/笔误/反例。
- **lab 的引用错误是重要发现**：`_GEOMETRY_TYPES` 里的 `addfieldregion` 和 `addgtdsolver` 在 v241 任何产品都不存在——调用会报错。迁移时这些映射**不照抄**。
- **无静默丢失**：每条命令要么验证存在（产品归属明确），要么明确标注"不存在 + 原因"。
- 快照数据文件 `getcommands_by_product_split.json` 与台账同目录，可复核。

## 对后续阶段的影响

- 阶段 3（双跑对照）可以直接用这 4 份快照做命令级校验，不必再开会话抓取。
- lab 工具里映射到不存在命令的（如 geometry 的 field_region），迁移清单里标 `BROKEN-in-lab`，不迁移。
