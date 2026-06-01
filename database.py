import sqlite3

class DatabaseManager:

    def __init__(self):

        self.conn = sqlite3.connect("history.db")
        self.cursor = self.conn.cursor()

        self.create_tables()

    def create_tables(self):

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT,
                price REAL,
                date TEXT
            )
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT,
                target_price REAL,
                alert_type TEXT,
                active INTEGER
            )
        """)

        self.conn.commit()

    # ---------------- HISTORY ----------------

    def add_history(self, symbol, price, date):

        self.cursor.execute("""
            INSERT INTO history(symbol, price, date)
            VALUES (?, ?, ?)
        """, (symbol, price, date))

        self.conn.commit()

    def get_history(self, symbol):

        self.cursor.execute("""
            SELECT date, price
            FROM history
            WHERE symbol=?
        """, (symbol,))

        return self.cursor.fetchall()

    # ---------------- ALERTS ----------------

    def add_alert(self, symbol, target_price, alert_type):
        self.cursor.execute("""
            INSERT INTO alerts(
                symbol,
                target_price,
                alert_type,
                active
            )
            VALUES (?, ?, ?, 1)
        """, (
            symbol,
            target_price,
            alert_type
        ))


        self.conn.commit()

    def get_alerts(self):

        self.cursor.execute("""
            SELECT id, symbol, target_price, alert_type
            FROM alerts
            WHERE active=1
        """)

        return self.cursor.fetchall()

    def deactivate_alert(self, alert_id):

        self.cursor.execute("""
            UPDATE alerts
            SET active=0
            WHERE id=?
        """, (alert_id,))

        self.conn.commit()