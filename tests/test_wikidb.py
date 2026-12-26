from unittest.mock import MagicMock, patch

import pymysql
import pytest

from core.utils.wikidb import Database


def _make_conn(error=None, rows=(("a",),)):
    conn = MagicMock()
    cursor = MagicMock()
    if error is not None:
        cursor.execute.side_effect = error
    else:
        cursor.fetchall.return_value = list(rows)
    conn.cursor.return_value.__enter__.return_value = cursor
    return conn, cursor


def test_retries_once_on_lost_connection():
    db = Database()
    db.query = "SELECT 1"
    bad_conn, _ = _make_conn(error=pymysql.err.OperationalError(2013, "Lost connection"))
    good_conn, cursor = _make_conn(rows=(("ok",),))

    with patch("core.utils.wikidb.pymysql.connect", side_effect=[bad_conn, good_conn]) as connect:
        db.get_content_from_database()

    assert connect.call_count == 2
    assert db.result == [("ok",)]
    bad_conn.close.assert_called_once()
    good_conn.close.assert_called_once()
    cursor.execute.assert_called_once_with("SELECT 1")


def test_raises_after_second_operational_error():
    db = Database()
    db.query = "SELECT 1"
    bad1, _ = _make_conn(error=pymysql.err.OperationalError(2006, "gone away"))
    bad2, _ = _make_conn(error=pymysql.err.OperationalError(2006, "gone away"))

    with patch("core.utils.wikidb.pymysql.connect", side_effect=[bad1, bad2]):
        with pytest.raises(pymysql.err.OperationalError):
            db.get_content_from_database()
