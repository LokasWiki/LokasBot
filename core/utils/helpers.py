import datetime
import logging

import pywikibot


def check_status(name):
    site = pywikibot.Site()
    title = name
    page = pywikibot.Page(site, title)
    if page.exists():
        text = page.text
        if text == "لا":
            return True
    else:
        return True
    return False


def prepare_str(string):
    # .replace("  ", "_")  with two space to fix many space in name like  {{فنانون      تشكيليون سعوديون}}
    return str(string).strip().lower().replace("  ", "_").replace(" ", "_")


def is_valid_title(title):
    """Return True if the given title is a valid MediaWiki title (no illegal characters)."""
    if title is None:
        return False
    title = str(title).strip()
    if not title:
        return False
    # MediaWiki illegal title characters: # < > [ ] | { }
    illegal_chars = set("#<>[]|{}")
    return not any(ch in title for ch in illegal_chars)


def check_edit_age(page, number_of_hours=3):
    status = False
    try:
        # Get first revision
        revisions = page.revisions(reverse=True, total=1)
        first_edit = None
        for revision in revisions:
            first_edit = revision['timestamp']
            break
        # Get the current time
        current_time = datetime.datetime.utcnow()

        # Calculate the difference between the timestamp and the current time
        time_difference = current_time - first_edit

        # Check if the time difference is less than 3 hours
        if time_difference > datetime.timedelta(hours=number_of_hours):
            status = True
    except Exception as e:
        logging.error("Error occurred while adding pages to the database.")
        logging.exception(e)

    return status

def save_page_skipping_locked(page, text: str, summary: str,
                              minor: bool = True) -> bool:
    """Save ``text`` to ``page``; skip (and log at warning level) if locked.

    Sysop-protected pages (e.g. ``الصفحة الرئيسة``) raise
    ``pywikibot.exceptions.LockedPageError`` on save.  Maintenance and
    webcite used to log the full traceback and retry forever; protected
    pages should simply be dropped from the queue.

    Pages carrying ``{{bots}}``/``{{nobots}}`` raise
    ``OtherPageSaveError`` with "Editing restricted by ..."; those are also
    skipped quietly instead of being delayed and retried forever.

    Returns:
        bool: True if saved, False if the page was skipped.
    """
    page.text = text
    try:
        if minor:
            page.save(summary=summary)
        else:
            page.save(summary=summary, minor=False)
    except pywikibot.exceptions.LockedPageError:
        logging.warning(f"Page [[{page.title()}]] is locked; skipping.")
        return False
    except pywikibot.exceptions.OtherPageSaveError as e:
        if "Editing restricted by" not in str(e):
            raise
        logging.warning(f"Page [[{page.title()}]] is bot-restricted; skipping.")
        return False
    return True


def is_abuse_filter_disallowed(exc: BaseException) -> bool:
    """Return True if a save failed because an AbuseFilter disallowed it."""
    abuse_cls = getattr(pywikibot.exceptions, "AbuseFilterDisallowedError", None)
    if abuse_cls is not None and isinstance(exc, abuse_cls):
        return True
    if type(exc).__name__ == "AbuseFilterDisallowedError":
        return True
    return (isinstance(exc, pywikibot.exceptions.OtherPageSaveError)
            and "disallowed by the AbuseFilter" in str(exc))
