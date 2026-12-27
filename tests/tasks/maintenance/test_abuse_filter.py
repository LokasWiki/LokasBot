from unittest.mock import MagicMock

import pywikibot

from core.utils.helpers import is_abuse_filter_disallowed


def test_detects_abuse_filter_disallowed():
    page = MagicMock()
    exc = pywikibot.exceptions.OtherPageSaveError(
        page,
        "Edit to page [[ar:إذاعة شمال ألمانيا]] disallowed by the AbuseFilter.\n"
        "This action has been automatically identified as harmful...",
    )
    assert is_abuse_filter_disallowed(exc) is True


def test_other_save_errors_are_not_abuse_filter():
    page = MagicMock()
    exc = pywikibot.exceptions.OtherPageSaveError(page, "Edit failed: spam detected")
    assert is_abuse_filter_disallowed(exc) is False
    assert is_abuse_filter_disallowed(ValueError("disallowed by the AbuseFilter")) is False


def test_detects_dedicated_abuse_filter_exception():
    class AbuseFilterDisallowedError(Exception):
        pass

    assert is_abuse_filter_disallowed(AbuseFilterDisallowedError("blocked")) is True
