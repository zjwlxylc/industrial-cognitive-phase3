# 客户原型使用说明书

适用对象：客户现场演示、售前交流、阶段成果汇报。

适用版本：Phase 2 delivery baseline + Phase 3 governance/readiness closeout，当前独立项目为 `industrial-cognitive-phase3`。

## 1. 一句话说明

本原型展示的是一个工业异常复核工作台：系统读取冻结的示例数据，展示异常趋势、报告、证据、候选复核材料、工程师反馈、案例沉淀和相似案例，帮助客户理解“AI 辅助工程师复核”的闭环。

本原型不是生产控制系统，不连接真实 CNC/PLC/SCADA，不自动停机，不自动修改加工参数。

## 2. 演示前准备

### 2.1 确认工作目录

打开 PowerShell，进入项目目录：

```powershell
cd "D:\crewAI\industrial-cognitive-phase3"
```

### 2.2 可选：重置演示状态

如果希望每次演示从干净状态开始，执行：

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts\reset_runtime_state.py --yes --backup
```

预期效果：

- 历史复核状态会被重置。
- frozen fixture（冻结示例数据）不会被修改。
- 适合客户演示前恢复到统一起点。

### 2.3 启动原型

执行：

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' run_mvp.py
```

看到服务启动后，在浏览器打开：

```text
http://127.0.0.1:8076
```

预期效果：

- 页面标题为 `Industrial Cognitive MVP`。
- 左侧显示 `Anomaly Events`。
- 中间显示长时序曲线区域。
- 右侧显示 `Report`、`Evidence`、`Agent`、`Candidate`、`Feedback`、`Cases`、`Timeline` 标签页。

## 3. 推荐客户演示流程

### 3.1 展示异常事件列表

操作：

1. 查看左侧 `Anomaly Events`。
2. 点击第一条异常事件。

预期效果：

- 中间长时序图切换到该事件。
- 页面显示当前异常窗口。
- 右侧详情区切换到该事件的报告和证据。

客户讲解：

```text
这里展示的是已经采集并冻结的工业异常样例。客户可以把它理解为一次主轴振动、温度、电流、负载等信号共同出现异常后的复核入口。
```

### 3.2 展示长时序曲线

操作：

1. 点击 `Full range` 查看完整时间范围。
2. 点击 `Focus window` 聚焦异常窗口。
3. 勾选或取消 `Vibration`、`Temperature`、`Current`、`Load`。

预期效果：

- 曲线范围会切换。
- 被取消的指标从图上隐藏。
- 被勾选的指标重新显示。

客户讲解：

```text
工程师可以先看全局趋势，再聚焦异常发生窗口。多指标一起看，可以帮助判断异常是否只来自单一传感器，还是多个信号共同变化。
```

### 3.3 展示报告、证据和 Agent 分析

操作：

1. 打开 `Report`。
2. 打开 `Evidence`。
3. 打开 `Agent`。

预期效果：

- `Report` 显示报告摘要、风险、人工检查建议、可能原因和推荐动作。
- `Evidence` 显示证据 ID、来源、摘要和相关性。
- `Agent` 显示候选发现、置信度、引用证据和建议下一步。

客户讲解：

```text
系统不是只给一个结论，而是把结论、证据和建议拆开给工程师复核。工程师可以看到为什么这样判断，也可以继续追问缺少哪些证据。
```

边界说明：

```text
Agent 内容是复核辅助材料，不是最终安全审查，也不是设备控制指令。
```

### 3.4 展示人工复核状态

操作：

1. 点击 `Mark viewed`。
2. 根据演示需要点击 `Confirm` 或 `Reject`。

预期效果：

- 左侧事件状态会变化。
- `Timeline` 中会新增复核状态记录。

客户讲解：

```text
复核状态由工程师显式操作。系统不会自动替工程师确认，也不会自动触发停机或参数调整。
```

### 3.5 填写工程师反馈

操作：

1. 打开 `Feedback`。
2. 在 `Feedback classification` 中选择 `Confirmed`。
3. 在 `AI assessment correct?` 中选择 `Correct`。
4. 在 `Actual cause` 中输入：

```text
Tool wear confirmed by inspection
```

5. 在 `Final action` 中输入：

```text
Replace tool and inspect holder
```

6. 勾选 `Production-impacting action was manually confirmed by an engineer`。
7. 勾选 `Candidate for future case-base learning`。
8. 在 `Engineer notes` 中输入：

```text
Surface finish recovered after replacement. Keep this case as future reference.
```

9. 点击 `Save feedback`。

预期效果：

- 页面显示保存成功状态。
- `Feedback History` 出现刚才填写的记录。
- `Timeline` 中出现 `feedback_submitted`。

客户讲解：

```text
这里体现的是人机协同闭环：系统给出候选判断，工程师记录真实原因和最终动作，后续可以沉淀为可复用案例。
```

### 3.6 生成候选复核材料

操作：

1. 打开 `Candidate`。
2. 点击 `Generate candidate`。
3. 查看候选材料中的 summary、evidence refs、missing information、safety notes。
4. 点击 `Download Markdown` 下载候选材料。
5. 选择 `Mark reviewed` 或 `Reject draft`。

预期效果：

- 页面生成一份候选复核草稿。
- 草稿中会显示引用证据、缺失信息和安全提醒。
- 下载的 Markdown 可作为会议讨论或工程师复核材料。
- `Timeline` 会记录候选材料生成和复核动作。

客户讲解：

```text
候选材料不是自动决策，而是帮助工程师更快整理复核意见。它可以减少重复写报告的时间，但最终判断仍由工程师负责。
```

边界说明：

```text
默认演示不调用真实 provider，不访问真实模型网络，不保存原始 prompt 或原始 response。
```

### 3.7 展示 provider readiness 和审计记录

操作：

1. 仍在 `Candidate` 标签页中，查看 `Provider readiness`。
2. 查看 `Provider audit`。
3. 使用 provider audit 过滤条件查看不同状态或来源。
4. 点击 `Download audit Markdown`。

预期效果：

- 客户可以看到 provider 是否可用、是否启用 live mode、是否具备 secret、base URL、model 等条件。
- 审计记录显示 provider 状态、错误码、触发来源和指纹类信息。
- 导出的审计 Markdown 不包含 API key、Authorization header、原始 prompt 或原始 response。

客户讲解：

```text
Phase 3 的重点之一是治理可见性。即使只是原型，也要能说明一次候选材料从哪里来、有没有走 provider、失败后如何回退、留下了哪些审计证据。
```

### 3.8 创建和保存案例

操作：

1. 点击 `Create case draft`。
2. 打开 `Cases`。
3. 在 `Case base` 中找到新案例。
4. 修改标题、确认原因、最终动作和适用说明。
5. 将 `case_status` 改为 `active`。
6. 点击 `Save case`。

建议填写：

```text
title: Confirmed spindle vibration case
confirmed_cause: Tool wear
final_action: Replace tool and inspect holder
applicability_notes: Applies to CNC spindle vibration with load increase.
case_status: active
```

预期效果：

- 案例草稿被保存。
- 后续其他事件可以在 `Similar cases` 中看到相似案例。

客户讲解：

```text
这里展示的是经验沉淀。工程师确认过的异常可以变成案例库条目，后续遇到相似异常时，系统可以提示历史处置经验。
```

### 3.9 展示相似案例

操作：

1. 切换到另一条异常事件。
2. 打开 `Cases`。
3. 查看 `Similar cases`。

预期效果：

- 页面显示相似案例、分数和匹配原因。
- 匹配逻辑是确定性的，不依赖 LLM、embedding、vector database 或 reranking。

客户讲解：

```text
相似案例检索使用明确规则，便于解释和审计。客户能看到为什么这个历史案例被推荐出来。
```

### 3.10 展示 Timeline

操作：

1. 打开 `Timeline`。
2. 观察事件导入、查看、确认、反馈、候选材料、案例等记录。

预期效果：

- Timeline 记录当前事件的完整复核轨迹。

客户讲解：

```text
Timeline 用来回答“谁在什么时候做了什么”。这对于工程复盘、质量追踪和后续治理都很重要。
```

### 3.11 展示 Phase 3 治理成果

可向客户展示这些文档：

```text
docs/phase3_6_release_evidence_closeout.md
docs/phase3_6_release_evidence_snapshot.json
docs/phase3_7_deferred_decisions_register.md
docs/phase3_8_final_handoff_and_workspace_naming_cleanup.md
docs/phase3_9_workspace_naming_cleanup.md
```

客户讲解：

```text
Phase 3 的价值是把原型从“能跑”推进到“有边界、有证据、有治理记录、有后续审批入口”。它不是生产上线证明，但它让下一阶段的安全评审和客户决策更清楚。
```

## 4. 客户容易问的问题

### 4.1 这个系统能直接接真实设备吗？

不能。当前原型不接真实 CNC/PLC/SCADA，不接 OPC-UA/MQTT，不接 MES/ERP/CMMS。

### 4.2 系统会自动停机或自动改参数吗？

不会。系统只提供工程师复核材料，不执行生产控制动作。

### 4.3 Agent 或 LLM 会做最终安全判断吗？

不会。Agent 或 LLM 输出只作为候选复核材料，不参与确定性异常检测，也不参与最终安全审查。

### 4.4 Phase 3 的 release evidence 是上线批准吗？

不是。release evidence 是发布证据和治理记录，不是 provider expansion approval，也不是 production safety proof。

### 4.5 客户演示时应该开启真实 provider 吗？

默认不建议。客户原型展示应使用本地 deterministic/fallback 或 fake provider 路径。真实 provider 只允许在单独审批、单独配置 secret、单独人工触发 manual smoke 的场景下演示。

## 5. 演示结束后的关闭方式

在运行 `run_mvp.py` 的 PowerShell 窗口中按：

```text
Ctrl+C
```

预期效果：

- 本地服务停止。
- 浏览器刷新后无法继续访问 `http://127.0.0.1:8076`。

## 6. 故障排查

### 6.1 浏览器打不开页面

检查：

- PowerShell 中服务是否仍在运行。
- 浏览器地址是否为 `http://127.0.0.1:8076`。
- 8076 端口是否被其他程序占用。

### 6.2 页面没有看到预期状态

先重置演示状态：

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts\reset_runtime_state.py --yes --backup
```

再重新启动：

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' run_mvp.py
```

### 6.3 候选材料生成失败

客户演示时优先使用默认 deterministic/fallback 路径。不要在客户现场临时写入 API key，也不要把 secret 放进仓库。

### 6.4 中文路径显示乱码

这是终端编码显示问题，不代表项目路径或文件内容损坏。优先复制本文档中的完整命令执行。

## 7. 演示口径红线

可以说：

```text
这是受控原型。
这是工程师复核辅助系统。
Phase 3 已完成治理证据、门禁检查和延期决策登记。
当前原型展示人机协同复核闭环。
```

不要说：

```text
已经生产上线。
已经连接真实 CNC/PLC/SCADA。
已经可以自动停机。
已经可以自动修改加工参数。
Phase 3 evidence 等于上线批准。
```
