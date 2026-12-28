"""Read and parse the opt-out list for users_this_week notifications."""

import logging
import re

import pywikibot

OPT_OUT_PAGE = "ويكيبيديا:مستخدمو الأسبوع الأكثر نشاطا/تجاوز"

_WIKILINK_RE = re.compile(
    r"\[\[\s*(?:مستخدم|مستخدمة|نقاش المستخدم|نقاش مستخدمة|User|User talk)"
    r"\s*:\s*([^\]\|#]+)",
    re.IGNORECASE,
)
_PLAIN_LINE_RE = re.compile(r"^\s*\*\s*(?!\[\[)([^\[\]\{\}<>|#]+?)\s*$", re.MULTILINE)


def normalize_username(name: str) -> str:
    """Normalize a username for case/underscore-insensitive comparison."""
    return " ".join(str(name).replace("_", " ").split()).lower()


def parse_opt_out_users(text: str) -> set:
    """Extract normalized usernames from the opt-out page wikitext."""
    if not text:
        return set()

    # Ignore comments and examples inside <nowiki>...</nowiki>.
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    text = re.sub(r"<nowiki>.*?</nowiki>", "", text, flags=re.IGNORECASE | re.DOTALL)

    users = set()
    for match in _WIKILINK_RE.finditer(text):
        name = match.group(1).strip()
        if name:
            users.add(normalize_username(name))

    for match in _PLAIN_LINE_RE.finditer(text):
        name = match.group(1).strip()
        if name and not name.startswith("{{"):
            users.add(normalize_username(name))

    return users


def get_opt_out_users(site=None) -> set:
    """Read the opt-out page once and return the set of normalized usernames."""
    try:
        page = pywikibot.Page(site or pywikibot.Site(), OPT_OUT_PAGE)
        if not page.exists():
            return set()
        return parse_opt_out_users(page.text)
    except Exception as exc:  # noqa: BLE001 - never break the weekly job
        logging.warning("Failed to read opt-out page %s: %s", OPT_OUT_PAGE, exc)
        return set()
