from unittest.mock import MagicMock, patch

from tasks.users_this_week.opt_out import (
    normalize_username,
    parse_opt_out_users,
)


def test_parse_ignores_comments_and_nowiki_examples():
    text = """
* {{صغير|إن كنت لا ترغب باستلام رسائل بوت [[ويكيبيديا:مستخدمو الأسبوع الأكثر نشاطا]] سجل اسمك كالتالي}}:
<nowiki>* [[مستخدم:مثال]]</nowiki>
<!-- * [[مستخدم:مخفي]] -->
* [[مستخدم:Mishary94]]
"""
    assert parse_opt_out_users(text) == {"mishary94"}


def test_parse_supports_links_and_plain_names_and_normalizes():
    text = """
* [[مستخدم:أحمد_علي|أحمد]]
* [[نقاش المستخدم:Test_User]]
* [[User:AnotherUser]]
* Raw User
"""
    users = parse_opt_out_users(text)
    assert users == {
        "أحمد علي",
        "test user",
        "anotheruser",
        "raw user",
    }
    assert normalize_username("Mishary94") == "mishary94"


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
