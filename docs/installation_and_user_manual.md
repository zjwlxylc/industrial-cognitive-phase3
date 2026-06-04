# 工业认知增强 MVP 安装使用说明书

版本状态：截至 round11  
适用工程：`industrial-cognitive-mvp/`  
运行方式：本地单机 FastAPI + SQLite + 静态前端  

---

## 1. 项目定位

`industrial-cognitive-mvp` 是一个面向工程师的工业异常复核工作台 MVP。它从 `industrial-cognitive-poc` 中拆分出来，独立运行，用于展示和复核已经冻结的 CNC 主轴异常诊断 fixture。

本 MVP 的核心价值是验证以下闭环：

```text
异常事件查看
-> 报告 / 证据 / Agent finding 复核
-> 工程师状态流转和反馈
-> 人工沉淀案例
-> 确定性相似案例检索
-> 复核纠正和案例维护
```

它不是生产控制系统，不连接真实设备，不自动执行任何生产动作。

---

## 2. 安全边界

使用和演示本 MVP 时，必须明确以下边界：

```text
不接真实 CNC/PLC/SCADA。
不做自动停机。
不自动修改加工参数。
不接 OPC-UA/MQTT。
不接 MES/ERP/CMMS。
不引入复杂工单系统。
不引入复杂权限系统。
暂不引入 LangGraph。
LLM 不参与确定性异常检测或最终安全审查。
相似案例检索不使用 embeddings、向量库或 LLM rerank。
```

页面和 API 中展示的建议、报告、案例和相似案例都只用于工程师复核支持，不构成控制指令。

---

## 3. 目录结构说明

核心目录：

```text
industrial-cognitive-mvp/
├─ backend/
│  └─ app/
│     ├─ api/          # FastAPI route
│     ├─ adapters/     # fixture 和 SQLite 适配
│     ├─ schemas/      # Pydantic DTO
│     ├─ services/     # 业务服务层
│     └─ static/       # 静态前端
├─ data/               # SQLite runtime DB 默认目录
├─ docs/               # 文档、计划、验收和交接说明
├─ fixtures/           # frozen fixture，只读运行输入
├─ scripts/            # 工具脚本
├─ tests/              # pytest 测试
├─ run_mvp.py          # 本地启动入口
└─ README.md
```

关键文件：

```text
run_mvp.py
backend/app/main.py
backend/app/static/index.html
backend/app/static/app.js
backend/app/static/styles.css
backend/app/services/review_state_service.py
backend/app/adapters/sqlite_review_store.py
scripts/reset_runtime_state.py
docs/api_contract.md
docs/mvp_demo_script.md
docs/mvp_acceptance_checklist.md
```

---

## 4. 环境要求

推荐使用 Codex runtime 中已存在的 Python：

```text
C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe
```

需要的 Python 依赖：

```text
fastapi
uvicorn
pydantic
pytest
```

前端静态语法检查需要：

```text
node
```

当前项目没有复杂前端构建步骤，不需要 `npm install`。

---

## 5. 安装步骤

### 5.1 进入项目目录

```powershell
cd "D:\crewAI\Multi-Agent 工业认知增强系统项目\industrial-cognitive-mvp"
```

### 5.2 使用 Codex runtime Python

如果使用已有 runtime Python，通常不需要额外安装依赖：

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
```

如果测试能运行，说明依赖基本可用。

### 5.3 使用系统 Python

如果使用系统 Python，先安装依赖：

```powershell
python -m pip install fastapi uvicorn pydantic pytest
```

然后验证：

```powershell
python -m pytest -q
```

---

## 6. 启动方式

### 6.1 默认启动

```powershell
cd "D:\crewAI\Multi-Agent 工业认知增强系统项目\industrial-cognitive-mvp"
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' run_mvp.py
```

默认访问地址：

```text
http://127.0.0.1:8076
```

### 6.2 端口被占用时启动

如果 `8076` 被占用，可以手动指定临时端口，例如 `8077`：

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8077
```

访问：

```text
http://127.0.0.1:8077
```

---

## 7. 运行数据和重置

### 7.1 Frozen fixture

当前 fixture 位于：

```text
fixtures/current_snapshot/
```

fixture 是只读输入，包含：

```text
events
reports
evidence-related report content
llm trace
timeseries csv
feedback fixture snapshot
```

运行时不应修改 `fixtures/current_snapshot/`。

### 7.2 SQLite runtime DB

工程师复核状态、反馈、时间线和案例库默认存储在：

```text
data/review_state.db
```

可通过环境变量指定临时 DB：

```powershell
$env:INDUSTRIAL_MVP_REVIEW_DB="D:\crewAI\Multi-Agent 工业认知增强系统项目\industrial-cognitive-mvp\data\demo_tmp.db"
```

然后再启动服务。

### 7.3 重置 runtime state

演示前建议重置运行态：

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts\reset_runtime_state.py --yes --backup
```

该工具只删除：

```text
data/review_state.db
data/review_state.db-wal
data/review_state.db-shm
```

如果传入 `--backup`，会先备份再删除。

指定 DB 路径重置：

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts\reset_runtime_state.py --db-path "data\demo_tmp.db" --yes --backup
```

---

## 8. 页面使用说明

打开页面后，整体布局分为三块：

```text
左侧：异常事件列表
中间：长时序曲线和异常窗口
右侧：报告、证据、Agent、反馈、案例、时间线
```

### 8.1 事件列表

左侧 `Anomaly Events` 显示 frozen fixture 中的异常事件。

可通过 `Review state` 过滤：

```text
All
Unreviewed
Viewed
Needs evidence
Confirmed
Rejected
Archived
```

点击任意事件后，中间曲线和右侧详情会切换到该事件。

### 8.2 长时序曲线

中间区域展示长时序传感器数据。

支持查看：

```text
Vibration
Temperature
Current
Load
```

按钮：

```text
Full range    查看完整时间范围
Focus window  聚焦当前异常窗口
```

### 8.3 Report

`Report` tab 展示工程师报告摘要，包括：

```text
Report summary
Risk
Human check
Report ID
Key observations
Possible causes
Recommended actions
Safety review
```

报告文件支持下载：

```text
Markdown
JSON
```

### 8.4 Evidence

`Evidence` tab 展示当前事件的证据链。

每条证据包含：

```text
evidence_id
title
content_summary
source_type
relevance_score
source_path
```

### 8.5 Agent

`Agent` tab 展示 Agent finding。

内容包括：

```text
agent_name
finding_type
confidence
summary
evidence_ids
recommended_next_steps
```

Agent 中的 evidence id 可以联动到 Evidence tab 中对应证据。

### 8.6 Feedback

`Feedback` tab 用于提交工程师反馈。

可填写：

```text
Feedback classification
AI assessment correct?
Actual cause
Final action
Human confirmation
Candidate for future case-base learning
Engineer notes
```

点击 `Save feedback` 后，反馈写入 SQLite runtime DB，并追加 timeline 记录。

注意：

```text
提交 feedback 不会自动改变 review state。
状态变化必须通过 review action 按钮显式执行。
```

### 8.7 Review actions

页面右侧上方提供复核状态操作按钮。

当前支持：

```text
Mark viewed
Need evidence
Confirm
Reject
Archive
Reopen
Create case draft
```

状态流转规则：

```text
unreviewed -> viewed
viewed -> needs_more_evidence
viewed -> confirmed
viewed -> rejected
needs_more_evidence -> viewed
needs_more_evidence -> confirmed
needs_more_evidence -> rejected
confirmed -> archived
confirmed -> viewed      # reopen_review
rejected -> archived
rejected -> viewed       # reopen_review
archived -> viewed       # reopen_review
```

`Reopen` 是人工纠正操作，只允许从 `confirmed`、`rejected`、`archived` 回到 `viewed`。

### 8.8 Cases

`Cases` tab 分为两部分：

```text
Similar cases
Case base
```

#### Similar cases

展示当前事件的确定性相似案例。

字段包括：

```text
score
source_event_id
case_status
anomaly_type
match_reasons
confirmed_cause
final_action
```

相似案例只读，不能在该区域编辑。

评分规则：

```text
+50 same anomaly_type
+20 same component_id
+10 same machine_id
+10 active case_status
```

默认排除同源案例，即不会把当前事件生成的 case 作为自己的相似案例返回。

#### Case base

展示已创建的案例草稿或案例条目。

可编辑字段：

```text
title
case_status
confirmed_cause
final_action
applicability_notes
```

`case_status` 可选：

```text
draft
active
archived
```

点击 `Save case` 后写入 SQLite。

### 8.9 Timeline

`Timeline` tab 展示当前事件的复核历史。

可能出现的事件类型包括：

```text
event_imported
event_viewed
status_changed
feedback_submitted
human_confirmed
review_reopened
archived
```

---

## 9. 推荐演示流程

### 9.1 清理运行态

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts\reset_runtime_state.py --yes --backup
```

### 9.2 启动服务

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' run_mvp.py
```

### 9.3 演示事件复核

1. 选择第一个事件。
2. 展示长时序曲线和异常窗口。
3. 查看 `Report`、`Evidence`、`Agent`。
4. 点击 `Mark viewed`。
5. 点击 `Confirm`。
6. 在 `Feedback` 中填写实际原因和处理动作。
7. 点击 `Save feedback`。

### 9.4 演示案例沉淀

1. 点击 `Create case draft`。
2. 打开 `Cases` tab。
3. 在 `Case base` 中查看案例。
4. 修改 case title、cause、action、applicability notes。
5. 将 case_status 改为 `active`。
6. 点击 `Save case`。

### 9.5 演示相似案例

1. 切换到另一个事件。
2. 打开 `Cases` tab。
3. 查看 `Similar cases`。
4. 解释 score 和 match_reasons。

### 9.6 演示 reopen

1. 回到已确认或已归档事件。
2. 点击 `Reopen`。
3. 打开 `Timeline`。
4. 展示 `Review reopened` 记录。

---

## 10. API 使用说明

Base URL：

```text
http://127.0.0.1:8076
```

### 10.1 Health

```text
GET /health
```

### 10.2 Events

```text
GET /api/events
GET /api/events/{event_id}
```

### 10.3 Reports

```text
GET /api/events/{event_id}/report
GET /api/events/{event_id}/report-file/md
GET /api/events/{event_id}/report-file/json
```

### 10.4 Evidence and Agent Findings

```text
GET /api/events/{event_id}/evidence
GET /api/events/{event_id}/agent-findings
```

### 10.5 Feedback

```text
GET  /api/feedback?event_id={event_id}
POST /api/feedback
```

示例 payload：

```json
{
  "event_id": "EVT-20260529-LONG-SPINDLE-TIMESERIES-001",
  "report_id": "RPT-20260529-LONG-SPINDLE-TIMESERIES-001",
  "review_status": "confirmed",
  "is_ai_assessment_correct": true,
  "actual_cause": "Tool wear confirmed by inspection",
  "final_action": "Replace tool and inspect holder",
  "should_add_to_case_base": true,
  "engineer_notes": "Surface finish recovered after replacement",
  "human_confirmation": true
}
```

### 10.6 Review State

```text
GET  /api/review-state
GET  /api/review-state?status=confirmed
GET  /api/review-state/{event_id}
POST /api/events/{event_id}/review-actions
GET  /api/events/{event_id}/timeline
```

示例 action：

```json
{
  "action": "confirm_assessment",
  "target_status": "confirmed",
  "summary": "Engineer confirmed the assessment"
}
```

reopen 示例：

```json
{
  "action": "reopen_review",
  "target_status": "viewed",
  "summary": "Engineer reopened the review"
}
```

### 10.7 Case Base

```text
GET  /api/cases
GET  /api/cases/{case_id}
POST /api/events/{event_id}/case-draft
PATCH /api/cases/{case_id}
```

更新案例示例：

```json
{
  "title": "Confirmed spindle vibration case",
  "confirmed_cause": "Tool wear",
  "final_action": "Replace tool",
  "applicability_notes": "Applies to CNC-01 spindle roughing scenario",
  "case_status": "active"
}
```

### 10.8 Similar Cases

```text
GET /api/events/{event_id}/similar-cases
```

返回确定性相似案例列表，包含：

```text
case_id
source_event_id
title
anomaly_type
machine_id
component_id
case_status
score
match_reasons
confirmed_cause
final_action
updated_at
```

---

## 11. 验证和验收

### 11.1 自动化测试

```powershell
cd "D:\crewAI\Multi-Agent 工业认知增强系统项目\industrial-cognitive-mvp"
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
```

截至 round11，当前基线为：

```text
16 passed
```

### 11.2 前端静态语法检查

```powershell
node --check backend\app\static\app.js
```

预期：命令成功，无语法错误输出。

### 11.3 Fixture 非写入检查

演示或 API 验证前后执行：

```powershell
Get-FileHash fixtures\current_snapshot\feedback\interactive_feedback_records.json
```

预期：hash 不变。

### 11.4 浏览器验证

打开：

```text
http://127.0.0.1:8076
```

检查：

```text
事件列表能加载。
时序图能显示。
Report / Evidence / Agent / Feedback / Cases / Timeline tab 能切换。
Review action 可用。
Feedback 可保存。
Case draft 可创建。
Case base 可编辑。
Similar cases 只读展示。
Reopen 只在合法状态下可用。
```

如果浏览器自动化出现 CDP click 或 screenshot timeout，不要直接判定业务失败。可使用 API 验证补足端到端路径，并在交付说明中记录浏览器自动化限制。

---

## 12. 常见问题

### 12.1 端口 8076 被占用怎么办？

使用临时端口：

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8077
```

### 12.2 如何恢复干净演示状态？

运行：

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' scripts\reset_runtime_state.py --yes --backup
```

### 12.3 为什么创建 case draft 返回 409？

round8 起，一个 source event 默认只允许创建一个 case draft。重复创建同一事件的 case draft 会返回 `409`，这是预期行为。

### 12.4 为什么 similar cases 为空？

常见原因：

```text
case_base_entries 为空。
只有当前事件自己的同源 case，而同源 case 默认被排除。
已有 case 与当前事件没有任何得分项匹配。
```

可先为一个事件创建 case draft，将状态改为 `active`，再切换到另一个事件查看。

### 12.5 Reopen 为什么不可用？

`Reopen` 只允许从以下状态使用：

```text
confirmed
rejected
archived
```

`unreviewed`、`viewed`、`needs_more_evidence` 不属于可 reopen 的 terminal 状态。

### 12.6 是否可以接真实设备？

当前 MVP 不可以。真实 CNC/PLC/SCADA、OPC-UA/MQTT、MES/ERP/CMMS、自动停机、自动改参数均在安全边界之外。

---

## 13. 相关文档

```text
README.md
docs/api_contract.md
docs/mvp_demo_script.md
docs/mvp_acceptance_checklist.md
docs/safety_boundaries.md
docs/migration_log.md
docs/round11_mvp_hardening_and_handoff_plan.md
../docs/project_faq.md
```

---

## 14. 当前完成状态摘要

截至 round11，MVP 已完成：

```text
独立 FastAPI 服务。
静态工程师复核前端。
frozen fixture 读取。
SQLite runtime review state。
Feedback 持久化。
Timeline 持久化。
Case draft 创建。
Case base 编辑。
Deterministic similar-case retrieval。
Review reopen。
Runtime reset utility。
Demo script。
Acceptance checklist。
```

当前更适合作为：

```text
阶段演示版本。
工程师复核流程验证版本。
后续正式系统需求澄清基础。
```

还不应被当作：

```text
生产控制系统。
真实设备闭环系统。
企业级工单 / 权限 / 集成平台。
```
