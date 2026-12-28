from tasks.statistics.module import UpdatePage, ArticleTables, index

# Ported from enwiki [[Wikipedia:Database reports/Largest unassessed articles]].
# arwiki's page_assessments_projects has Arabic titles and no
# 'Articles for creation' / 'Project-independent assessment' entries.
query = """WITH pa_summary AS
(
    SELECT
        pa_page_id,
        MAX(CASE WHEN pa_project_id = 15954 THEN 1 ELSE 0 END) AS has_shell_class,
        COUNT(*) AS total_assessments
    FROM page_assessments
    GROUP BY pa_page_id
),
main_query AS
(
SELECT
    page.page_id,
    page.page_title AS Article,
    page.page_len AS PageSize,
    (
        SELECT rev_timestamp
        FROM revision
        WHERE rev_page = page.page_id AND rev_parent_id = 0
        ORDER BY rev_timestamp ASC
        LIMIT 1
    ) AS CreateTimestamp
FROM page
JOIN pa_summary
    ON pa_summary.pa_page_id = page.page_id
LEFT JOIN page_props
    ON page_props.pp_page = page.page_id
    AND page_props.pp_propname = 'disambiguation'
WHERE page.page_namespace = 0
    AND page.page_is_redirect = 0
    AND pa_summary.has_shell_class = 0
    AND page_props.pp_page IS NULL
ORDER BY page.page_len DESC
LIMIT 500
)
SELECT
    main_query.Article,
    main_query.PageSize AS `Size (bytes)`,
    DATE_FORMAT(main_query.CreateTimestamp, '%Y-%m-%d') AS `Create Date`,
    (
        SELECT COUNT(DISTINCT pa.pa_project_id)
        FROM page_assessments pa
        JOIN page_assessments_projects papp
            ON papp.pap_project_id = pa.pa_project_id
        WHERE pa.pa_page_id = main_query.page_id
            AND papp.pap_project_title NOT IN ('Articles for creation', 'Project-independent assessment')
    ) AS `Number of WikiProjects`
FROM main_query;"""
file_path = 'stub/largest_unassessed_articles.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/أكبر المقالات غير المقيَّمة"


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def article_link(row, result, index):
    return f"[[{decode(row['Article'])}]]"


def size(row, result, index):
    return str(int(row['Size (bytes)']))


def create_date(row, result, index):
    return decode(row['Create Date'])


def wiki_projects_count(row, result, index):
    return str(int(row['Number of WikiProjects']))


columns = [
    ("المقالة", None, article_link),
    ("الحجم (بايت)", None, size),
    ("تاريخ الإنشاء", None, create_date),
    ("عدد مشاريع الويكي", None, wiki_projects_count),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
