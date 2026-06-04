from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB_PATH = PROJECT_ROOT / "data" / "review_state.db"


def sqlite_runtime_paths(db_path: Path) -> list[Path]:
    return [db_path, Path(f"{db_path}-wal"), Path(f"{db_path}-shm")]


def reset_runtime_state(
    db_path: Path = DEFAULT_DB_PATH,
    *,
    backup: bool = False,
    backup_dir: Path | None = None,
) -> dict[str, list[str]]:
    db_path = Path(db_path)
    removed: list[str] = []
    backups: list[str] = []
    existing_paths = [path for path in sqlite_runtime_paths(db_path) if path.exists()]

    if backup and existing_paths:
        backup_root = backup_dir or db_path.parent / "backups"
        backup_root.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        for path in existing_paths:
            target = backup_root / f"{path.name}.{stamp}.bak"
            shutil.copy2(path, target)
            backups.append(str(target))

    for path in existing_paths:
        path.unlink()
        removed.append(str(path))

    return {"removed": removed, "backups": backups}


def main() -> int:
    parser = argparse.ArgumentParser(description="Reset Industrial Cognitive MVP SQLite runtime state.")
    parser.add_argument("--db-path", type=Path, default=DEFAULT_DB_PATH, help="SQLite runtime DB path to reset.")
    parser.add_argument("--backup", action="store_true", help="Back up existing DB files before deletion.")
    parser.add_argument("--backup-dir", type=Path, default=None, help="Directory for backup files.")
    parser.add_argument("--yes", action="store_true", help="Confirm reset without an interactive prompt.")
    args = parser.parse_args()

    if not args.yes:
        print(f"Refusing to reset without --yes: {args.db_path}")
        return 2

    result = reset_runtime_state(args.db_path, backup=args.backup, backup_dir=args.backup_dir)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
