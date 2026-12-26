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
