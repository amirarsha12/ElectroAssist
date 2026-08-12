import sqlite3
from pathlib import Path

from app.models.component import Component


class ComponentRepository:
    """SQLite repository for electronic components."""

    def __init__(self, database_path: str) -> None:
        self.database_path = database_path

        Path(database_path).parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        """Create a database connection."""

        return sqlite3.connect(self.database_path)

    def _initialize(self) -> None:
        """Create tables and insert initial components."""

        with self._connect() as connection:

            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS components (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    value TEXT NOT NULL,
                    description TEXT NOT NULL
                )
                """
            )

            count = connection.execute(
                "SELECT COUNT(*) FROM components"
            ).fetchone()[0]

            if count == 0:
                connection.executemany(
                    """
                    INSERT INTO components
                    (name, category, value, description)
                    VALUES (?, ?, ?, ?)
                    """,
                    [
                        (
                            "LED",
                            "Diode",
                            "5mm",
                            "Common indicator LED.",
                        ),
                        (
                            "1k Resistor",
                            "Resistor",
                            "1 kΩ",
                            "General-purpose resistor.",
                        ),
                        (
                            "100uF Capacitor",
                            "Capacitor",
                            "100 µF",
                            "Polarized electrolytic capacitor.",
                        ),
                        (
                            "2N2222",
                            "Transistor",
                            "NPN",
                            "Common small-signal NPN transistor.",
                        ),
                    ],
                )

    def search(
        self,
        query: str = "",
    ) -> list[Component]:
        """Search components by name, category, or value."""

        pattern = f"%{query.strip()}%"

        with self._connect() as connection:

            rows = connection.execute(
                """
                SELECT
                    name,
                    category,
                    value,
                    description
                FROM components
                WHERE name LIKE ?
                   OR category LIKE ?
                   OR value LIKE ?
                ORDER BY name
                """,
                (
                    pattern,
                    pattern,
                    pattern,
                ),
            ).fetchall()

        return [
            Component(*row)
            for row in rows
        ]