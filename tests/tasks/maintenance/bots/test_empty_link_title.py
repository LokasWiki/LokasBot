from unittest.mock import MagicMock, patch

from tasks.maintenance.bots.dead_end import DeadEnd
from tasks.maintenance.bots.underlinked import UnderLinked


def _page():
    page = MagicMock()
    page.site = MagicMock()
    page.title.return_value = "صفحة اختبار"
    return page


def test_underlinked_skips_links_with_empty_title():
    page = _page()
    bot = UnderLinked(page, "نص [[#قسم]] ونص [[عنوان]]", "ملخص")

    with patch("tasks.maintenance.bots.underlinked.pywikibot.Page") as page_cls:
        page_cls.return_value.exists.return_value = False
        bot.check()

    for call in page_cls.call_args_list:
        assert call.args[1].strip() != ""
    assert page_cls.call_count == 1


def test_dead_end_skips_links_with_empty_title():
    page = _page()
    bot = DeadEnd(page, "نص [[#قسم]] ونص [[عنوان]]", "ملخص")

    with patch("tasks.maintenance.bots.dead_end.pywikibot.Page") as page_cls:
        page_cls.return_value.exists.return_value = False
        bot.check()

    for call in page_cls.call_args_list:
        assert call.args[1].strip() != ""
    assert page_cls.call_count == 1
