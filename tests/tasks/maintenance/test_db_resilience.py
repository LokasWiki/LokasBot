from unittest.mock import MagicMock

from database.engine import make_engine
from database.helpers import safe_rollback


def test_make_engine_enables_pre_ping_and_recycle(tmp_path):
    engine = make_engine(f"sqlite:///{tmp_path / 'test.db'}")

    assert engine.pool._pre_ping is True
    assert engine.pool._recycle == 1800


def test_safe_rollback_calls_session_rollback():
    session = MagicMock()
    safe_rollback(session)
    session.rollback.assert_called_once()


def test_safe_rollback_swallows_errors():
    session = MagicMock()
    session.rollback.side_effect = Exception("connection lost")
    # must not raise
    safe_rollback(session)
