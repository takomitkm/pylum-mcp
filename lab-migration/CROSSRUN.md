# 阶段 3：新旧双跑对照（校机实测）

> 2026-11-29 校机 v241（build 8.31.3633）。结果数据：`crossrun_result.json`。

## 方法

- **旧路径**：lumapi 方法调用（`addrect()` + `set()` 等），即 lumerical-lab 结构化工具最终发的指令
- **新路径**：原生 LSF 字符串经 `eval()`（`addrect; set("x span",2e-6);`），即 pylum_eval 转发的指令
- 两条路径各开**独立的隐藏 FDTD 会话**，互不污染

## 结果

| 检查项 | 结果 |
|---|---|
| 对象 r1（rect）创建，两条路径 | ✅ 都成功（select 验证） |
| 对象 src1（dipole）创建，两条路径 | ✅ 都成功 |
| 对象 mon1（power monitor）创建，两条路径 | ✅ 都成功 |
| x span = 2e-6 | ✅ 一致且正确 |
| y span = 1e-6 | ✅ 一致且正确 |
| **all_match** | **true** |

## 过程中发现并修正的问题（自查证据）

1. **首版脚本两条路径跑在同一会话** → 第二次叠加在第一次对象上，对比不公平。改为各开干净会话。
2. **首版漏了 `addfdtd`** → `addrect` 报 OK 但 `getobjectlist()` 只返回 `['::model::']`，实际没建模。补齐 solver region 先建。
3. **`get("material")` 在选中 rect 时报错** → 改用已验证可用的 `get("x span")`/`get("y span")` 作数值判据。
4. **`getobjectlist()` 在 v241 只返回 `['::model::']`**（实测确认）→ 不能当对象清单指标；改用逐个 `select("<name>")` 成功作为存在判据。这是关键修正：否则"两边都空"会被误判为一致。

## 结论

在可验证的操作面上，新路径（pylum 的原生 eval）与旧路径（lab 的结构化调用）**行为一致**：对象创建、属性赋值都相同。可以按计划把 verify_enhanced / guidance / doc_lookup 接进 pylum server.py。

**范围声明**：本次覆盖建模类操作（FDTD solver + rect/dipole/power + 属性读写）；**未覆盖**求解运行、结果提取、DEVICE/MODE 产品、扫描——这些不在双跑对照范围内，迁移后若要用需另测。
