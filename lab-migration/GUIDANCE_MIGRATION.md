# 阶段 2b：guidance 自己重写（no-loss 证据）

> lab `guidance.py` 的 8 个主题 → 自写 `guidance_v241.py`。文本原创（基于本项目自己的 v241 实测与命令快照），不抄 lab/官方原文。

| lab guidance 主题 | 自写版 | 状态 |
|---|---|---|
| workflow | ✅ | 自写，8 步工作流用 pylum 工具名 |
| fdtd_solver | ✅ | 自写，含 simulation time / early shutoff 坑 |
| geometry | ✅ | 自写，命令来自 606 快照 |
| materials | ✅ | 自写，含 getmaterial 枚举 / aalib 缺席提示 |
| sources_monitors | ✅ | 自写，源/监视器选型 + 本 build 缺席命令反例 |
| results_data | ✅ | 自写，含 fftw 双边轴 / eval 不回显坑 |
| sweeps | ✅ | 自写，for-only 限制 |
| purcell_qd | ✅ | 自写，含 Q=FWHM / 假峰警惕 |

## No-loss 检查（阶段 2b）

- lab 主题数：**8**；自写覆盖：**8/8**；缺失：**0**
- 自写文本中提及的命令：**34**
  - 在 606 符号快照中可验证：**31**
  - 明确标为反例（"本 build 没有"）：**3**（`addmonitor`/`addsource`/`adddftmonitor`）
  - 未验证：**0**
- 过程中修正的错误：初稿写了 `addpolygon`（不在 v241 快照），经覆盖率检查发现并改为 **`addpoly`**——这正是 no-loss 检查的价值（不只是防丢，也防写错）
- 静态预检：`py_precheck` PASS
- `coverage_ok`：**true**
- **结论：主题无丢失，命令全部对上本 build 证据**
