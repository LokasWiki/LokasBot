from unittest.mock import Mock, patch

import pywikibot

from tasks.archive_bot.data.pywikibot_wiki_repository import PywikibotWikiRepository


def test_init_disables_bot_template_checks():
    """Archives carry {{أرشيف نقاش}}, which pywikibot treats as a bot block."""
    repository = PywikibotWikiRepository(site=Mock())

    assert pywikibot.config.ignore_bot_templates is True
    assert repository.site is not None


def test_save_page_uses_summary_and_minor():
    site = Mock()
    repository = PywikibotWikiRepository(site=site, minor_edit=True)

    with patch("tasks.archive_bot.data.pywikibot_wiki_repository.pywikibot.Page") as page_cls:
        page = page_cls.return_value
        assert repository.save_page("نقاش المستخدم:X/أرشيف 1", "text", "أرشفة") is True

    page_cls.assert_called_once_with(site, "نقاش المستخدم:X/أرشيف 1")
    assert page.text == "text"
    page.save.assert_called_once_with(summary="أرشفة", minor=True)


def test_save_page_returns_false_on_error():
    repository = PywikibotWikiRepository(site=Mock())

    with patch("tasks.archive_bot.data.pywikibot_wiki_repository.pywikibot.Page") as page_cls:
        page_cls.return_value.save.side_effect = Exception("Editing restricted")
        assert repository.save_page("نقاش المستخدم:X/أرشيف 1", "text", "أرشفة") is False
