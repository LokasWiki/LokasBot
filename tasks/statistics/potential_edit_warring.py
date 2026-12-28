from tasks.statistics.module import UpdatePage, ArticleTables, index

# SQL ported from enwiki [[Wikipedia:Database reports/Potential edit-warring or disruption]].
# Only software change tags are used, which exist on arwiki as well.
query = """WITH raw AS
(
SELECT STRAIGHT_JOIN COUNT(DISTINCT rc_id) AS `Number of reverts`,
                     rc_title,
                     rc_namespace
FROM recentchanges
JOIN change_tag ON ct_rc_id = rc_id
JOIN change_tag_def ON ctd_id = ct_tag_id
WHERE recentchanges.rc_timestamp > DATE_FORMAT(NOW() - INTERVAL 1 DAY, '%Y%m%d%H%i%s')
  AND recentchanges.rc_bot = 0
  AND ctd_name IN ('mw-undo', 'mw-rollback', 'mw-manual-revert')
GROUP BY rc_namespace, rc_title
HAVING COUNT(DISTINCT rc_id) > 1
)
-- only fetch this stuff once per title, and only after we've culled titles w/o multiple reverts
SELECT `Number of reverts`,
       rc_title AS `Title`,
       rc_namespace,
       pr_level AS `Protection`,
       COALESCE(TO_CHAR(pr_expiry), pr_expiry) AS `Expiry`,
       TO_CHAR(log_timestamp) AS `Last protection change`
FROM raw
LEFT JOIN page ON page_namespace = rc_namespace AND page_title = rc_title
LEFT JOIN page_restrictions ON pr_page = page_id AND pr_type = 'edit'
LEFT JOIN logging ON log_id =
  (SELECT log_id
   FROM logging_logindex
   WHERE log_type = 'protect'
     AND log_page = page_id
   ORDER BY log_timestamp DESC
   LIMIT 1)
ORDER BY `Number of reverts` DESC, rc_namespace ASC, rc_title ASC
LIMIT 8000;"""
file_path = 'stub/potential_edit_warring.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/تخريب أو حروب تعديل محتملة"


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def page_link(row, result, index):
    title = decode(row['Title'])
    namespace = int(row['rc_namespace'])
    if namespace == 0:
        return f"[[{title}]]"
    return f"[[{{{{ns:{namespace}}}}}:{title}]]"


def reverts_count(row, result, index):
    return str(row['Number of reverts'])


def protection(row, result, index):
    return decode(row['Protection'])


def expiry(row, result, index):
    return decode(row['Expiry'])


def last_protection_change(row, result, index):
    return decode(row['Last protection change'])


columns = [
    ("عدد الاسترجاعات", None, reverts_count),
    ("الصفحة", None, page_link),
    ("الحماية", None, protection),
    ("انتهاء الحماية", None, expiry),
    ("آخر تغيير للحماية", None, last_protection_change),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
