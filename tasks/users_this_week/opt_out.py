"""Read the opt-out list for users_this_week notifications from the replica DB."""

import logging

from core.utils.wikidb import Database

#: Page id of ويكيبيديا:مستخدمو الأسبوع الأكثر نشاطا/تجاوز
OPT_OUT_PAGE_ID = 10433914

OPT_OUT_QUERY = f"""
SELECT replace(lt_title, "_", " ") AS user_name
FROM pagelinks
INNER JOIN linktarget ON lt_id = pl_target_id
WHERE pagelinks.pl_from = {OPT_OUT_PAGE_ID}
  AND lt_namespace = 2
ORDER BY user_name
"""


def normalize_username(name: str) -> str:
    """Normalize a username for case/underscore-insensitive comparison."""
    return " ".join(str(name).replace("_", " ").split()).lower()


def get_opt_out_users() -> set:
    """Query the replica DB once and return normalized usernames to skip."""
    try:
        database = Database()
        database.query = OPT_OUT_QUERY
        database.get_content_from_database()
        users = set()
        for row in database.result:
            name = row["user_name"]
            if isinstance(name, bytes):
                name = name.decode("utf-8")
            if str(name).strip():
                users.add(normalize_username(name))
        return users
    except Exception as exc:  # noqa: BLE001 - never break the weekly job
        logging.warning("Failed to query opt-out users: %s", exc)
        return set()
