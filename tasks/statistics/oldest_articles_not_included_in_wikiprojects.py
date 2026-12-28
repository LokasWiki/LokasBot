from tasks.statistics.module import UpdatePage, ArticleTables, index

# Ported from enwiki [[Wikipedia:Database reports/Oldest articles not included in WikiProjects]].
# Arabic-linked tracking categories:
#   All set index articles -> جميع مقالات المجموعات المفهرسة
#   Wikipedia interwiki soft redirects -> تحويلات وصلات إنترويكي اللينة
# All redirects for discussion has no Arabic interlanguage link; its enwiki name
# is harmless (no such target on arwiki). 9587854 is the arwiki main page id.
query = """WITH target_cat AS (
    SELECT lt_id
    FROM linktarget
    WHERE lt_namespace = 14
      AND lt_title = 'Redirects_from_remote_talk_pages'
),
excluded_cats AS (
    SELECT lt_id
    FROM linktarget
    WHERE lt_namespace = 14
      AND lt_title IN (
          'جميع_مقالات_المجموعات_المفهرسة',
          'تحويلات_وصلات_إنترويكي_اللينة',
          'All_redirects_for_discussion'
      )
    UNION
    -- Subcategories of the Arabic soft-redirect tracking category
    SELECT lt_child.lt_id
    FROM page AS p_subcat
    JOIN categorylinks AS cl_subcat ON cl_subcat.cl_from = p_subcat.page_id
    JOIN linktarget AS lt_parent ON lt_parent.lt_id = cl_subcat.cl_target_id
    JOIN linktarget AS lt_child ON lt_child.lt_namespace = 14 AND lt_child.lt_title = p_subcat.page_title
    WHERE p_subcat.page_namespace = 14
      AND lt_parent.lt_namespace = 14
      AND lt_parent.lt_title = 'تحويلات_وصلات_إنترويكي_اللينة'
),
excluded_projects AS (
    SELECT pap_project_id
    FROM page_assessments_projects
    WHERE pap_project_title IN ('Articles for creation', 'Project-independent assessment')
),
oldest_candidates AS (
    SELECT STRAIGHT_JOIN
        p.page_id,
        p.page_title AS Article,
        p.page_len AS PageSize,
        CASE
            WHEN talk.page_id IS NULL OR rd.rd_from IS NOT NULL THEN 'Missing Talk'
            ELSE 'No Listed WikiProjects'
        END AS `Status`
    FROM page p
    LEFT JOIN page talk ON talk.page_title = p.page_title AND talk.page_namespace = 1
    LEFT JOIN redirect rd ON rd.rd_from = talk.page_id
    LEFT JOIN page_props pp ON pp.pp_page = p.page_id AND pp.pp_propname = 'disambiguation'
    WHERE
        p.page_id <> 9587854 -- exclude الصفحة الرئيسية
        AND p.page_namespace = 0
        AND p.page_is_redirect = 0
        AND pp.pp_page IS NULL
        AND NOT EXISTS (
            SELECT 1
            FROM categorylinks cl_excl
            WHERE cl_excl.cl_from = p.page_id
              AND cl_excl.cl_target_id IN (SELECT lt_id FROM excluded_cats)
        )
        AND (
            talk.page_id IS NULL
            OR (
                rd.rd_from IS NOT NULL
                AND NOT EXISTS (
                    SELECT 1
                    FROM categorylinks cl
                    WHERE cl.cl_from = talk.page_id
                      AND cl.cl_target_id IN (SELECT lt_id FROM target_cat)
                )
            )
            OR (
                rd.rd_from IS NULL
                AND NOT EXISTS (
                    SELECT 1
                    FROM page_assessments pa
                    WHERE pa.pa_page_id = p.page_id
                      AND pa.pa_project_id NOT IN (SELECT pap_project_id FROM excluded_projects)
                )
            )
        )
    ORDER BY
        p.page_id ASC
    LIMIT 500
)
SELECT
    Article,
    DATE_FORMAT(
        (
            SELECT rev_timestamp
            FROM revision
            WHERE rev_page = oldest_candidates.page_id
              AND rev_parent_id = 0
            ORDER BY rev_timestamp ASC
            LIMIT 1
        ),
        '%Y-%m-%d'
    ) AS `Create Date`,
    PageSize AS `Size (bytes)`,
    `Status`
FROM oldest_candidates
ORDER BY `Create Date` ASC, `Size (bytes)` DESC;"""
file_path = 'stub/oldest_articles_not_included_in_wikiprojects.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/أقدم المقالات غير المندرجة في مشاريع ويكي"

STATUS_LABELS = {
    'Missing Talk': 'صفحة النقاش مفقودة',
    'No Listed WikiProjects': 'لا توجد مشاريع ويكي مدرجة',
}


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def article_link(row, result, index):
    return f"[[{decode(row['Article'])}]]"


def create_date(row, result, index):
    return decode(row['Create Date'])


def size(row, result, index):
    return str(int(row['Size (bytes)']))


def status(row, result, index):
    value = decode(row['Status'])
    return STATUS_LABELS.get(value, value)


columns = [
    ("المقالة", None, article_link),
    ("تاريخ الإنشاء", None, create_date),
    ("الحجم (بايت)", None, size),
    ("الحالة", None, status),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
