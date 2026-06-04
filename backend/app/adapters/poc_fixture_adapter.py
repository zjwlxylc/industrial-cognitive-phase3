from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


class PocFixtureAdapter:
    def __init__(self, fixture_root: Path):
        self.fixture_root = fixture_root

    def load_events(self) -> list[dict[str, Any]]:
        return self._read_json(self.fixture_root / "events" / "anomaly_events.json", [])

    def load_reports(self) -> list[dict[str, Any]]:
        return self._read_json(self.fixture_root / "reports" / "engineer_reports.json", [])

    def load_llm_trace(self) -> dict[str, Any]:
        return self._read_json(self.fixture_root / "llm" / "llm_run.json", {})

    def load_feedback(self) -> list[dict[str, Any]]:
        interactive = self.fixture_root / "feedback" / "interactive_feedback_records.json"
        if interactive.exists():
            return self._read_json(interactive, [])
        return self._read_json(self.fixture_root / "feedback" / "feedback_records.json", [])

    def load_timeseries(self) -> dict[str, Any]:
        path = self.fixture_root / "timeseries" / "long_spindle_timeseries.csv"
        rows_by_timestamp: dict[str, dict[str, Any]] = {}
        sensor_units: dict[str, str] = {}
        with path.open("r", encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                timestamp = row["timestamp"]
                sensor = row["sensor_type"]
                sensor_units[sensor] = row.get("unit", "")
                rows_by_timestamp.setdefault(timestamp, {"timestamp": timestamp})[sensor] = float(row["value"])
        return {
            "source_name": path.name,
            "sensor_units": sensor_units,
            "rows": [rows_by_timestamp[key] for key in sorted(rows_by_timestamp)],
        }

    def report_file(self, event_id: str, file_format: str) -> Path:
        file_stem = event_id.lower().replace(":", "-").replace("/", "-")
        return self.fixture_root / "reports" / f"{file_stem}.{file_format}"

    def feedback_path(self) -> Path:
        return self.fixture_root / "feedback" / "interactive_feedback_records.json"

    def _read_json(self, path: Path, default: Any) -> Any:
        if not path.exists():
            return default
        return json.loads(path.read_text(encoding="utf-8"))
