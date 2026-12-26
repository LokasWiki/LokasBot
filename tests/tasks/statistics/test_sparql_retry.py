from unittest.mock import MagicMock, patch

import pytest

from tasks.statistics.wikidata import sparql_retry


def test_returns_items_on_first_success():
    site = MagicMock()
    item = MagicMock()
    with patch.object(sparql_retry.pagegenerators, "WikidataSPARQLPageGenerator") as gen, \
         patch.object(sparql_retry.pagegenerators, "PreloadingEntityGenerator") as pre:
        pre.return_value = [item]
        result = sparql_retry.fetch_sparql_items("SELECT ?item {}", site)

    assert result == [item]
    gen.assert_called_once_with("SELECT ?item {}", site=site)
    pre.assert_called_once()


def test_retries_after_timeout():
    site = MagicMock()
    with patch.object(sparql_retry.pagegenerators, "WikidataSPARQLPageGenerator",
                      side_effect=[Exception("Read timed out"), [MagicMock()]]) as gen, \
         patch.object(sparql_retry.pagegenerators, "PreloadingEntityGenerator", side_effect=lambda g: g), \
         patch.object(sparql_retry.time, "sleep") as sleep:
        result = sparql_retry.fetch_sparql_items("q", site, retries=3, delay=1)

    assert len(result) == 1
    assert gen.call_count == 2
    sleep.assert_called_once_with(1)


def test_raises_after_all_retries_fail():
    site = MagicMock()
    with patch.object(sparql_retry.pagegenerators, "WikidataSPARQLPageGenerator",
                      side_effect=Exception("Read timed out")), \
         patch.object(sparql_retry.time, "sleep") as sleep:
        with pytest.raises(Exception, match="Read timed out"):
            sparql_retry.fetch_sparql_items("q", site, retries=3, delay=1)

    assert sleep.call_count == 2
