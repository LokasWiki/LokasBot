from tasks.statistics.auto_update import cite_q


def test_main_returns_1_on_update_failure(monkeypatch):
    monkeypatch.setattr(cite_q, "check", lambda title: True)

    class FailingUpdater:
        def __init__(self, *args, **kwargs):
            pass

        def update(self):
            raise RuntimeError("ApiTimeoutError: Maximum retries attempted without success.")

    monkeypatch.setattr(cite_q, "UpdatePage", FailingUpdater)

    assert cite_q.main() == 1


def test_main_skips_when_flag_missing(monkeypatch):
    monkeypatch.setattr(cite_q, "check", lambda title: False)

    def fail_if_called(*args, **kwargs):
        raise AssertionError("UpdatePage must not be created when check() is False")

    monkeypatch.setattr(cite_q, "UpdatePage", fail_if_called)

    assert cite_q.main() == 0


def test_main_returns_0_on_success(monkeypatch):
    monkeypatch.setattr(cite_q, "check", lambda title: True)

    class OkUpdater:
        def __init__(self, *args, **kwargs):
            pass

        def update(self):
            pass

    monkeypatch.setattr(cite_q, "UpdatePage", OkUpdater)

    assert cite_q.main() == 0
