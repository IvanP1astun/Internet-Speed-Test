"""Хранилище результатов тестов скорости (SQLite)."""
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta

DEFAULT_DB_FILE = 'internet_speed_enhanced.db'

COLUMNS = (
    'id', 'timestamp', 'ping', 'download', 'upload',
    'server_name', 'server_country', 'success',
)


class SpeedDatabase:
    def __init__(self, db_file=DEFAULT_DB_FILE):
        self.db_file = db_file
        self.init_db()

    def _connect(self):
        return closing(sqlite3.connect(self.db_file))

    def init_db(self):
        with self._connect() as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS tests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME,
                    ping REAL,
                    download REAL,
                    upload REAL,
                    server_name TEXT,
                    server_country TEXT,
                    success INTEGER DEFAULT 1
                )
            ''')
            conn.commit()

    def save_test(self, ping, download, upload,
                  server_name='', server_country='', success=True):
        with self._connect() as conn:
            conn.execute(
                'INSERT INTO tests (timestamp, ping, download, upload, '
                'server_name, server_country, success) '
                'VALUES (?, ?, ?, ?, ?, ?, ?)',
                (datetime.now().isoformat(sep=' '), ping, download, upload,
                 server_name, server_country, 1 if success else 0),
            )
            conn.commit()

    def get_rows(self, days=None):
        """Успешные тесты, новые первыми (список словарей)."""
        query = 'SELECT * FROM tests WHERE success = 1'
        params = []
        if days:
            cutoff = datetime.now() - timedelta(days=days)
            query += ' AND timestamp >= ?'
            params.append(cutoff.isoformat(sep=' '))
        query += ' ORDER BY timestamp DESC'
        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [dict(zip(COLUMNS, row)) for row in rows]

    def get_tests(self, days=None):
        """То же, но в виде pandas.DataFrame (для графиков)."""
        import pandas as pd
        return pd.DataFrame(self.get_rows(days), columns=list(COLUMNS))
