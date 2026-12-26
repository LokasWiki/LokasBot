"""Retry helper for pywikibot SPARQL queries against WDQS."""

import time

import pywikibot
from pywikibot import pagegenerators

DEFAULT_RETRIES = 3
DEFAULT_DELAY = 30  # seconds; multiplied by the attempt number


def fetch_sparql_items(query, site, retries=DEFAULT_RETRIES,
                       delay=DEFAULT_DELAY):
    """Run a Wikidata SPARQL query and return the items.

    WDQS occasionally times out (``ServerError: ... Read timed out``), which
    used to crash the whole statistics task with ``CRITICAL: Exiting due to
    uncaught exception``.  Retry a few times before giving up.

    Args:
        query (str): SPARQL query text.
        site (pywikibot.site.DataSite): Repository site.
        retries (int): Maximum number of attempts.
        delay (int): Base delay in seconds between attempts.

    Returns:
        list: The preloaded entity items returned by the query.

    Raises:
        Exception: The last error if every attempt failed.
    """
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            generator = pagegenerators.PreloadingEntityGenerator(
                pagegenerators.WikidataSPARQLPageGenerator(query, site=site)
            )
            return list(generator)
        except Exception as exc:  # noqa: BLE001 - pywikibot raises many types
            last_error = exc
            pywikibot.warning(
                f"SPARQL query failed (attempt {attempt}/{retries}): {exc}"
            )
            if attempt < retries:
                time.sleep(delay * attempt)
    raise last_error
