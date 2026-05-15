import sqlite3
import threading

_lock = threading.Lock()
DB_PATH = "pms.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with _lock:
        conn = get_connection()
        cur = conn.cursor()

        cur.executescript("""
            CREATE TABLE IF NOT EXISTS passengers (
                passenger_id  TEXT PRIMARY KEY,
                full_name     TEXT NOT NULL,
                phone         TEXT NOT NULL UNIQUE,
                email         TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                address       TEXT NOT NULL,
                status        TEXT NOT NULL DEFAULT 'Active'
            );

            CREATE TABLE IF NOT EXISTS admins (
                admin_id      TEXT PRIMARY KEY,
                username      TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS routes (
                route_id    TEXT PRIMARY KEY,
                source      TEXT NOT NULL,
                destination TEXT NOT NULL,
                distance    REAL NOT NULL CHECK(distance > 0),
                status      TEXT NOT NULL DEFAULT 'Active',
                UNIQUE(source, destination)
            );

            CREATE TABLE IF NOT EXISTS vehicles (
                vehicle_id     TEXT PRIMARY KEY,
                vehicle_number TEXT NOT NULL UNIQUE,
                type           TEXT NOT NULL,
                capacity       INTEGER NOT NULL CHECK(capacity > 0),
                status         TEXT NOT NULL DEFAULT 'Active'
            );

            CREATE TABLE IF NOT EXISTS trips (
                trip_id         TEXT PRIMARY KEY,
                route_id        TEXT NOT NULL,
                vehicle_id      TEXT NOT NULL,
                departure_time  TEXT NOT NULL,
                arrival_time    TEXT NOT NULL,
                fare            REAL NOT NULL CHECK(fare > 0),
                seats_available INTEGER NOT NULL,
                status          TEXT NOT NULL DEFAULT 'Scheduled',
                FOREIGN KEY (route_id)   REFERENCES routes(route_id),
                FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id)
            );

            CREATE TABLE IF NOT EXISTS bookings (
                booking_id      TEXT PRIMARY KEY,
                ticket_number   TEXT NOT NULL UNIQUE,
                passenger_id    TEXT NOT NULL,
                trip_id         TEXT NOT NULL,
                seats_requested INTEGER NOT NULL CHECK(seats_requested > 0),
                status          TEXT NOT NULL DEFAULT 'Pending',
                created_at      TEXT NOT NULL,
                FOREIGN KEY (passenger_id) REFERENCES passengers(passenger_id),
                FOREIGN KEY (trip_id)      REFERENCES trips(trip_id)
            );

            CREATE TABLE IF NOT EXISTS payments (
                payment_id TEXT PRIMARY KEY,
                booking_id TEXT NOT NULL,
                amount     REAL NOT NULL CHECK(amount > 0),
                mode       TEXT NOT NULL,
                status     TEXT NOT NULL DEFAULT 'Pending',
                paid_at    TEXT,
                FOREIGN KEY (booking_id) REFERENCES bookings(booking_id)
            );
        """)

        conn.commit()
        conn.close()


def seed_admin():
    from utils.helpers import hash_password, generate_id
    with _lock:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM admins")
        if cur.fetchone()[0] == 0:
            cur.execute(
                "INSERT INTO admins (admin_id, username, password_hash) VALUES (?, ?, ?)",
                (generate_id(), "admin", hash_password("admin123"))
            )
            conn.commit()
        conn.close()
