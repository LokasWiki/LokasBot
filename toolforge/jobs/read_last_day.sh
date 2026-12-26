#!/bin/bash
#set -euo pipefail

. "$HOME"/repos/.venvs/lokas-bot-scripts/bin/activate

. "$HOME"/repos/toolforge/jobs/_pywikibot_env.sh

python3  "$HOME"/repos/tasks/webcite/read_last_day.py "$1"

# Exit the script after running all the Python files
exit 0
