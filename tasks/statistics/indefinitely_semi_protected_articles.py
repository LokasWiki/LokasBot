from tasks.statistics.module import UpdatePage, ArticleTables

# SQL ported from enwiki [[Wikipedia:Database reports/Indefinitely semi-protected articles]].
query = """WITH items AS (
    SELECT page_title, log_timestamp, comment_text, actor_name
    FROM page
    JOIN page_restrictions ON page_id = pr_page
        AND pr_type = 'edit'
        AND pr_level = 'autoconfirmed'
        AND pr_expiry = 'infinity'
    LEFT JOIN logging_logindex ON log_namespace = page_namespace
        AND log_title = page_title
        AND log_type = 'protect'
        AND log_action != 'move_prot'
    LEFT JOIN comment_logging ON log_comment_id = comment_id
    LEFT JOIN actor_logging ON log_actor = actor_id
    WHERE page_namespace = 0
      AND page_is_redirect = 0
)
SELECT
    t1.page_title AS article,
    t1.actor_name AS protector,
    DATE_FORMAT(t1.log_timestamp, '%Y-%m-%d') AS date,
    t1.comment_text AS reason
FROM items t1
LEFT JOIN items t2
    ON t1.page_title = t2.page_title
    AND t1.log_timestamp < t2.log_timestamp
WHERE t2.log_timestamp IS NULL
ORDER BY t1.page_title
LIMIT 5000;"""
file_path = 'stub/indefinitely_semi_protected_articles.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/مقالات محمية حماية جزئية غير محددة"


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def article_link(row, result, idx):
    title = decode(row['article'])
    label = title.replace('_', ' ')
    return f"[[{title}|{label}]]"


def protector_link(row, result, idx):
    name = decode(row['protector'])
    if not name:
        return ''
    return f"[[مستخدم:{name}|{name}]]"


def date_value(row, result, idx):
    return decode(row['date'])


def reason_value(row, result, idx):
    reason = decode(row['reason'])
    return reason.replace('{{', '&#123;&#123;')


columns = [
    ("المقالة", None, article_link),
    ("الحامي", None, protector_link),
    ("التاريخ", None, date_value),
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
