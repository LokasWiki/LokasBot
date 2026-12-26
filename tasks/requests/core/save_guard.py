"""Helpers to skip pages the bot can never edit (issue #529, item 10).

Some rows left in the requests database point at pages the bot is not allowed
to edit on ar.wikipedia:

* other users' user pages — the API answers ``permissiondenied`` for every
  write attempt;
* pages that opt out via ``{{bots}}`` / ``{{nobots}}`` / ``{{in use}}``.

The request workers used to retry those pages on every run (504 pending pages
× every 5–15 min), which bloated ``requests-run.out`` to 2 GB, filled
``requests-run.err`` with write-throttle/API noise and kept the job busy for
tens of minutes so later scripts in ``requests_run.sh`` never ran.

``skip_reason`` detects those pages before a write request is made and
``is_permanent_save_error`` classifies exceptions raised by ``save()`` so the
worker can mark the row completed instead of retrying it forever.
"""

from __future__ import annotations

from typing import Optional

import pywikibot

USER_NAMESPACE = 2

# API error codes / pywikibot messages that will not be fixed by retrying.
PERMANENT_ERROR_MARKERS = (
    "permissiondenied",
    "Editing restricted by",
    "titleblacklist",
    "spam-blacklist",
    "abusefilter",
    "protectedpage",
    "is protected",
    "cantcreate",
    "readonly",
    "missingtitle",
)


def is_permanent_save_error(exc: BaseException) -> bool:
    """Return ``True`` when retrying ``exc`` on the next run is pointless."""
    text = str(exc)
    return any(marker in text for marker in PERMANENT_ERROR_MARKERS)


def skip_reason(page: "pywikibot.Page", site: "pywikibot.Site") -> Optional[str]:
    """Return why the bot may not edit ``page``, or ``None`` if it may.

    The checks are read-only (no write request, no throttle delay).
    """
    if page.namespace() == USER_NAMESPACE:
        owner = (
            page.title(with_ns=False)
            .replace("_", " ")
            .split("/")[0]
            .strip()
            .casefold()
        )
        username = (site.username() or "").replace("_", " ").strip().casefold()
        if owner and username and owner != username:
            return "other user's user page"

    try:
        if not page.botMayEdit():
            return "edit restricted by a {{bots}}/{{nobots}}/{{in use}} template"
    except Exception:  # pragma: no cover - defensive, let save() decide
        return None

    return None
