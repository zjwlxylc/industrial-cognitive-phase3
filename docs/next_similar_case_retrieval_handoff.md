# 下一任务交接说明：round9_deterministic_similar_case_retrieval

项目：工业认知增强 MVP  
当前工程：`industrial-cognitive-mvp/`  
建议任务：确定性相似案例检索  
建议任务编号：`round9_deterministic_similar_case_retrieval`

---

## 1. 当前状态

`industrial-cognitive-mvp/` 已完成 round7 的 SQLite 复核状态持久化，并已基本完成 round8 的轻量案例沉淀能力。

当前已存在：

```text
Review state:
- GET  /api/review-state
- GET  /api/review-state/{event_id}
- POST /api/events/{event_id}/review-actions
- GET  /api/events/{event_id}/timeline

Feedback:
- GET  /api/feedback?event_id=...
- POST /api/feedback

Case base:
- GET  /api/cases
- GET  /api/cases/{case_id}
- POST /api/events/{event_id}/case-draft
- PATCH /api/cases/{case_id}
```

当前测试基线：

```text
pytest -q -> 8 passed
node --check backend\app\static\app.js -> passed
```

注意：上一段对话在 round8 最终浏览器验证附近中断。浏览器自动化曾出现 CDP click/screenshot timeout，但后端测试和静态 JS 检查通过。接手后应先做一次 round8 收口验证，再进入 round9。

---

## 2. 必读文件

开始前请读取：

```text
industrial-cognitive-mvp/README.md
industrial-cognitive-mvp/docs/mvp_architecture.md
industrial-cognitive-mvp/docs/api_contract.md
industrial-cognitive-mvp/docs/safety_boundaries.md
industrial-cognitive-mvp/docs/migration_log.md
industrial-cognitive-mvp/docs/round8_review_workflow_and_case_learning_plan.md
industrial-cognitive-mvp/docs/round9_deterministic_similar_case_retrieval_plan.md
```

建议额外查看：

```text
industrial-cognitive-mvp/docs/superpowers/plans/2026-05-31-round8-review-workflow-and-case-learning.md
industrial-cognitive-mvp/backend/app/services/review_state_service.py
industrial-cognitive-mvp/backend/app/adapters/sqlite_review_store.py
industrial-cognitive-mvp/backend/app/api/routes_cases.py
industrial-cognitive-mvp/tests/test_mvp_api.py
```

---

## 3. 接手后第一步

先不要直接加新功能。先确认 round8 当前状态：

```powershell
cd "D:\crewAI\Multi-Agent 工业认知增强系统项目\industrial-cognitive-mvp"
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m pytest -q
node --check backend\app\static\app.js
```

如果端口 `8076` 被占用，可用临时端口验证：

```powershell
& 'C:\Users\LENOVO\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8077
```

为了不污染默认数据库，浏览器或 API 验证可设置临时数据库：

```powershell
$env:INDUSTRIAL_MVP_REVIEW_DB="D:\crewAI\Multi-Agent 工业认知增强系统项目\industrial-cognitive-mvp\data\round9_verification.db"
```

验证后删除临时 DB。

---

## 4. round9 目标

实现：

```text
基于现有 case_base_entries，为选中事件返回确定性的相似案例列表。
```

第一版建议只做 deterministic scoring，不做 embeddings，不做 LLM rerank。

建议 API：

```text
GET /api/events/{event_id}/similar-cases
```

建议返回：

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

## 5. 建议匹配规则

保持简单、可解释、可测试：

```text
+50 same anomaly_type
+20 same component_id
+10 same machine_id
+10 active case_status
+5 matching review_status if useful
```

要求：

- 返回 `score`。
- 返回 `match_reasons`。
- 排序稳定。
- 未知事件返回 `404`。
- 没有案例时返回空列表。
- 默认不要把同一事件生成的 case 返回给自己作为相似案例。

---

## 6. 建议实现范围

应完成：

- 新增 similar case DTO。
- 在 service 层实现 deterministic scoring。
- 新增 similar case API route。
- 前端在 `Cases` tab 或事件详情区域显示 `Similar cases`。
- 添加测试。
- 更新 API contract 和 migration log。

可能涉及文件：

```text
backend/app/schemas/review_state.py
backend/app/services/review_state_service.py
backend/app/api/routes_cases.py
backend/app/static/index.html
backend/app/static/app.js
backend/app/static/styles.css
tests/test_mvp_api.py
docs/api_contract.md
docs/migration_log.md
```

---

## 7. 暂不做事项

round9 不做：

- 不接真实 CNC/PLC/SCADA。
- 不做自动停机。
- 不自动修改加工参数。
- 不接 OPC-UA/MQTT。
- 不接 MES/ERP/CMMS。
- 不引入复杂工单系统。
- 不引入复杂权限系统。
- 不引入 LangGraph。
- 不做 vector embeddings。
- 不接向量数据库。
- 不调用实时 LLM。
- 不让 LLM 参与确定性异常检测或最终安全审查。

---

## 8. 验收标准

完成时应满足：

- `GET /api/events/{event_id}/similar-cases` 可用。
- 相似案例按确定性分数排序。
- 每条结果有可解释 `match_reasons`。
- 同源事件默认排除。
- unknown event 返回 `404`。
- 空案例库返回空列表。
- fixture 不被运行时写入。
- 前端可查看 Similar cases。
- `pytest -q` 通过。
- `node --check backend\app\static\app.js` 通过。
- 浏览器或 API 端到端验证通过。

---

## 9. 可直接复制给下一个上下文的启动指令

```text
请读取：
D:\crewAI\Multi-Agent 工业认知增强系统项目\industrial-cognitive-mvp\docs\round8_review_workflow_and_case_learning_plan.md
D:\crewAI\Multi-Agent 工业认知增强系统项目\industrial-cognitive-mvp\docs\round9_deterministic_similar_case_retrieval_plan.md
D:\crewAI\Multi-Agent 工业认知增强系统项目\industrial-cognitive-mvp\docs\next_similar_case_retrieval_handoff.md

然后开始 round9_deterministic_similar_case_retrieval。

开始前先收口确认当前 round8 状态：
- pytest -q 应通过，当前基线是 8 passed。
- node --check backend\app\static\app.js 应通过。
- 如果浏览器自动化 CDP click/screenshot 超时，不要卡住；用 API 验证补充端到端路径，并明确记录浏览器自动化限制。

round9 目标是在 industrial-cognitive-mvp 中实现确定性相似案例检索：
- 使用现有 SQLite case_base_entries。
- 新增 GET /api/events/{event_id}/similar-cases。
- 返回 score 和 match_reasons。
- 保持 deterministic，不调用 LLM，不做 embeddings，不接向量库。
- 前端展示 Similar cases。
- 添加测试并验证 fixture 不被写入。

继续保持安全边界：
不接真实 CNC/PLC/SCADA；不做自动停机；不自动修改加工参数；不接 OPC-UA/MQTT；不接 MES/ERP/CMMS；不引入复杂工单系统；不引入复杂权限系统；暂不引入 LangGraph；LLM 不参与确定性异常检测或最终安全审查。

完成后请给出：
- 修改了哪些文件
- 新增了哪些 API
- similarity scoring 规则
- 运行命令
- 测试和浏览器/API 验证结果
- 后续建议
```
