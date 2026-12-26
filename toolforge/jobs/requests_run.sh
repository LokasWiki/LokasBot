#!/bin/bash
#set -euo pipefail

. "$HOME"/repos/.venvs/lokas-bot-scripts/bin/activate

. "$HOME"/repos/toolforge/jobs/_pywikibot_env.sh


python3  "$HOME"/repos/tasks/requests/link_replacement/run.py
python3  "$HOME"/repos/tasks/requests/template_distribution/run.py
python3  "$HOME"/repos/tasks/requests/portal_distribution/run.py
python3  "$HOME"/repos/tasks/requests/replace_template/run.py
python3  "$HOME"/repos/tasks/requests/add_category/run.py
python3  "$HOME"/repos/tasks/requests/remove/run.py

# Exit the script after running all the Python files
exit 0
