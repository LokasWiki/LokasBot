import logging
from unittest.mock import MagicMock, patch

import pywikibot
import pytest

from tasks.maintenance.bots.dead_end import DeadEnd
from tasks.maintenance.bots.underlinked import UnderLinked


def _page():
    page = MagicMock()
    page.site = MagicMock()
    page.title.return_value = "صفحة اختبار"
    return page


@pytest.mark.parametrize("bot_cls,module", [
    (UnderLinked, "tasks.maintenance.bots.underlinked"),
    (DeadEnd, "tasks.maintenance.bots.dead_end"),
])
def test_invalid_link_titles_are_skipped_without_tracebacks(bot_cls, module, caplog):
    page = _page()
    bot = bot_cls(
        page,
        "نص [[وفيات {{عام حالي}}]] ونص [[wikiquote:ar:]] ونص [[خاص:مصادر كتاب/978-0-549-46556-0]] ونص [[خاص:BookSources/0-415-19399-0]] ونص [[archive.org:web/123]] ونص [[badprefix:page]] ونص [[عنوان]]",
        "ملخص",
    )

    with patch(f"{module}.pywikibot.Page") as page_cls:
        def make_page(site, title):
            if title == "wikiquote:ar:":
                raise pywikibot.exceptions.InvalidPageError(page, "invalid")
            if title == "خاص:مصادر كتاب/978-0-549-46556-0":
                raise pywikibot.exceptions.UnsupportedPageError(page)
            if title == "خاص:BookSources/0-415-19399-0":
                raise pywikibot.exceptions.InconsistentTitleError(page, "خاص:مصادر كتاب/0-415-19399-0")
            if title == "badprefix:page":
                raise pywikibot.exceptions.SiteDefinitionError("Invalid AutoFamily('badprefix')")
            p = MagicMock()
            p.exists.return_value = False
            return p

        page_cls.side_effect = make_page
        with caplog.at_level(logging.WARNING):
            bot.check()

    titles = [call.args[1] for call in page_cls.call_args_list]
    assert "وفيات {{عام حالي}}" not in titles
    assert titles == ["wikiquote:ar:", "خاص:مصادر كتاب/978-0-549-46556-0", "خاص:BookSources/0-415-19399-0", "badprefix:page", "عنوان"]
    assert "Traceback" not in caplog.text
    assert not [r for r in caplog.records if r.levelno >= logging.ERROR]
