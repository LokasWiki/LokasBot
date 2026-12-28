import datetime
from unittest.mock import MagicMock, patch

import requests

from tasks.webcite.modules.cite import Cite


def _cite():
    cite = Cite.__new__(Cite)
    cite.url = MagicMock()
    cite.url.value = "https://example.com/page"
    cite.user_agent = "test-agent"
    cite.archive_object = None
    cite.check_available_on_api = MagicMock()
    return cite


def test_archive_it_calls_save_api_only_once():
    cite = _cite()
    save_api = MagicMock()
    save_api.save.return_value = "https://web.archive.org/web/20261227080000/https://example.com/page"
    save_api.timestamp.return_value = datetime.datetime(2026, 12, 27, 8, 0, 0)

    with patch("tasks.webcite.modules.cite.WaybackMachineSaveAPI", return_value=save_api):
        cite.archive_it()

    save_api.save.assert_called_once()
    assert cite.archive_object.url == save_api.save.return_value
    assert cite.archive_object.timestamp == "20261227080000"


from waybackpy.exceptions import MaximumSaveRetriesExceeded


def _raw_cite():
    cite = Cite.__new__(Cite)
    cite.url = MagicMock()
    cite.url.value = "https://www.theguardian.com/example"
    cite.user_agent = "test-agent"
    cite.archive_object = None
    return cite


def test_check_available_on_api_ignores_no_record_and_html_error(capsys):
    from waybackpy.exceptions import NoCDXRecordFound

    for exc in (NoCDXRecordFound("no records"),
                ValueError("time data 'HTML' does not match format")):
        cite = _raw_cite()
        cdx_api = MagicMock()
        cdx_api.newest.side_effect = exc
        with patch("tasks.webcite.modules.cite.WaybackMachineCDXServerAPI",
                   return_value=cdx_api):
            cite.check_available_on_api()
        assert cite.archive_object is None
        assert capsys.readouterr().out == ""


def test_archive_it_handles_connection_error_without_raising(capsys):
    cite = _cite()
    save_api = MagicMock()
    save_api.save.side_effect = requests.exceptions.ConnectionError("Connection refused")

    with patch("tasks.webcite.modules.cite.WaybackMachineSaveAPI", return_value=save_api):
        cite.archive_it()

    assert cite.archive_object is None
    out = capsys.readouterr().out
    assert "Archive connection error" in out
    assert "Traceback" not in out


def test_archive_it_handles_max_save_retries_without_traceback(capsys):
    cite = _cite()
    save_api = MagicMock()
    save_api.save.side_effect = MaximumSaveRetriesExceeded(
        "Tried 8 times but failed to save\nResponse Header:\n{secret}"
    )

    with patch("tasks.webcite.modules.cite.WaybackMachineSaveAPI", return_value=save_api):
        cite.archive_it()

    assert cite.archive_object is None
    out = capsys.readouterr().out
    assert "Archive save failed after retries" in out
    assert "Traceback" not in out
    assert "secret" not in out
