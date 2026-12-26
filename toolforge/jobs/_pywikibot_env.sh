#!/bin/bash
# Shared pywikibot environment for Toolforge job scripts.
#
# Each job gets its own PYWIKIBOT_DIR containing a fresh copy of user-config.py
# and user-password.py plus its own pywikibot-<user>.lwp cookie file.  Before
# this, every job shared $HOME/repos/pywikibot-LokasBot.lwp; overlapping jobs
# (requests-* every 5/10/15 min with missingtopics/utw-weekly at 02:00 Mon or
# auto-create-pages-6h at 06:00) raced on the cookie file and produced
# "Logged in as '<IP>' instead of 'LokasBot'. Forcing re-login." (issue #529,
# item 14).

_pwb_job_name="$(basename "$0" .sh)"
export PYWIKIBOT_DIR="$HOME/.pywikibot-jobs/$_pwb_job_name"

mkdir -p "$PYWIKIBOT_DIR"
chmod 700 "$PYWIKIBOT_DIR"

for _pwb_file in user-config.py user-password.py; do
    if [ -f "$HOME/repos/$_pwb_file" ]; then
        cp -f "$HOME/repos/$_pwb_file" "$PYWIKIBOT_DIR/$_pwb_file"
        chmod 600 "$PYWIKIBOT_DIR/$_pwb_file"
    fi
done

export PYTHONPATH="${PYTHONPATH}:$HOME/repos"
