import logging
from unittest.mock import MagicMock, patch

from tasks.users_this_week.opt_out import (
    OPT_OUT_PAGE_ID,
    normalize_username,
    get_opt_out_users,
)


def test_query_uses_page_id_and_user_namespace():
    assert OPT_OUT_PAGE_ID == 10433914
    assert "pl_from = 10433914" in __import__(
        "tasks.users_this_week.opt_out", fromlist=["OPT_OUT_QUERY"]).OPT_OUT_QUERY
    assert "lt_namespace = 2" in __import__(
        "tasks.users_this_week.opt_out", fromlist=["OPT_OUT_QUERY"]).OPT_OUT_QUERY


def test_get_opt_out_users_reads_sql_rows_and_normalizes():
    fake_db = MagicMock()
    fake_db.result = [
        {"user_name": b"Mishary94"},
        {"user_name": "Other_User"},
    ]
    with patch("tasks.users_this_week.opt_out.Database", return_value=fake_db):
        users = get_opt_out_users()
    assert users == {"mishary94", "other user"}
    assert "10433914" in fake_db.query
    fake_db.get_content_from_database.assert_called_once()


def test_get_opt_out_users_returns_empty_set_on_db_error(caplog):
    with patch("tasks.users_this_week.opt_out.Database",
               side_effect=RuntimeError("db down")):
        with caplog.at_level(logging.WARNING):
            users = get_opt_out_users()
    assert users == set()
    assert any("Failed to query opt-out users" in r.message for r in caplog.records)


def test_normalize_username():
    assert normalize_username("Mishary94") == "mishary94"
    assert normalize_username("User_Name") == "user name"


def test_send_skips_opt_out_user_and_sends_to_others(caplog):
    from tasks.users_this_week import module as utw_module

    fake_db = MagicMock()
    fake_db.result = [
        {"name": b"Mishary94", "score": 10},
        {"name": b"OtherUser", "score": 9},
    ]

    input_dict = {
        "query": "SELECT 1",
        "template_stub": "{{وسام|YEAR_NUMBER|WEEK_NUMBER|RANK|USER_NAME}}",
    }
    with patch.object(utw_module, "Database", return_value=fake_db):
        sender = utw_module.SendTemplate(
            input_dict, opt_out_users={"mishary94"})

    fake_site = MagicMock()
    fake_user = MagicMock()
    fake_talk_page = MagicMock()
    fake_talk_page.text = "old"
    fake_user.getUserTalkPage.return_value = fake_talk_page

    with patch.object(utw_module.pywikibot, "Site", return_value=fake_site), \
         patch.object(utw_module.pywikibot, "User", return_value=fake_user), \
         patch.object(utw_module, "save_page_skipping_locked") as save_guard, \
         patch("builtins.print") as mock_print:
        sender.send()

    save_guard.assert_called_once()
    saved_text = save_guard.call_args[0][1]
    assert "USER_NAME" not in saved_text
    assert any("تجاوز" in str(call.args[0]) for call in mock_print.call_args_list
               if call.args)
