import sqlite3
from contextlib import contextmanager

DB_PATH = "ticketing.db"


@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

TIER_CONFIG = {
    "VIP": {"multiplier": 2.5, "rows": 3, "seats_per_row": 10},
    "Premium": {"multiplier": 1.6, "rows": 5, "seats_per_row": 14},
    "General": {"multiplier": 1.0, "rows": 8, "seats_per_row": 18},
}
def init_db():
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS matches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                team_home TEXT NOT NULL,
                team_away TEXT NOT NULL,
                venue TEXT NOT NULL,
                match_date TEXT NOT NULL,
                base_price INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS seats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                match_id INTEGER NOT NULL,
                tier TEXT NOT NULL,
                seat_number TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'available',
                FOREIGN KEY (match_id) REFERENCES matches(id)
            );

            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                seat_id INTEGER NOT NULL,
                fan_name TEXT NOT NULL,
                fan_email TEXT NOT NULL,
                price_paid INTEGER NOT NULL,
                ticket_code TEXT NOT NULL UNIQUE,
                booked_at TEXT NOT NULL,
                FOREIGN KEY (seat_id) REFERENCES seats(id)
            );
            """
        )


def seed_data():
    with get_connection() as conn:
        already_seeded = conn.execute("SELECT COUNT(*) FROM matches").fetchone()[0]
        if already_seeded > 0:
            return

        matches = [
            ("Pakistan", "India", "Gaddafi Stadium, Lahore", "2026-08-14 19:00", 1500),
            ("Pakistan", "Australia", "National Stadium, Karachi", "2026-09-02 19:00", 1200),
            ("Pakistan", "England", "Rawalpindi Cricket Stadium", "2026-09-20 14:00", 1000),
        ]

        for team_home, team_away, venue, match_date, base_price in matches:
            cur = conn.execute(
                """INSERT INTO matches (team_home, team_away, venue, match_date, base_price)
                   VALUES (?, ?, ?, ?, ?)""",
                (team_home, team_away, venue, match_date, base_price),
            )
            match_id = cur.lastrowid

            for tier, cfg in TIER_CONFIG.items():
                for row in range(1, cfg["rows"] + 1):
                    for num in range(1, cfg["seats_per_row"] + 1):
                        seat_number = f"{tier[0]}{row}-{num:02d}"
                        conn.execute(
                            """INSERT INTO seats (match_id, tier, seat_number, status)
                               VALUES (?, ?, ?, 'available')""",
                            (match_id, tier, seat_number),
                        )


