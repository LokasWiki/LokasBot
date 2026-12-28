from tasks.statistics.module import UpdatePage, ArticleTables, index

# SQL ported from enwiki [[Wikipedia:Database reports/Indefinitely fully protected redirects]].
# The enwiki {{plthnr|...}} template has no Arabic interlanguage equivalent;
# arwiki uses the locally created [[قالب:رابط صفحة بدون تحويل]] (linked on Wikidata).
query = """SELECT
  CONCAT('{{رابط صفحة بدون تحويل|', REPLACE(page_title, '_', ' '), '}}') AS `Redirect`,
  actor_name AS `Protector`,
  TO_CHAR(log_timestamp) AS `Timestamp`,
  log_action AS `Action`,
  REPLACE(comment_text, '{{', '&#123;&#123;') AS `Reason`
FROM
  page_restrictions
  JOIN page ON page_id = pr_page
  -- It might be better to join on log_page=page_id instead.  This would see
  -- protection log entries logs across page moves, but would lose pre-
  -- deletion entries for pages that were protected, deleted, recreated,
  -- and then reprotected.  There seem to be more of the latter than the
  -- former.
  JOIN logging_logindex ON log_namespace = page_namespace
    AND log_title = page_title
    AND log_type = 'protect'
  LEFT JOIN actor_logging ON log_actor = actor_id
  LEFT JOIN comment_logging ON log_comment_id = comment_id
WHERE
  pr_type = 'edit'
  AND pr_level = 'sysop'
  AND pr_expiry = 'infinity'
  AND page_namespace = 0
  AND page_is_redirect = 1
  AND log_type = 'protect'
ORDER BY
  1,
  3 DESC;"""
file_path = 'stub/indefinitely_fully_protected_redirects.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/تحويلات محمية حماية كاملة غير محددة"

ACTIONS = {
    'protect': 'حماية',
    'modify': 'تعديل الحماية',
    'unprotect': 'إزالة الحماية',
    'move_prot': 'نقل الحماية',
}


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def redirect_link(row, result, index):
    return decode(row['Redirect'])


def protector_link(row, result, index):
    name = decode(row['Protector'])
    if not name:
        return ''
    return f"[[مستخدم:{name}|{name}]]"


def timestamp(row, result, index):
    return decode(row['Timestamp'])


def action(row, result, index):
    value = decode(row['Action'])
    return ACTIONS.get(value, value)


def reason(row, result, index):
    return decode(row['Reason'])


columns = [
    ("التحويلة", None, redirect_link),
    ("الحامي", None, protector_link),
    ("التاريخ", None, timestamp),
    ("الإجراء", None, action),
    ("السبب", None, reason),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
