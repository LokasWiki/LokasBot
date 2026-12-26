import pytest

from tasks.requests.core.save_guard import (
    is_permanent_save_error,
    skip_reason,
)


class FakeSite:
    def __init__(self, username="LokasBot"):
        self._username = username

    def username(self):
        return self._username


class FakePage:
    def __init__(self, title, namespace=0, bot_may_edit=True):
        self._title = title
        self._ns = namespace
        self._bot_may_edit = bot_may_edit

    def namespace(self):
        return self._ns

    def title(self, with_ns=True):
        return self._title

    def botMayEdit(self):
        result = self._bot_may_edit
        if isinstance(result, Exception):
            raise result
        return result


def test_permanent_errors_are_detected():
    assert is_permanent_save_error(
        RuntimeError(
            "Edit to page [[ar:مستخدم:Ciphers]] failed:\n"
            "permissiondenied: You are not allowed to execute the action you have requested."
        )
    )
    assert is_permanent_save_error(
        RuntimeError(
            "Editing restricted by {{bots}}, {{nobots}} or site's equivalent of {{in use}} template"
        )
    )
    assert is_permanent_save_error(
        RuntimeError("titleblacklist-forbidden: Title is blacklisted")
    )
    assert is_permanent_save_error(
        RuntimeError("abusefilter-disallowed: This action has been identified as harmful")
    )
    assert is_permanent_save_error(
        RuntimeError("Page [[ar:الصفحة الرئيسة]] is protected")
    )


def test_transient_errors_are_not_permanent():
    assert not is_permanent_save_error(
        RuntimeError("503 Server Error: Service Unavailable")
    )
    assert not is_permanent_save_error(
        RuntimeError("Maximum retries attempted due to maxlag")
    )
    assert not is_permanent_save_error(
        RuntimeError("Edit conflict: someone else edited the page")
    )
    assert not is_permanent_save_error(
        RuntimeError("ReadTimeoutError: HTTPSConnectionPool read timed out")
    )


def test_other_users_user_page_is_skipped():
    site = FakeSite()
    page = FakePage("Ciphers/sandbox", namespace=2)
    assert skip_reason(page, site) == "other user's user page"


def test_other_user_user_page_with_underscores_is_skipped():
    site = FakeSite()
    page = FakePage("يوسف_حمدين", namespace=2)
    assert skip_reason(page, site) == "other user's user page"


def test_own_user_page_is_not_skipped():
    site = FakeSite()
    page = FakePage("LokasBot/sandbox", namespace=2)
    assert skip_reason(page, site) is None


def test_main_namespace_page_is_not_skipped():
    site = FakeSite()
    page = FakePage("معركة أنقرة", namespace=0)
    assert skip_reason(page, site) is None


@pytest.mark.parametrize("title,namespace", [("معركة أنقرة", 0), ("LokasBot", 2)])
def test_bot_template_restriction_is_skipped(title, namespace):
    site = FakeSite()
    page = FakePage(title, namespace=namespace, bot_may_edit=False)
    reason = skip_reason(page, site)
    assert reason is not None
    assert "bots" in reason


def test_bot_may_edit_error_does_not_skip():
    site = FakeSite()
    page = FakePage("معركة أنقرة", namespace=0, bot_may_edit=RuntimeError("boom"))
    assert skip_reason(page, site) is None
