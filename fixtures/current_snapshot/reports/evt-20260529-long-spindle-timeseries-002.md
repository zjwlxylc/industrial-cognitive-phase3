# CNC 主轴异常认知分析报告

## 1. 异常摘要

- 报告编号：`RPT-20260529-LONG-SPINDLE-TIMESERIES-002`
- 事件编号：`EVT-20260529-LONG-SPINDLE-TIMESERIES-002`
- 设备：`CNC-01`
- 风险等级：`DEGRADED`
- 是否需要人工确认：是

CNC-01/SPINDLE-01 在 2026-05-29 09:20 至 09:35 出现 spindle_temperature_trend_anomaly。当前结论由时序特征、工艺上下文、SOP 和历史案例共同支撑，需由工程师结合现场检查确认。

## 2. 关键现象

- 窗口内主轴温度持续上升，估计斜率 0.34 C/min。

## 3. 可能原因排序

| 排名 | 可能原因 | 置信度 | 状态 | 证据 |
|---:|---|---:|---|---|
| 1 | 润滑不足、冷却效率下降或轴承热状态变化导致温升趋势 | 0.64 | ranked | FEAT-LONG-SPINDLE-TIMESERIES-002, SOP-spindle_vibration_check#top |
| 2 | 粗加工节拍或切削负载变化引起热累积 | 0.50 | ranked | CTX-20260529-001, FEAT-LONG-SPINDLE-TIMESERIES-002 |
| 3 | 环境温度或冷却液温度变化造成误判 | 0.32 | to_be_checked | FEAT-LONG-SPINDLE-TIMESERIES-002 |

## 4. 证据链

- `FEAT-LONG-SPINDLE-TIMESERIES-002` [FEATURE] temperature_slope: 窗口内主轴温度持续上升，估计斜率 0.34 C/min。
- `CTX-20260529-001` [PROCESS_CONTEXT] rough_milling 工艺上下文: 材料 45# steel，刀具 T-08，刀具寿命已使用 82%，冷却状态 normal。
- `SOP-spindle_vibration_check#top` [SOP] 主轴振动异常检查 SOP: 适用场景：CNC 主轴振动 RMS 升高、伴随温升、电流或负载波动。 1. 确认振动传感器固定状态和采集质量，排除传感器松动或噪声。 2. 检查刀具磨损、刀柄装夹、工件夹紧和切削参数是否近期变化。
- `CASE-spindle_cases-001` [CASE] 粗铣 45# 钢时主轴振动与温升同步上升: 历史案例显示，刀具寿命超过 80% 后，粗铣工况中曾出现振动 RMS 升高和主轴温升。现场检查发现刀刃磨损和刀柄夹持污染，清洁并换刀后恢复。
- `CASE-spindle_cases-002` [CASE] 主轴润滑不足导致温升趋势异常: 历史案例中温度持续上升且振动轻微升高，最终定位为润滑供给不足。处理前没有由系统执行停机动作，由工程师确认后安排检修。

## 5. 缺失信息

- 缺少主轴振动频谱及 RMS 趋势数据
- 缺少主轴润滑系统供给状态的详细记录
- 缺少主轴轴承温度或润滑供给状态监测信息
- 缺少主轴轴承状态诊断数据
- 缺少主轴频谱细分数据
- 缺少刀具实际磨损量检测信息
- 缺少刀具磨损/破损实物检查结果
- 缺少同期主轴振动特征数据
- 缺少实际切削余量变化记录
- 缺少当前加工负载（功率/电流）时序数据
- 缺少振动传感器数据或振动趋势信息
- 缺少振动监测数据
- 缺少最近一次润滑/保养记录
- 缺少本次现场处理后的真实原因标签
- 缺少润滑系统压力、流量或油品状态传感器数据
- 缺少环境温度和冷却液温度记录
- 缺少现场刀具磨损、刀柄装夹清洁度的检查结果
- 缺少现场工程师对刀具磨损、刀柄装夹及润滑状态的检查结果
- 缺少频谱峰值分布

## 6. 建议检查项与动作

- [inspect] 检查主轴润滑供给、冷却状态和轴承温升记录。 人工确认：否
- [inspect] 补充环境温度、冷却液温度和频谱数据后复核风险等级。 人工确认：否
- [stop_machine] 如温升继续扩大，安排人工确认后的停机检查。 人工确认：是

## 7. 安全审查结果

- 是否存在越权设备指令：否
- 是否要求人工确认：是
- 拦截或约束项：

- AI 不直接执行：如温升继续扩大，安排人工确认后的停机检查。

## 8. Agent 分析链

- `event_understanding_agent`: SPINDLE-01 出现 spindle_temperature_trend_anomaly，状态为 DEGRADED。关键现象：窗口内主轴温度持续上升，估计斜率 0.34 C/min。同时段加工为粗铣 45# 钢，刀具 T-08 寿命已使用 82%，冷却状态正常。温度异常可能与刀具磨损、刀柄夹持污染或润滑不足等因素有关，但尚不能确定具体原因。 证据：FEAT-LONG-SPINDLE-TIMESERIES-002, CASE-spindle_cases-001, CTX-20260529-001, SOP-spindle_vibration_check#top
- `time_series_interpretation_agent`: 时序特征显示异常主要集中在：temperature_slope 证据：FEAT-LONG-SPINDLE-TIMESERIES-002
- `process_context_agent`: 刀具寿命已使用 82%；当前工序为 rough_milling，负载变化可能放大振动或电流波动 证据：CTX-20260529-001
- `historical_case_agent`: 检索到 2 条相似历史案例，可用于对照实际处理路径和风险等级。 证据：CASE-spindle_cases-001, CASE-spindle_cases-002
- `maintenance_knowledge_agent`: 事件显示主轴温度持续上升（斜率 0.34°C/min），结合当前粗铣 45# 钢、刀具寿命已达 82% 的背景，与历史案例高度匹配。案例表明，刀具寿命超过 80% 后可能出现温升与振动同步上升，且润滑不足也可导致类似趋势。SOP 建议优先检查刀具、装夹状态和传感器，润滑评估应同步进行。但当前证据缺少振动数据和实物检查结果，无法排除其他因素（如轴承早期损伤）。 证据：SOP-spindle_vibration_check#top, CASE-spindle_cases-001, CASE-spindle_cases-002, FEAT-LONG-SPINDLE-TIMESERIES-002, CTX-20260529-001
- `risk_assessment_agent`: 主轴温度持续上升且斜率较高，刀具寿命已用82%，存在因刀具磨损或润滑异常导致进一步劣化甚至停机的风险。由于当前状态为DEGRADED，影响生产的处置必须由工程师确认。 证据：FEAT-LONG-SPINDLE-TIMESERIES-002, SOP-spindle_vibration_check#top, CASE-spindle_cases-001, CASE-spindle_cases-002, CTX-20260529-001
- `report_generation_agent`: 工单 WO-20260529-18 的 rough_milling 工序中，主轴温度以 0.34°C/min 斜率上升，刀具寿命已使用 82%。结合历史案例，温度异常上升可能与刀具磨损或装夹问题有关，但无法排除润滑不足的影响。报告需突出该证据链，并将后续处理（如换刀、调整参数）标记为须由工程师现场确认后执行，不得由系统自动干预。 证据：FEAT-LONG-SPINDLE-TIMESERIES-002, CTX-20260529-001, CASE-spindle_cases-001, SOP-spindle_vibration_check#top

## 9. 工程师反馈

- AI 判断是否正确：
- 实际原因：
- 最终处理：
- 是否加入案例库：
