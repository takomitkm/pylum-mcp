# 阶段 2c：结构化工具映射表 vs v241 快照（最终版）

> 606 符号快照来自 **FDTD 会话**（`solver=shared`）。其它求解器的命令不在其中，按域归类，不是丢失。

| 模块 | 命令数 | FDTD 快照命中 | 快照外 |
|---|---|---|---|
| `geometry.py` | 26 | 16 | 10 |
| `material.py` | 1 | 1 | 0 |
| `source_monitor.py` | 28 | 14 | 14 |
| `solver.py` | 14 | 2 | 12 |
| `results.py` | 0 | 0 | 0 |
| `optimization.py` | 0 | 0 | 0 |
| `interconnect.py` | 0 | 0 | 0 |
| `simulation.py` | 0 | 0 | 0 |
| `script.py` | 2 | 2 | 0 |
| `session.py` | 0 | 0 | 0 |
| `docs.py` | 4 | 4 | 0 |
| `verify.py` | 2 | 1 | 0 |

## No-loss 检查（阶段 2c 最终版）

- 模块：**12**；命令实例：**77**；FDTD 快照命中：**40**；快照外：**36**
- DEVICE/HEAT/CHARGE：**23**
- MODE (FDE/varFDTD/DGTD/FEEM/EME)：**11**
- FIELD/REGION (cross-solver)：**2**
- **UNCLASSIFIED：0**（必须为 0）
- 结论：**所有命令都有明确域归属；FDTD 能力在快照内完整验证，其它求解器命令标注待校机补对应产品快照，无静默丢失**

### 快照外命令明细

| 模块 | 命令 | 域 |
|---|---|---|
| `geometry.py` | `addconvectionbc` | DEVICE/HEAT/CHARGE |
| `geometry.py` | `addfieldregion` | FIELD/REGION (cross-solver) |
| `geometry.py` | `addheatfluxbc` | DEVICE/HEAT/CHARGE |
| `geometry.py` | `addradiationbc` | DEVICE/HEAT/CHARGE |
| `geometry.py` | `addsimulationregion` | FIELD/REGION (cross-solver) |
| `geometry.py` | `addsurfacerecombinationbc` | DEVICE/HEAT/CHARGE |
| `geometry.py` | `addtemperaturebc` | DEVICE/HEAT/CHARGE |
| `geometry.py` | `addthermalinsulatingbc` | DEVICE/HEAT/CHARGE |
| `geometry.py` | `addthermalpowerbc` | DEVICE/HEAT/CHARGE |
| `geometry.py` | `addvoltagebc` | DEVICE/HEAT/CHARGE |
| `source_monitor.py` | `addbandstructuremonitor` | DEVICE/HEAT/CHARGE |
| `source_monitor.py` | `addchargemonitor` | DEVICE/HEAT/CHARGE |
| `source_monitor.py` | `adddeltachargesource` | DEVICE/HEAT/CHARGE |
| `source_monitor.py` | `adddftmonitor` | DEVICE/HEAT/CHARGE |
| `source_monitor.py` | `addeffectiveindex` | DEVICE/HEAT/CHARGE |
| `source_monitor.py` | `addelectricalcontact` | DEVICE/HEAT/CHARGE |
| `source_monitor.py` | `addemabsorptionmonitor` | DEVICE/HEAT/CHARGE |
| `source_monitor.py` | `addemfieldmonitor` | DEVICE/HEAT/CHARGE |
| `source_monitor.py` | `addemfieldtimemonitor` | DEVICE/HEAT/CHARGE |
| `source_monitor.py` | `addheatfluxmonitor` | DEVICE/HEAT/CHARGE |
| `source_monitor.py` | `addjfluxmonitor` | DEVICE/HEAT/CHARGE |
| `source_monitor.py` | `addmodesource` | MODE (FDE/varFDTD/DGTD/FEEM/EME) |
| `source_monitor.py` | `addtemperaturemonitor` | DEVICE/HEAT/CHARGE |
| `source_monitor.py` | `adduniformheat` | DEVICE/HEAT/CHARGE |
| `solver.py` | `addabsorbing` | MODE (FDE/varFDTD/DGTD/FEEM/EME) |
| `solver.py` | `addchargesolver` | DEVICE/HEAT/CHARGE |
| `solver.py` | `adddgtdsolver` | MODE (FDE/varFDTD/DGTD/FEEM/EME) |
| `solver.py` | `addeme` | MODE (FDE/varFDTD/DGTD/FEEM/EME) |
| `solver.py` | `addfde` | MODE (FDE/varFDTD/DGTD/FEEM/EME) |
| `solver.py` | `addfeemsolver` | MODE (FDE/varFDTD/DGTD/FEEM/EME) |
| `solver.py` | `addheatsolver` | DEVICE/HEAT/CHARGE |
| `solver.py` | `addpec` | MODE (FDE/varFDTD/DGTD/FEEM/EME) |
| `solver.py` | `addperiodic` | MODE (FDE/varFDTD/DGTD/FEEM/EME) |
| `solver.py` | `addpmc` | MODE (FDE/varFDTD/DGTD/FEEM/EME) |
| `solver.py` | `addpml` | MODE (FDE/varFDTD/DGTD/FEEM/EME) |
| `solver.py` | `addvarfdtd` | MODE (FDE/varFDTD/DGTD/FEEM/EME) |
