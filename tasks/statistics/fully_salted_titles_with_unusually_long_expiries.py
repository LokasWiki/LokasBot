from tasks.statistics.module import UpdatePage, ArticleTables, index as row_number

# Ported from enwiki [[Wikipedia:Database reports/Fully salted titles with unusually long expiries]].
query = """SELECT
    ROW_NUMBER() OVER(ORDER BY (SELECT 1)) AS `No.`,
    pt_title AS page,
    user_name AS protecting_admin,
    DATE_FORMAT(pt_timestamp, '%Y-%m-%d') AS date_protected,
    DATE_FORMAT(pt_expiry, '%Y-%m-%d') AS date_expiry,
    comment_text AS reason,
    pt_namespace AS ns
FROM protected_titles
JOIN comment_protected_titles ON comment_id = pt_reason_id
JOIN user ON user_id = pt_user
WHERE pt_expiry >= DATE_FORMAT(NOW() + INTERVAL 1 YEAR, '%Y%m%d%H%i%S')
  AND pt_expiry != 'infinity'
  AND pt_create_perm = 'sysop'
ORDER BY pt_expiry DESC
LIMIT 1000;"""
file_path = 'stub/fully_salted_titles_with_unusually_long_expiries.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/عناوين محمية لفترات طويلة بشكل غير معتاد"


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def page_link(row, result, idx):
    ns = int(row['ns'])
    title = decode(row['page'])
    label = title.replace('_', ' ')
    if ns == 0:
        return f"[[{title}|{label}]]"
    return f"[[{{{{ns:{ns}}}}}:{title}|{label}]]"


def admin_link(row, result, idx):
    name = decode(row['protecting_admin'])
    return f"[[مستخدم:{name}|{name}]]"


def date_value(row, result, idx):
    return decode(row['date_protected'])


def expiry_value(row, result, idx):
    return decode(row['date_expiry'])


def reason_value(row, result, idx):
    reason = decode(row['reason'])
    return reason.replace('{{', '&#123;&#123;')


columns = [
    ("رقم", None, row_number),
    ("العنوان", None, page_link),
    ("الإداري الحامي", None, admin_link),
    ("تاريخ الحماية", None, date_value),
    ("تاريخ انتهاء الحماية", None, expiry_value),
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
