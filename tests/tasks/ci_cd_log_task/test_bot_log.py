import unittest

from tasks.ci_cd_log_task.domain.entities.bot_log import BotLog


class TestBotLogPageTitle(unittest.TestCase):
    """The log page must live in the bot's own userspace (issue #529, item 1)."""

    def test_page_title_uses_bot_userspace(self):
        log = BotLog(
            tool_name="LokasBot",
            bot_version="1.0.0",
            commit_info=None,
            contributors=["alice"],
        )

        title = log.get_page_title()

        self.assertEqual(title, "مستخدم:LokasBot/CI-CD log")
        # The userspace owner must be the bot account itself, not "CI-CD log"
        # (that account does not exist and edits to its userspace are refused
        # with permissiondenied by the wiki).
        self.assertTrue(title.startswith("مستخدم:LokasBot/"))


if __name__ == "__main__":
    unittest.main()
