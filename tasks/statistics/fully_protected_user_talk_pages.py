from tasks.statistics.module import UpdatePage, ArticleTables

# Adapted from enwiki [[Wikipedia:Database reports/Fully protected user talk pages]].
# Lists user talk pages that currently have full edit protection, with the latest
# protection log entry.
query = """WITH items AS (
    SELECT page_title, log_timestamp, comment_text, actor_name, pr_expiry
    FROM page
    JOIN page_restrictions ON page_id = pr_page
        AND pr_type = 'edit'
        AND pr_level = 'sysop'
    LEFT JOIN logging_logindex ON log_namespace = page_namespace
        AND log_title = page_title
        AND log_type = 'protect'
        AND log_action != 'move_prot'
    LEFT JOIN comment_logging ON log_comment_id = comment_id
    LEFT JOIN actor_logging ON log_actor = actor_id
    WHERE page_namespace = 3
)
SELECT
    t1.page_title AS page,
    t1.actor_name AS protector,
    DATE_FORMAT(t1.log_timestamp, '%Y-%m-%d') AS date,
    t1.pr_expiry AS expiry,
    t1.comment_text AS reason
FROM items t1
LEFT JOIN items t2
    ON t1.page_title = t2.page_title
    AND t1.log_timestamp < t2.log_timestamp
WHERE t2.log_timestamp IS NULL
ORDER BY t1.page_title
LIMIT 5000;"""
file_path = 'stub/fully_protected_user_talk_pages.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/صفحات نقاش مستخدمين محمية حماية كاملة"


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def page_link(row, result, idx):
    title = decode(row['page'])
    label = title.replace('_', ' ')
    return f"[[نقاش المستخدم:{title}|{label}]]"


def protector_link(row, result, idx):
    name = decode(row['protector'])
    if not name:
        return ''
    return f"[[مستخدم:{name}|{name}]]"


def date_value(row, result, idx):
    return decode(row['date'])


def expiry_value(row, result, idx):
    value = decode(row['expiry'])
    if value in ('', 'infinity'):
        return 'دائم'
    return value[:10]


def reason_value(row, result, idx):
    return decode(row['reason']).replace('{{', '&#123;&#123;')


columns = [
    ("صفحة النقاش", None, page_link),
    ("الحامي", None, protector_link),
    ("تاريخ الحماية", None, date_value),
    ("انتهاء الحماية", None, expiry_value),
    ("السبب", None, reason_value),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
