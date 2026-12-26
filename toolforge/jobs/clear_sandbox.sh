#!/bin/bash
#set -euo pipefail

. "$HOME"/repos/.venvs/lokas-bot-scripts/bin/activate

. "$HOME"/repos/toolforge/jobs/_pywikibot_env.sh

python3  "$HOME"/repos/tasks/sandbox/main.py
python3  "$HOME"/repos/tasks/copypatrol/main.py

# Exit the script after running all the Python files
exit 0
