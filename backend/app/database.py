import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "peluqueria.db"

INITIAL_SERVICES = [
    ("Corte de pelo", "Corte clásico o moderno personalizado.", 14.0, 30, 1),
    ("Barba", "Arreglo, perfilado y afeitado de barba.", 10.0, 20, 1),
    ("Corte + Barba", "Servicio completo de corte de pelo y arreglo de barba.", 22.0, 45, 1),
]

# day_of_week: 0=Lunes, 1=Martes, 2=Miércoles, 3=Jueves, 4=Viernes, 5=Sábado, 6=Domingo
INITIAL_WORKING_HOURS = [
    (0, "09:30", "13:30", "16:00", "20:00", 0),  # Lunes
    (1, "09:30", "13:30", "16:00", "20:00", 0),  # Martes
    (2, "09:30", "13:30", "16:00", "20:00", 0),  # Miércoles
    (3, "09:30", "13:30", "16:00", "20:00", 0),  # Jueves
    (4, "09:30", "13:30", "16:00", "20:00", 0),  # Viernes
    (5, "09:30", "14:00", None, None, 0),        # Sábado
    (6, None, None, None, None, 1),              # Domingo (cerrado)
]


class Database:
    def __init__(self, db_path: Path = DB_PATH) -> None:
        self.db_path = db_path

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_db(self) -> None:
        with self.get_connection() as conn:
            self._create_tables(conn)
            self._seed_initial_data(conn)

    def _create_tables(self, conn: sqlite3.Connection) -> None:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS services (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT NOT NULL DEFAULT '',
                price REAL NOT NULL CHECK (price >= 0),
                duration_minutes INTEGER NOT NULL CHECK (duration_minutes > 0),
                active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1))
            );

            CREATE TABLE IF NOT EXISTS working_hours (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                day_of_week INTEGER NOT NULL UNIQUE CHECK (day_of_week BETWEEN 0 AND 6),
                morning_open TEXT,
                morning_close TEXT,
                afternoon_open TEXT,
                afternoon_close TEXT,
                is_closed INTEGER NOT NULL DEFAULT 0 CHECK (is_closed IN (0, 1))
            );

            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                booking_code TEXT NOT NULL UNIQUE,
                service_id INTEGER NOT NULL,
                customer_name TEXT NOT NULL,
                customer_phone TEXT NOT NULL,
                date TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'confirmado' CHECK (status IN ('confirmado', 'cancelado')),
                notes TEXT,
                created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (service_id) REFERENCES services(id)
            );
            """
        )

    def _seed_initial_data(self, conn: sqlite3.Connection) -> None:
        services_count = conn.execute("SELECT COUNT(*) FROM services").fetchone()[0]
        if services_count == 0:
            conn.executemany(
                """
                INSERT INTO services (name, description, price, duration_minutes, active)
                VALUES (?, ?, ?, ?, ?)
                """,
                INITIAL_SERVICES,
            )

        hours_count = conn.execute("SELECT COUNT(*) FROM working_hours").fetchone()[0]
        if hours_count == 0:
            conn.executemany(
                """
                INSERT INTO working_hours (
                    day_of_week, morning_open, morning_close,
                    afternoon_open, afternoon_close, is_closed
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                INITIAL_WORKING_HOURS,
            )


if __name__ == "__main__":
    db = Database()
    db.init_db()
    print(f"Base de datos inicializada correctamente en: {db.db_path}")