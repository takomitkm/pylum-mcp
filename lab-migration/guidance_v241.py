# -*- coding: utf-8 -*-
"""Self-written v241 workflow guidance for pylum-mcp.

This is original text based on this project's own runtime probes and the
v241 command snapshot — NOT copied from lumerical-lab's guidance.py (which was
adapted from the official pylumerical-mcp contexts, Apache-2.0). Covers the same
8 topics so no guidance value is lost. Commands are native v241 LSF names.
"""
import json
from pathlib import Path

_WL = Path(__file__).resolve().parent.parent / "whitelist.json"

TOPICS = {
    "workflow": """# v241 建模工作流（pylum 视角）
1. pylum_open_session 开隐藏会话（拿 session_id）。
2. 用 pylum_eval 发原生命令建模：先 addfdtd 定仿真区域，再 addrect/addcircle 等建结构。
3. 设材料：优先库内材料；自定义用 addmaterial 后设属性。
4. adddipole/addmode/addplane 加源；addpower/addprofile 加监视器。
5. 跑仿真前先 pylum_check_commands 过一遍脚本（抓 build 缺席关键字）。
6. pylum_run 执行；长 ring-down 关 "use early shutoff"。
7. 用 pylum_getresult / pylum_getdata 取结果；失败看 eval 返回的 assert_results。
8. 空跑/优化后 pylum_save 存档，pylum_close_session 释放 license。""",

    "fdtd_solver": """# FDTD 求解器（v241）
- 仿真区域用 addfdtd；时间属性名是 "simulation time"（不是 time span）。
- 边界条件、网格精度（mesh accuracy）、自动 shutoff 都在 addfdtd 对象上设。
- 高 Q 腔：把 "use early shutoff" 设 0，否则长 ring-down 被砍、FWHM 失真。
- 先 p = set; pylum_getv("p") 枚举属性名，再 set("属性", 值)——别猜属性名。
- 跑之前确认 license 可用（pylum_detect 报 licenseversion）。""",

    "geometry": """# 几何（v241）
- 原生 add 命令：addrect / addcircle / addring / addpoly / addtriangle / addpyramid / addsphere /
  addplanarsolid / addstructuregroup / addanalysisgroup / addimport / adduserprop / addcustom。
- 每个对象加完立刻用默认名选中：源→"source"、时间监视器→"monitor"；建议显式传 name=。
- 尺寸单位用米（如 x_span=1e-6）；材质用 set("material", "name")。
- 用 pylum_check_commands 确认 add* 命令在 606 符号快照里存在（文档沉默≠能力缺席）。""",

    "materials": """# 材料（v241）
- 优先库内材料：先 r = getmaterial; pylum_getv("r") 列出可用名字，别硬编码。
- 自定义材料用 addmaterial，再逐属性设值。
- 色散材料注意模型适用性；波长范围要和源/监视器一致。
- v241 没有 aalib（AI 材料库）——遇到相关命令报 unknown 属正常。""",

    "sources_monitors": """# 源与监视器（v241）
- 全局设置一次：setglobalsource("wavelength start/stop", ...) 与
  setglobalmonitor("use source limits",1) / ("frequency points",101)，单个源/监视器继承。
- 选源：波导 S 参数→addport；导模→addmode；点偶极子/Purcell/LED→adddipole；
  导入场→addimportedsource；平面波→addplane；高斯→addgaussian。
- 监视器：addpower（功率）、addprofile（场分布）、addtime（时域）、
  addmodeexpansion（模式分解）。
- 注意：本 build 没有 addmonitor/addsource/adddftmonitor——用上面的具体命令。""",

    "results_data": """# 结果与数据（v241）
- 取结果用 pylum_getresult(object, result_name) 或 pylum_getdata(dataset, attribute)。
- fftw 返回双边轴（0..1/dt 全长），做频谱要自己切 1:n/2。
- eval 不回显 `?` 打印——一律"赋值 + pylum_getv("var")"。
- 大数组返回会被截断（>20000 元素给 shape/dtype/preview），避免撑爆上下文。
- Purcell/Q：从共振峰 FWHM 算 Q，先确认 ring-down 完整再取谱。""",

    "sweeps": """# 扫描（v241）
- 用 LSF 的 for 循环做参数扫描（本 build 没有 while/function/switch/continue）。
- 每次循环内改参数→run→取结果→存数组；循环外统一输出。
- 中途失败看 assert_results 定位是语法还是 license 问题。
- 长扫描分段做，别一次跑完——pylum_run 期间会话被占用。""",

    "purcell_qd": """# Purcell / 量子点（v241）
- 偶极子源放在腔反节点（antinode），方向对齐腔模偏振。
- Q 从共振峰 FWHM 提取：Q = f0 / Δf；先关 early shutoff、从脉冲结束后固定时刻截数据。
- dipolepower / stackpurcell 等命令触发本工具的方法学提示（methodology_notes）。
- 警惕假象：截断的 ring-down 会给偏小的 Q（曾见 Q=7.6 的假峰），务必核对时域衰减完整性。""",
}

def verify_coverage():
    """No-loss: all 8 lab guidance topics must exist, and every command named
    in the text should be in the v241 whitelist (or explicitly flagged absent)."""
    wl = json.load(open(_WL, encoding="utf-8"))
    symbols = {s.lower() for s in wl.get("symbols", [])}
    absent = set(wl.get("absent_keywords", []))
    import re
    missing_topics = []
    expected = {"workflow", "fdtd_solver", "geometry", "materials",
                "sources_monitors", "results_data", "sweeps", "purcell_qd"}
    for t in expected:
        if t not in TOPICS:
            missing_topics.append(t)
    # commands mentioned as `cmd(...)` or bare known add* tokens
    mentioned = set()
    for t, body in TOPICS.items():
        for m in re.findall(r'\b(add\w+|set\w+|get\w+|dipolepower|stackpurcell|fftw)\b', body):
            mentioned.add(m.lower())
    # Commands explicitly mentioned as ABSENT ("本 build 没有 ...") are
    # intentional counter-examples, not recommendations - don't flag them.
    NEGATIVE_MENTIONS = {"addmonitor", "addsource", "adddftmonitor", "while", "function"}
    unverified = sorted(m for m in mentioned
                        if m not in symbols and m not in absent and m not in NEGATIVE_MENTIONS)
    return {
        "topic_count": len(TOPICS),
        "expected_topics": len(expected),
        "missing_topics": missing_topics,
        "commands_mentioned": len(mentioned),
        "negative_examples": sorted(m for m in mentioned if m in NEGATIVE_MENTIONS),
        "commands_unverified": unverified,
        "coverage_ok": not missing_topics and not unverified,
    }

def get_guidance(topic: str) -> dict:
    """Return the self-written playbook for a topic (or the topic list)."""
    if topic in TOPICS:
        return {"success": True, "topic": topic, "playbook": TOPICS[topic],
                "source": "self-written, v241 runtime-evidenced"}
    return {"success": False, "error": "unknown topic", "available": sorted(TOPICS)}

if __name__ == "__main__":
    print(json.dumps(verify_coverage(), ensure_ascii=False, indent=1))
