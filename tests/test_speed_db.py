import os
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from speed_db import SpeedDatabase  # noqa: E402


class SpeedDatabaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, 'test.db')
        self.db = SpeedDatabase(self.path)

    def test_save_and_read(self):
        self.db.save_test(12.5, 95.0, 40.0, 'Srv', 'RU')
        rows = self.db.get_rows()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['download'], 95.0)
        self.assertEqual(rows[0]['server_country'], 'RU')

    def test_failed_tests_are_hidden(self):
        self.db.save_test(0, 0, 0, '', '', success=False)
        self.assertEqual(self.db.get_rows(), [])

    def test_days_filter(self):
        self.db.save_test(10, 50, 20)
        old = (datetime.now() - timedelta(days=10)).isoformat(sep=' ')
        with sqlite3.connect(self.path) as conn:
            conn.execute(
                'INSERT INTO tests (timestamp, ping, download, upload, '
                'success) VALUES (?, 1, 1, 1, 1)', (old,))
        self.assertEqual(len(self.db.get_rows()), 2)
        self.assertEqual(len(self.db.get_rows(days=7)), 1)

    def test_newest_first(self):
        self.db.save_test(1, 1, 1)
        self.db.save_test(2, 2, 2)
        self.assertEqual(self.db.get_rows()[0]['ping'], 2)

    def test_init_is_idempotent(self):
        self.db.save_test(1, 1, 1)
        again = SpeedDatabase(self.path)
        self.assertEqual(len(again.get_rows()), 1)

    def test_dataframe(self):
        self.db.save_test(5, 60, 30, 'S', 'JP')
        df = self.db.get_tests()
        self.assertEqual(list(df['server_country']), ['JP'])

    def test_empty_dataframe_has_columns(self):
        df = self.db.get_tests()
        self.assertTrue(df.empty)
        self.assertIn('download', df.columns)


if __name__ == '__main__':
    unittest.main()
