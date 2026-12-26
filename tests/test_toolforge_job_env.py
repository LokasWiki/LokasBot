from pathlib import Path

JOBS_DIR = Path(__file__).resolve().parent.parent / "toolforge" / "jobs"


def test_every_job_uses_isolated_pywikibot_dir():
    scripts = sorted(p for p in JOBS_DIR.glob("*.sh") if not p.name.startswith("_"))
    assert scripts
    for script in scripts:
        text = script.read_text(encoding="utf-8")
        assert "toolforge/jobs/_pywikibot_env.sh" in text, script.name
        assert 'PYWIKIBOT_DIR="$HOME/repos"' not in text, script.name


def test_helper_sets_per_job_pywikibot_dir_and_copies_config():
    text = (JOBS_DIR / "_pywikibot_env.sh").read_text(encoding="utf-8")
    assert 'PYWIKIBOT_DIR="$HOME/.pywikibot-jobs/$_pwb_job_name"' in text
    assert "user-config.py" in text
    assert "user-password.py" in text
