# Fixtures

`current_snapshot/` 是从 PoC round5 归档冻结来的演示数据。

MVP 第一版只读取 fixture，不运行 PoC pipeline，不触发 DeepSeek LLM live call。

包含：

```text
events/
reports/
feedback/
llm/
timeseries/
```

后续若 PoC 输出更新，可手动复制新的 frozen snapshot，并在 `docs/migration_log.md` 记录来源和时间。
