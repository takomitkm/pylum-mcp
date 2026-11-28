# 阶段 2a：verify 能力迁移对照（no-loss 证据）

> lab `verify.py` 的每项能力 → pylum 的落点。离线自测于 2026-11-29。

| lab verify.py 能力 | pylum 落点 | 状态 |
|---|---|---|
| `compile()` 语法检查 | `verify_enhanced.py::verify_code` 的 `syntax` 字段 | ✅ 自测 `syntax_error` 用例 `syntax_ok=False` |
| 命令抽取：裸调用 `addfdtd()` | `_extract_commands` 的 `_IDENT` 扫描 | ✅ `bare_command` 用例抓到 3 个 present |
| 命令抽取：`obj.addfdtd(...)` 方法调用 | `_extract_commands` 的 `ast.Call` + `Attribute` | ✅ `method_call` 用例抓到 2 个 present |
| 命令抽取：`eval("...")` 内嵌字符串 | `_extract_commands` 的 string literal 扫描 | ✅ `eval_string` 用例抓到 2 个 present |
| 对照 v241 `docs.json` keys | **不迁移**（需校机 docs.json） | ⏸ 阶段 2d 校机补；返回 `deferred` 字段明示 |
| 对照 606 符号 getcommands 快照 | `whitelist.json` + `buckets` | ✅ 等价（且更强：区分 absent/unknown）|
| fuzzy `difflib` 拼写建议 | `difflib.get_close_matches` | ✅ 自测 `adfdtd` → 建议 `addfdtd` |
| Purcell 方法学提示 | `methodology_notes`（需 Purcell 专属触发，已修误报）| ✅ 自测 `dipolepower` 触发、`getresult` 单命令不误报 |
| 不执行用户代码（checker not runner）| `verify_code` 纯静态 | ✅ 无 lumapi 调用 |
| `lumerical_doc_lookup(command)` | **不迁移**（需校机 docs.json） | ⏸ 阶段 2d |

## No-loss 检查（阶段 2a）

- verify.py 能力项：**10**（上表）
- 已离线迁移/等价：**8**
- 明确 deferred 到校机阶段：**2**（docs.json 相关，已显式标注，不算丢失）
- 静默丢失：**0**
- 自测覆盖：7 个用例（syntax_error / bare_command / method_call / eval_string / typo / absent_keyword / purcell）全部符合预期
- 静态预检：`py_precheck` PASS、`ruff` All checks passed
- **结论：无丢失**。2 项 deferred 是数据依赖（docs.json 在校机），已在 `deferred` 字段透明标注，阶段 2d 补。
