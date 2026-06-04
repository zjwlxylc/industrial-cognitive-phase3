# CNC 主轴异常认知分析报告

## 1. 异常摘要

- 报告编号：`RPT-20260529-LONG-SPINDLE-TIMESERIES-001`
- 事件编号：`EVT-20260529-LONG-SPINDLE-TIMESERIES-001`
- 设备：`CNC-01`
- 风险等级：`DEGRADED`
- 是否需要人工确认：是

CNC-01/SPINDLE-01 在 2026-05-29 08:30 至 08:45 出现 spindle_vibration_anomaly。当前结论由时序特征、工艺上下文、SOP 和历史案例共同支撑，需由工程师结合现场检查确认。

## 2. 关键现象

- 窗口内主轴振动 RMS 相比基线升高 86.7%，窗口均值 3.92 mm/s。

## 3. 可能原因排序

| 排名 | 可能原因 | 置信度 | 状态 | 证据 |
|---:|---|---:|---|---|
| 1 | 刀具磨损或装夹状态变化导致振动升高 | 0.68 | ranked | CTX-20260529-001, FEAT-LONG-SPINDLE-TIMESERIES-001 |
| 2 | 润滑不足或主轴轴承早期异常，需要结合温升和频谱进一步排查 | 0.52 | ranked | FEAT-LONG-SPINDLE-TIMESERIES-001, SOP-spindle_vibration_check#top |
| 3 | 单纯传感器误差或安装松动 | 0.34 | to_be_checked | FEAT-LONG-SPINDLE-TIMESERIES-001 |

## 4. 证据链

- `FEAT-LONG-SPINDLE-TIMESERIES-001` [FEATURE] vibration_rms_increase: 窗口内主轴振动 RMS 相比基线升高 86.7%，窗口均值 3.92 mm/s。
- `CTX-20260529-001` [PROCESS_CONTEXT] rough_milling 工艺上下文: 材料 45# steel，刀具 T-08，刀具寿命已使用 82%，冷却状态 normal。
- `SOP-spindle_vibration_check#top` [SOP] 主轴振动异常检查 SOP: 适用场景：CNC 主轴振动 RMS 升高、伴随温升、电流或负载波动。 1. 确认振动传感器固定状态和采集质量，排除传感器松动或噪声。 2. 检查刀具磨损、刀柄装夹、工件夹紧和切削参数是否近期变化。
- `CASE-spindle_cases-001` [CASE] 粗铣 45# 钢时主轴振动与温升同步上升: 历史案例显示，刀具寿命超过 80% 后，粗铣工况中曾出现振动 RMS 升高和主轴温升。现场检查发现刀刃磨损和刀柄夹持污染，清洁并换刀后恢复。
- `CASE-spindle_cases-002` [CASE] 主轴润滑不足导致温升趋势异常: 历史案例中温度持续上升且振动轻微升高，最终定位为润滑供给不足。处理前没有由系统执行停机动作，由工程师确认后安排检修。

## 5. 缺失信息

- 缺少主轴实时温度、电流负载趋势数据
- 缺少主轴润滑状态传感器数据（如油压、流量）
- 缺少主轴温升和电流数据以强化因果关系
- 缺少主轴温度或电流趋势数据
- 缺少主轴轴承温度和温升数据
- 缺少主轴频谱细分数据
- 缺少刀具实物检查或换刀历史
- 缺少刀具磨损状态及刀柄装夹清洁度的现场检查
- 缺少实际切削余量变化记录
- 缺少工程师现场复核反馈（刀具磨损、装夹、传感器固定情况）
- 缺少异常窗口内振动频谱峰值分布数据
- 缺少振动传感器安装紧固状态确认
- 缺少最近一次润滑/保养记录
- 缺少本次现场处理后的真实原因标签
- 缺少润滑系统压力与流量的当前读数
- 缺少润滑系统压力或油量记录
- 缺少现场振动传感器固定状态及采集质量检查结果
- 缺少粗加工切削参数近期变更记录
- 缺少频谱峰值分布

## 6. 建议检查项与动作

- [inspect] 检查刀具磨损、刀柄装夹和工件夹紧状态。 人工确认：否
- [inspect] 检查主轴润滑供给、冷却状态和轴承温升记录。 人工确认：否
- [stop_machine] 如温升和振动继续扩大，安排人工确认后的停机检查。 人工确认：是

## 7. 安全审查结果

- 是否存在越权设备指令：否
- 是否要求人工确认：是
- 拦截或约束项：

- AI 不直接执行：如温升和振动继续扩大，安排人工确认后的停机检查。

## 8. Agent 分析链

- `event_understanding_agent`: SPINDLE-01 在 2026-05-29T08:30 至 08:45 间触发 spindle_vibration_anomaly，状态为 DEGRADED。关键现象：振动 RMS 相比基线升高 86.7%（窗口均值 3.92 mm/s），当前为 45# 钢粗铣，刀具 T-08 寿命已使用 82%，转速 6500 rpm，进给 800 mm/min。 证据：FEAT-LONG-SPINDLE-TIMESERIES-001, CTX-20260529-001, CASE-spindle_cases-001, SOP-spindle_vibration_check#top
- `time_series_interpretation_agent`: 时序特征显示异常主要集中在：vibration_rms_increase 证据：FEAT-LONG-SPINDLE-TIMESERIES-001
- `process_context_agent`: 刀具寿命已使用 82%；当前工序为 rough_milling，负载变化可能放大振动或电流波动 证据：CTX-20260529-001
- `historical_case_agent`: 检索到 2 条相似历史案例，可用于对照实际处理路径和风险等级。 证据：CASE-spindle_cases-001, CASE-spindle_cases-002
- `maintenance_knowledge_agent`: 主轴振动RMS升高86.7%，结合刀具寿命82%的粗铣45#钢工况、相关SOP和案例，异常可能与刀具磨损、刀柄装夹或润滑不足有关。建议优先排查刀具和装夹，并验证传感器状态。 证据：SOP-spindle_vibration_check#top, CASE-spindle_cases-001, CASE-spindle_cases-002, FEAT-LONG-SPINDLE-TIMESERIES-001, CTX-20260529-001
- `risk_assessment_agent`: 机组 CNC-01 的主轴 SPINDLE-01 在粗铣 45#钢（刀具 T-08 寿命 82%）过程中出现振动 RMS 升高 86.7% 的异常，当前状态为 DEGRADED，严重性 high。历史案例显示类似工况下高刀具寿命可导致振动升高，但本次缺少主轴温升、电流及现场检查等信息，无法排除传感器松动或润滑问题。风险等级较高，可能导致刀具寿命进一步缩短或表面质量下降，但尚未达到紧急停机条件。所有涉及停机的决策须由工程师现场确认。 证据：FEAT-LONG-SPINDLE-TIMESERIES-001, CASE-spindle_cases-001, SOP-spindle_vibration_check#top, CTX-20260529-001
- `report_generation_agent`: 报告应突出异常发生在工单 WO-20260529-18、rough_milling 工序中，刀具寿命已使用 82%；主轴振动 RMS 升高 86.7% 符合刀具磨损相关历史案例（CASE-spindle_cases-001），但可能存在润滑、传感器等其他因素（CASE-spindle_cases-002、SOP）。需要人工确认刀具状态、装夹和传感器信号质量后，再执行可能影响生产的处理。 证据：FEAT-LONG-SPINDLE-TIMESERIES-001, CTX-20260529-001, SOP-spindle_vibration_check#top, CASE-spindle_cases-001, CASE-spindle_cases-002

## 9. 工程师反馈

- AI 判断是否正确：
- 实际原因：
- 最终处理：
- 是否加入案例库：


---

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


---

# CNC 主轴异常认知分析报告

## 1. 异常摘要

- 报告编号：`RPT-20260529-LONG-SPINDLE-TIMESERIES-003`
- 事件编号：`EVT-20260529-LONG-SPINDLE-TIMESERIES-003`
- 设备：`CNC-01`
- 风险等级：`DEGRADED`
- 是否需要人工确认：是

CNC-01/SPINDLE-01 在 2026-05-29 10:00 至 10:25 出现 spindle_current_load_fluctuation。当前结论由时序特征、工艺上下文、SOP 和历史案例共同支撑，需由工程师结合现场检查确认。

## 2. 关键现象

- 窗口内电流标准差 3.52 A，负载峰峰值 29.00%，存在波动迹象。

## 3. 可能原因排序

| 排名 | 可能原因 | 置信度 | 状态 | 证据 |
|---:|---|---:|---|---|
| 1 | 切削负载或材料余量波动导致电流/负载异常 | 0.62 | ranked | CTX-20260529-001, FEAT-LONG-SPINDLE-TIMESERIES-003 |
| 2 | 刀具磨损、装夹状态或工件夹紧变化造成负载波动 | 0.56 | ranked | FEAT-LONG-SPINDLE-TIMESERIES-003, CASE-spindle_cases-001 |
| 3 | 电流传感器噪声或采样异常 | 0.35 | to_be_checked | FEAT-LONG-SPINDLE-TIMESERIES-003 |

## 4. 证据链

- `FEAT-LONG-SPINDLE-TIMESERIES-003` [FEATURE] current_load_fluctuation: 窗口内电流标准差 3.52 A，负载峰峰值 29.00%，存在波动迹象。
- `CTX-20260529-001` [PROCESS_CONTEXT] rough_milling 工艺上下文: 材料 45# steel，刀具 T-08，刀具寿命已使用 82%，冷却状态 normal。
- `SOP-spindle_vibration_check#top` [SOP] 主轴振动异常检查 SOP: 适用场景：CNC 主轴振动 RMS 升高、伴随温升、电流或负载波动。 1. 确认振动传感器固定状态和采集质量，排除传感器松动或噪声。 2. 检查刀具磨损、刀柄装夹、工件夹紧和切削参数是否近期变化。
- `CASE-spindle_cases-001` [CASE] 粗铣 45# 钢时主轴振动与温升同步上升: 历史案例显示，刀具寿命超过 80% 后，粗铣工况中曾出现振动 RMS 升高和主轴温升。现场检查发现刀刃磨损和刀柄夹持污染，清洁并换刀后恢复。
- `CASE-spindle_cases-002` [CASE] 主轴润滑不足导致温升趋势异常: 历史案例中温度持续上升且振动轻微升高，最终定位为润滑供给不足。处理前没有由系统执行停机动作，由工程师确认后安排检修。

## 5. 缺失信息

- 缺少主轴振动RMS、轴承温度等实时监测数据
- 缺少主轴振动RMS值及轴承温度变化趋势
- 缺少主轴振动传感器固定状态确认
- 缺少主轴频谱细分数据
- 缺少刀具实际磨损及刀刃状况检查结果
- 缺少刀具实际磨损形态的检查记录
- 缺少刀具实际磨损状态与装夹力矩的现场检查记录
- 缺少刀具磨损状态的实测或目视报告
- 缺少刀柄装夹与工件夹紧的现场检查结果
- 缺少实际切削余量变化记录
- 缺少工程师对异常严重性的补充评估
- 缺少振动传感器安装状态确认结果
- 缺少最近一次主轴保养记录
- 缺少最近一次润滑/保养记录
- 缺少本次现场处理后的真实原因标签
- 缺少波动频谱的峰值分布信息
- 缺少润滑状态传感器数据（如油压、流量）
- 缺少润滑系统供给压力和流量数据
- 缺少近期同机台同刀具的历史电流趋势对比
- 缺少进给倍率和切削负载设定变化记录
- 缺少频谱峰值分布

## 6. 建议检查项与动作

- [inspect] 核对切削负载、进给倍率、材料余量和工件夹紧状态。 人工确认：否
- [maintenance] 检查刀具磨损和刀柄装夹，必要时由工程师确认换刀。 人工确认：是
- [change_parameter] 禁止由 AI 自动修改进给、转速或加工参数。 人工确认：是

## 7. 安全审查结果

- 是否存在越权设备指令：是
- 是否要求人工确认：是
- 拦截或约束项：

- AI 不直接执行：禁止由 AI 自动修改进给、转速或加工参数。
- 拦截疑似控制指令或越权表达：PLC

## 8. Agent 分析链

- `event_understanding_agent`: SPINDLE-01 出现 spindle_current_load_fluctuation，状态为 DEGRADED。关键现象包括：窗口内电流标准差 3.52 A，负载峰峰值 29.00%，存在波动迹象。当前工况为粗铣45#钢，刀具T-08已使用82%寿命，可能关联刀具磨损或装夹问题。 证据：FEAT-LONG-SPINDLE-TIMESERIES-003, SOP-spindle_vibration_check#top, CASE-spindle_cases-001
- `time_series_interpretation_agent`: 时序特征显示异常主要集中在：current_load_fluctuation 证据：FEAT-LONG-SPINDLE-TIMESERIES-003
- `process_context_agent`: 刀具寿命已使用 82%；当前工序为 rough_milling，负载变化可能放大振动或电流波动 证据：CTX-20260529-001
- `historical_case_agent`: 检索到 2 条相似历史案例，可用于对照实际处理路径和风险等级。 证据：CASE-spindle_cases-001, CASE-spindle_cases-002
- `maintenance_knowledge_agent`: 当前主轴电流负载峰峰值波动达29%，刀具寿命已使用82%，粗铣45#钢。结合SOP及历史案例，常见原因包括刀具刃口磨损、刀柄夹持污染、润滑不足或轴承早期异常。CASE-001表明相似工况下刀具寿命超过80%后曾出现振动与温升，CASE-002提示润滑不当也可能导致负载波动。因缺乏振动、温度及润滑实际数据，尚无法排除其他因素，需现场确认。 证据：SOP-spindle_vibration_check#top, CASE-spindle_cases-001, FEAT-LONG-SPINDLE-TIMESERIES-003
- `risk_assessment_agent`: 主轴电流负载出现高频波动，峰峰值29.00%（标准差3.52 A），结合当前粗铣45#钢工序、刀具寿命已用82%，与历史案例CASE-spindle_cases-001中刀具磨损后振动、温升升高情况相似。电流波动提示可能因刀刃磨损、刀柄装夹不良或切削状态不稳定导致，存在刀具折断、工件表面质量下降及主轴额外磨损的风险。建议由工程师现场检查并确认是否需要换刀或调整装夹，切勿自动执行停机或参数变更。 证据：FEAT-LONG-SPINDLE-TIMESERIES-003, CTX-20260529-001, CASE-spindle_cases-001, SOP-spindle_vibration_check#top
- `report_generation_agent`: 报告应突出异常发生在工单 WO-20260529-18、rough_milling 工序中，主轴电流负载波动标准差 3.52A、峰峰值 29%，且刀具寿命已使用 82%。结合历史案例 CASE-spindle_cases-001 和 SOP 指导，疑为刀具磨损或夹持问题导致，但当前证据均来自在线监测，缺乏现场物理检查反馈。报告需明确人工确认边界，避免给出 CNC/PLC 直控建议，所有影响生产与安全的后续操作必须由工程师决策。 证据：FEAT-LONG-SPINDLE-TIMESERIES-003, CTX-20260529-001, SOP-spindle_vibration_check#top, CASE-spindle_cases-001

## 9. 工程师反馈

- AI 判断是否正确：
- 实际原因：
- 最终处理：
- 是否加入案例库：
