#!/bin/bash
#set -euo pipefail


. "$HOME"/repos/.venvs/lokas-bot-scripts/bin/activate

. "$HOME"/repos/toolforge/jobs/_pywikibot_env.sh


python3 "$HOME"/repos/tasks/distribute_medals/run.py


# Reusable dictionaries count (عدد المعاجم): loops over the قائمة list page,
# sums ↑ per subject page (redirects skipped) and saves the total on the
# .../إحصائيات/عدد المعاجم page so any wiki page can transclude it.
# Also refreshed at the start of every cite_q.py update (see its main).
myArrayFiles=( "$HOME"/repos/tasks/statistics/dictionaries_count.py "$HOME"/repos/tasks/statistics/potential_biographies_dead_4.py "$HOME"/repos/tasks/statistics/old_deletion_discussions.py "$HOME"/repos/tasks/statistics/unprotected_templates_with_many_transclusions.py "$HOME"/repos/tasks/statistics/editing_streaks.py "$HOME"/repos/tasks/statistics/indefinitely_semi_protected_articles.py "$HOME"/repos/tasks/statistics/fully_protected_user_talk_pages.py "$HOME"/repos/tasks/statistics/unusually_large_user_talk_pages.py "$HOME"/repos/tasks/statistics/unusually_large_ip_talk_pages.py "$HOME"/repos/tasks/statistics/timed_text_without_file.py "$HOME"/repos/tasks/statistics/orphaned_file_talk_pages.py "$HOME"/repos/tasks/statistics/filenames_with_multiple_extensions.py )
# myArrayFiles+=( "$HOME"/repos/tasks/statistics/cite_q.py )

run_file() {
    python3 "$1"  || (echo "Error running file $1" && false)
}

for file in "${myArrayFiles[@]}"; do
    run_file "$file"
done

# Exit the script after running all the Python files
exit 0
