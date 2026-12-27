import datetime

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from database.helpers import get_articles
from database.models import Base, Page, Status, TaskName


def _session_with_rows():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    session = Session(engine)
    now = datetime.datetime.now(datetime.UTC).replace(tzinfo=None)
    old = now - datetime.timedelta(hours=2)
    future = now + datetime.timedelta(hours=2)
    session.add_all([
        Page(title="t1-a", thread_number=1, status=Status.PENDING,
             task_name=TaskName.MAINTENANCE, update_date=old),
        Page(title="t2-a", thread_number=2, status=Status.PENDING,
             task_name=TaskName.MAINTENANCE, update_date=old),
        Page(title="t3-a", thread_number=3, status=Status.PENDING,
             task_name=TaskName.MAINTENANCE, update_date=old),
        Page(title="t1-completed", thread_number=1, status=Status.COMPLETED,
             task_name=TaskName.MAINTENANCE, update_date=old),
        Page(title="t1-other-task", thread_number=1, status=Status.PENDING,
             task_name=TaskName.WEBCITE, update_date=old),
        Page(title="t1-future", thread_number=1, status=Status.PENDING,
             task_name=TaskName.MAINTENANCE, update_date=future),
    ])
    session.commit()
    # update_date has onupdate=current_timestamp, so set past/future dates with raw SQL
    session.execute(
        text("UPDATE pages SET update_date = :old WHERE title != 't1-future'"),
        {"old": old.strftime("%Y-%m-%d %H:%M:%S")},
    )
    session.execute(
        text("UPDATE pages SET update_date = :future WHERE title = 't1-future'"),
        {"future": future.strftime("%Y-%m-%d %H:%M:%S")},
    )
    session.commit()
    return session


def test_each_thread_only_gets_its_own_partition():
    with _session_with_rows() as session:
        for thread_number, expected in ((1, ["t1-a"]), (2, ["t2-a"]), (3, ["t3-a"])):
            rows = list(get_articles(session, thread_number, TaskName.MAINTENANCE))
            assert [row.title for row in rows] == expected
            assert all(row.thread_number == thread_number for row in rows)


def test_threads_do_not_overlap():
    with _session_with_rows() as session:
        ids = []
        for thread_number in (1, 2, 3):
            ids.extend(row.id for row in get_articles(session, thread_number, TaskName.MAINTENANCE))
        assert len(ids) == len(set(ids))
