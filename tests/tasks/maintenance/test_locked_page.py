from unittest.mock import MagicMock

import pywikibot

from core.utils.helpers import save_page_skipping_locked


def test_save_page_skipping_locked_returns_false_on_locked_page():
    page = MagicMock()
    page.title.return_value = "الصفحة الرئيسة"
    page.save.side_effect = pywikibot.exceptions.LockedPageError(page)

    assert save_page_skipping_locked(page, "new text", "summary") is False
    assert page.text == "new text"


def test_save_page_skipping_locked_saves_normal_page():
    page = MagicMock()

    assert save_page_skipping_locked(page, "new text", "summary") is True
    page.save.assert_called_once_with(summary="summary")


def test_save_page_skipping_bot_restricted_page():
    page = MagicMock()
    page.title.return_value = "الاحتياطي الاستراتيجي الأمريكي من البيتكوين"
    page.save.side_effect = pywikibot.exceptions.OtherPageSaveError(
        page,
        "Edit to page [[ar:الاحتياطي الاستراتيجي الأمريكي من البيتكوين]] failed:\n"
        "Editing restricted by {{bots}}, {{nobots}} or site's equivalent of {{in use}} template",
    )

    assert save_page_skipping_locked(page, "new text", "summary") is False


def test_save_page_skipping_reraises_other_save_errors():
    page = MagicMock()
    page.save.side_effect = pywikibot.exceptions.OtherPageSaveError(
        page, "Edit to page failed: spam detected"
    )

    try:
        save_page_skipping_locked(page, "new text", "summary")
    except pywikibot.exceptions.OtherPageSaveError:
        pass
    else:
        raise AssertionError("OtherPageSaveError should be re-raised")
