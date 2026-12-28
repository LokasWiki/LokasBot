import logging
from unittest.mock import MagicMock, patch

import pywikibot

from tasks.webcite.module import ProcessArticle


def _make_processor():
    session = MagicMock()
    query = MagicMock()
    session.query.return_value.filter_by.return_value.one_or_none.return_value = query
    processor = ProcessArticle(
        site=MagicMock(), session=session, id=1, title="عنوان",
        thread_number=1, limiter=MagicMock(),
    )
    return processor, query


def test_edit_conflict_inside_parsed_logs_warning_and_delays(caplog):
    processor, query = _make_processor()
    fake_page = MagicMock()
    fake_page.exists.return_value = True
    fake_page.isRedirectPage.return_value = False
    fake_page.text = "old"

    with patch("tasks.webcite.module.pywikibot.Page", return_value=fake_page), \
         patch("tasks.webcite.module.check_edit_age", return_value=True), \
         patch("tasks.webcite.module.safe_rollback"), \
         patch("tasks.webcite.module.Parsed") as parsed_cls, \
         patch.object(processor, "_delay_page") as delay:
        parsed_cls.return_value.side_effect = pywikibot.exceptions.EditConflictError(
            fake_page, "Edit conflict")
        with caplog.at_level(logging.WARNING):
            processor.start()

    assert any("edit conflict" in r.message for r in caplog.records)
    assert not any(r.levelname in ("ERROR", "CRITICAL") for r in caplog.records)
    delay.assert_called_once_with(hours=1)
    assert processor.page_query is query


def test_edit_conflict_before_query_logs_warning(caplog):
    processor, _ = _make_processor()
    processor.page_query = MagicMock()

    with patch("tasks.webcite.module.pywikibot.Page",
               side_effect=pywikibot.exceptions.EditConflictError(1, "Edit conflict")), \
         patch("tasks.webcite.module.safe_rollback"), \
         patch.object(processor, "_delay_page") as delay:
        with caplog.at_level(logging.WARNING):
            processor.start()

    assert any("edit conflict" in r.message for r in caplog.records)
    assert not any(r.levelname in ("ERROR", "CRITICAL") for r in caplog.records)
    delay.assert_called_once_with(hours=1)
