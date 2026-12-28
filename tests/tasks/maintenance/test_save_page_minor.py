from unittest.mock import MagicMock

import pywikibot

from core.utils.helpers import save_page_skipping_locked


def test_minor_false_forwarded_and_bot_restricted_skipped(caplog):
    page = MagicMock()
    page.title.return_value = "نقاش المستخدم:Mishary94"
    page.save.side_effect = pywikibot.exceptions.OtherPageSaveError(
        page,
        "Edit to page [[ar:نقاش المستخدم:Mishary94]] failed:\n"
        "Editing restricted by {{bots}}, {{nobots}} or site's equivalent of {{in use}} template",
    )
    assert save_page_skipping_locked(page, "text", "summary", minor=False) is False
    page.save.assert_called_once_with(summary="summary", minor=False)
    assert any("bot-restricted" in r.message for r in caplog.records)


def test_minor_false_success():
    page = MagicMock()
    assert save_page_skipping_locked(page, "text", "summary", minor=False) is True
    page.save.assert_called_once_with(summary="summary", minor=False)
