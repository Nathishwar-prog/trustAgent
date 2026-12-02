"""Back up and forward-migrate the configured local SQLite database."""

import sqlite3
from datetime import datetime, timezone
from trustds.config import Settings
from trustds.artifacts.registry import Registry


def main():
    settings = Settings().prepare()
    path = settings.storage_root / "trustds.db"
    if path.exists():
        backups = settings.storage_root / "backups"
        backups.mkdir(exist_ok=True)
        target = backups / (
            datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f") + ".db"
        )
        with sqlite3.connect(path) as source, sqlite3.connect(target) as destination:
            source.backup(destination)
        print("Backup:", target)
    registry = Registry(settings.storage_root)
    print("Schema version:", registry.schema_version)


if __name__ == "__main__":
    main()
