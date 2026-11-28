# lumerical-lab 离线迁移成果（待校机验收）

> 目标：把 `lumerical-lab`（100 工具合并版）中有价值、且**不需要校机**的部分先做完，
> 每个阶段做 no-loss 检查，确保不丢东西。校机连上后再补做需要真机的阶段。

**状态：离线部分全部完成，静态验证通过；真机对照与发布待校机。**

## 阶段与 no-loss 证据

| 阶段 | 产物 | No-loss 检查 | 状态 |
|---|---|---|---|
| 0 来源审计 | [SOURCE_AUDIT.md](SOURCE_AUDIT.md) | 32/32 文件有归属，未归属 **0** | ✅ |
| 1 工具盘点/去留 | [TOOL_INVENTORY.md](TOOL_INVENTORY.md) | 100/100 工具有去向，未决定 **0**；救回 11 个被误砍的 v241 可用工具 | ✅ |
| 2a verify 能力迁移 | [verify_enhanced.py](verify_enhanced.py) + [VERIFY_MIGRATION.md](VERIFY_MIGRATION.md) | 10 项能力：8 离线迁移、2 明确 deferred（docs.json），静默丢失 **0**；7 用例自测通过 | ✅ |
| 2b guidance 自写 | [guidance_v241.py](guidance_v241.py) + [GUIDANCE_MIGRATION.md](GUIDANCE_MIGRATION.md) | 8/8 主题覆盖；34 命令全对 606 快照（3 个反例）；`coverage_ok=true` | ✅ |
| 2c 命令映射校验 | [COMMAND_MAP.md](COMMAND_MAP.md) | 77 命令实例：40 FDTD 快照命中 + 36 按域归类 + 1 误抽排除；UNCLASSIFIED **0** | ✅ |

## 关键数字

- lab 工具总数 **100**：保留 88（76 迁移 + 12 自写）、砍 12（9 硬依赖 v261 + 3 无 license）
- 初版按模块名整块砍 23 个，复核后**救回 11 个**有真实 v241 价值的工具
- guidance 初稿把 `addpolygon` 当可用命令（v241 无此命令），被覆盖率检查抓出并改为 **`addpoly`**
- verify 自测抓出并修复 2 个 bug：`while` 被跳过（漏报 absent）、`getresult` 单命令误触发 Purcell 提示

## 静态验证

- `py_precheck.py`：`verify_enhanced.py` / `guidance_v241.py` 均 **PASS**
- `verify_enhanced` 7 用例自测：syntax_error / bare_command / method_call / eval_string / typo / absent_keyword / purcell 全部符合预期
- `guidance_v241.verify_coverage()`：`coverage_ok=true`

## 待校机补做（不在本离线范围）

1. `lumerical_doc_lookup` / `docs.json` 查询（需校机 `docs.json`，或改运行时从用户安装读）
2. DEVICE/HEAT/CHARGE/MODE 命令的对应产品 `getcommands` 快照（2c 中 36 个快照外命令的运行时验证）
3. 新旧实现双跑对照（同一批 LSF 脚本返回一致性）
4. 发布（等 3 通过后才推）

## 版权立场（延续 pylum-mcp 的 UPSTREAM.md）

- 本目录所有 `.py` 为**本项目自写**，不复制 lab 或任何民间库源码
- `verify_enhanced.py` 吸收的是 lab `verify.py` 的**能力设计**（非代码），自己实现
- `guidance_v241.py` 覆盖 lab 的 8 个主题，但**文本原创**，不抄 lab/官方原文
- 两个无 license 民间库的代码**未进入**本成果
