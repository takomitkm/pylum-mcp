# 阶段 1（修订版）：lumerical-lab 100 工具清单与去留决策

> **修订说明**：初版按模块名整块砍，复核发现 v261 模块内有 v241 可用的纯知识/系统查询工具（如 `lumerical_opt_list_methods`、`lumerical_mpi_get_config`）。
> 修订为**逐工具按 body 实际依赖**判断，只有硬依赖 v261 运行时才砍。——这就是「不丢失有价值东西」的落实。

| # | 工具 | 模块 | 决策 | 理由 |
|---|---|---|---|---|
| 1 | `lumerical_ai_chat` | `ai.py` | **CUT-v261** | body 硬依赖 v261-only 运行时（AALI/CML/MPI/lumopt 子类） |
| 2 | `lumerical_ai_search` | `ai.py` | **CUT-v261** | body 硬依赖 v261-only 运行时（AALI/CML/MPI/lumopt 子类） |
| 3 | `lumerical_ai_setup_simulation` | `ai.py` | **CUT-v261** | body 硬依赖 v261-only 运行时（AALI/CML/MPI/lumopt 子类） |
| 4 | `lumerical_ai_status` | `ai.py` | **KEEP-rewrite** | 环境探测（AALI 是否安装），v241 上返回 installed=false 仍是有效信息 |
| 5 | `lumerical_ai_suggest_material` | `ai.py` | **CUT-v261** | body 硬依赖 v261-only 运行时（AALI/CML/MPI/lumopt 子类） |
| 6 | `lumerical_cml_build` | `cml_compiler.py` | **CUT-v261** | body 硬依赖 v261-only 运行时（AALI/CML/MPI/lumopt 子类） |
| 7 | `lumerical_cml_compile_element` | `cml_compiler.py` | **CUT-v261** | body 硬依赖 v261-only 运行时（AALI/CML/MPI/lumopt 子类） |
| 8 | `lumerical_cml_deploy` | `cml_compiler.py` | **CUT-v261** | body 硬依赖 v261-only 运行时（AALI/CML/MPI/lumopt 子类） |
| 9 | `lumerical_cml_list_models` | `cml_compiler.py` | **CUT-v261** | body 硬依赖 v261-only 运行时（AALI/CML/MPI/lumopt 子类） |
| 10 | `lumerical_cml_status` | `cml_compiler.py` | **KEEP-rewrite** | 环境探测，v241 上返回 available=false 仍是有效信息 |
| 11 | `lumerical_cml_validate` | `cml_compiler.py` | **CUT-v261** | body 硬依赖 v261-only 运行时（AALI/CML/MPI/lumopt 子类） |
| 12 | `lumerical_get_categories` | `docs.py` | **KEEP-migrate** | 文档查询：依赖 docs.json，改运行时读 |
| 13 | `lumerical_get_command_help` | `docs.py` | **KEEP-migrate** | 文档查询：依赖 docs.json，改运行时读 |
| 14 | `lumerical_get_script_help` | `docs.py` | **KEEP-migrate** | 文档查询：依赖 docs.json，改运行时读 |
| 15 | `lumerical_list_commands` | `docs.py` | **KEEP-migrate** | 文档查询：依赖 docs.json，改运行时读 |
| 16 | `lumerical_list_examples` | `docs.py` | **KEEP-migrate** | 文档查询：依赖 docs.json，改运行时读 |
| 17 | `lumerical_search_commands` | `docs.py` | **KEEP-migrate** | 文档查询：依赖 docs.json，改运行时读 |
| 18 | `lumerical_detect` | `environment.py` | **CUT-license** | 来自无 license 的 leisymqaz；探测/启动 GUI 官方 server 也有 |
| 19 | `lumerical_gui_jobs` | `environment.py` | **CUT-license** | 来自无 license 的 leisymqaz；探测/启动 GUI 官方 server 也有 |
| 20 | `lumerical_launch_gui` | `environment.py` | **CUT-license** | 来自无 license 的 leisymqaz；探测/启动 GUI 官方 server 也有 |
| 21 | `lumerical_add` | `geometry.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 22 | `lumerical_copy` | `geometry.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 23 | `lumerical_delete` | `geometry.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 24 | `lumerical_get` | `geometry.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 25 | `lumerical_groupscope` | `geometry.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 26 | `lumerical_move` | `geometry.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 27 | `lumerical_rotate` | `geometry.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 28 | `lumerical_select` | `geometry.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 29 | `lumerical_select_all` | `geometry.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 30 | `lumerical_set` | `geometry.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 31 | `lumerical_get_guidance` | `guidance.py` | **KEEP-rewrite** | 领域指导：官方 Apache 内容，自己重写 |
| 32 | `lumerical_interconnect_add_element` | `interconnect.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 33 | `lumerical_interconnect_add_sweep` | `interconnect.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 34 | `lumerical_interconnect_cleanup` | `interconnect.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 35 | `lumerical_interconnect_connect` | `interconnect.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 36 | `lumerical_interconnect_get_sweep_data` | `interconnect.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 37 | `lumerical_interconnect_run_script` | `interconnect.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 38 | `lumerical_opt_check_setup` | `inverse_design.py` | **KEEP-rewrite** | 只读校验已存配置，不调用 v261 |
| 39 | `lumerical_opt_list_methods` | `inverse_design.py` | **KEEP-rewrite** | 纯知识字典（lumopt 方法清单），无 v261 运行时依赖 |
| 40 | `lumerical_opt_set_fabrication` | `inverse_design.py` | **KEEP-rewrite** | 未发现 v261 硬依赖，保留重写 |
| 41 | `lumerical_opt_setup` | `inverse_design.py` | **KEEP-rewrite** | 未发现 v261 硬依赖，保留重写 |
| 42 | `lumerical_add_material` | `material.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 43 | `lumerical_get_index` | `material.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 44 | `lumerical_get_material` | `material.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 45 | `lumerical_get_transmission` | `material.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 46 | `lumerical_import_nk` | `material.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 47 | `lumerical_set_material` | `material.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 48 | `lumerical_mpi_get_config` | `mpi.py` | **KEEP-rewrite** | os.cpu_count + 路径探测，无 v261 依赖 |
| 49 | `lumerical_mpi_run_batch` | `mpi.py` | **KEEP-rewrite** | 未发现 v261 硬依赖，保留重写 |
| 50 | `lumerical_mpi_run_sweep` | `mpi.py` | **KEEP-rewrite** | 未发现 v261 硬依赖，保留重写 |
| 51 | `lumerical_set_processes` | `mpi.py` | **KEEP-rewrite** | 未发现 v261 硬依赖，保留重写 |
| 52 | `lumerical_set_threads` | `mpi.py` | **KEEP-rewrite** | 未发现 v261 硬依赖，保留重写 |
| 53 | `lumerical_add_optimization` | `optimization.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 54 | `lumerical_add_sweep` | `optimization.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 55 | `lumerical_get_sweep_result` | `optimization.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 56 | `lumerical_run_optimization` | `optimization.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 57 | `lumerical_run_parallel` | `optimization.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 58 | `lumerical_run_sweep` | `optimization.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 59 | `lumerical_export_data` | `results.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 60 | `lumerical_farfield` | `results.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 61 | `lumerical_get_convergence` | `results.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 62 | `lumerical_get_data` | `results.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 63 | `lumerical_get_field` | `results.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 64 | `lumerical_get_field_components` | `results.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 65 | `lumerical_get_result` | `results.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 66 | `lumerical_get_s_parameters` | `results.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 67 | `lumerical_transmission` | `results.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 68 | `lumerical_call` | `script.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 69 | `lumerical_eval` | `script.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 70 | `lumerical_get_var` | `script.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 71 | `lumerical_set_var` | `script.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 72 | `lumerical_close` | `session.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 73 | `lumerical_close_all` | `session.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 74 | `lumerical_list_sessions` | `session.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 75 | `lumerical_open` | `session.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 76 | `lumerical_cd` | `simulation.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 77 | `lumerical_get_resource` | `simulation.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 78 | `lumerical_get_status` | `simulation.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 79 | `lumerical_load` | `simulation.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 80 | `lumerical_mesh_order` | `simulation.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 81 | `lumerical_reset` | `simulation.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 82 | `lumerical_run` | `simulation.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 83 | `lumerical_run_script_file` | `simulation.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 84 | `lumerical_save` | `simulation.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 85 | `lumerical_set_resource` | `simulation.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 86 | `lumerical_stop` | `simulation.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 87 | `lumerical_switch_to_layout` | `simulation.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 88 | `lumerical_add_boundary` | `solver.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 89 | `lumerical_add_conformal_mesh` | `solver.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 90 | `lumerical_add_mesh` | `solver.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 91 | `lumerical_add_solver` | `solver.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 92 | `lumerical_set_analysis` | `solver.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 93 | `lumerical_set_mesh_order` | `solver.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 94 | `lumerical_use_gpu` | `solver.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 95 | `lumerical_add_monitor` | `source_monitor.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 96 | `lumerical_add_source` | `source_monitor.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 97 | `lumerical_set_global_monitor` | `source_monitor.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 98 | `lumerical_set_global_source` | `source_monitor.py` | **KEEP-migrate** | v241 真实建模/仿真能力，pylum_eval 原生命令等价覆盖 |
| 99 | `lumerical_doc_lookup` | `verify.py` | **KEEP-migrate** | guard-rail + doc_lookup：本项目新增/自写，能力必保 |
| 100 | `verify_and_optimize` | `verify.py` | **KEEP-migrate** | guard-rail + doc_lookup：本项目新增/自写，能力必保 |

## No-loss 检查（阶段 1 修订版）

- lab 工具总数：**100**
- 决策覆盖：**100 / 100**，未决定 **0**
- KEEP-migrate：**76**；KEEP-rewrite：**12**；合计要保留 **88**
- CUT-v261：**9**（body 硬依赖 v261）；CUT-license：**3**（无 license 民间库，官方替代）
- **从初版 CUT 救回的工具（11）**：`lumerical_ai_status`, `lumerical_cml_status`, `lumerical_opt_check_setup`, `lumerical_opt_list_methods`, `lumerical_opt_set_fabrication`, `lumerical_opt_setup`, `lumerical_mpi_get_config`, `lumerical_mpi_run_batch`, `lumerical_mpi_run_sweep`, `lumerical_set_processes`, `lumerical_set_threads`
- 结论：**每个工具都有去向；v241 可用的价值未丢失**
