from pathlib import Path

from tasks.users_this_week.data import list_page_sub_pages


def _entry(suffix):
    return next(
        e for e in list_page_sub_pages
        if e["title_of_page"].endswith(suffix)
    )


def test_new_users_edits_category_enabled_and_filtered():
    entry = _entry("/جدد")
    assert entry["send_alert"] is True
    query = entry["query"]
    assert "user_registration BETWEEN DATE_BEFORE_30_DAYS AND END_WEEK_DATE" in query
    assert "ug_group IN ('editor','autoreview','bot')" in query
    assert "ug_group = 'editor' or" not in query


def test_new_users_articles_category_exists_and_queries_creations():
    entry = _entry("/مقالات الجدد")
    assert entry["send_alert"] is True
    query = entry["query"]
    assert "revision.rev_parent_id = 0" in query
    assert "page.page_namespace = 0" in query
    assert "page.page_is_redirect = 0" in query
    assert "user_registration BETWEEN DATE_BEFORE_30_DAYS AND END_WEEK_DATE" in query
    assert "ug_group IN ('editor','autoreview','bot')" in query


def test_stubs_transclude_new_users_articles():
    root = Path(__file__).resolve().parents[3]
    for name in ("main_page.txt", "archive.txt"):
        text = (root / "tasks/users_this_week/stub" / name).read_text(
            encoding="utf-8")
        assert (
            "{{DOMAIN_NAMEمستخدمو الأسبوع الأكثر نشاطا/"
            "الأسبوع الWEEK_NUMBER YEAR_NUMBER/مقالات الجدد}}"
        ) in text, name
