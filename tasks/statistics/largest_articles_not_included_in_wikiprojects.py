from tasks.statistics.module import UpdatePage, ArticleTables, index

# Ported from enwiki [[Wikipedia:Database reports/Largest articles not included in WikiProjects]].
# 9587854 is the arwiki main page id (equivalent to enwiki's 15580374 exclusion).
query = """WITH target_cat AS (
    SELECT lt_id
    FROM linktarget
    WHERE lt_namespace = 14
      AND lt_title = 'Redirects_from_remote_talk_pages'
),
excluded_projects AS (
    SELECT pap_project_id
    FROM page_assessments_projects
    WHERE pap_project_title IN ('Articles for creation', 'Project-independent assessment')
),
top_candidates AS (
    SELECT STRAIGHT_JOIN
        p.page_id,
        p.page_title AS Article,
        p.page_len AS PageSize,
        CASE
            WHEN talk.page_id IS NULL OR rd.rd_from IS NOT NULL THEN 'Missing Talk'
            ELSE 'No Listed WikiProjects'
        END AS `Status`
    FROM page p
    -- Step 1: Link to the talk page and redirect tables once
    LEFT JOIN page talk ON talk.page_title = p.page_title AND talk.page_namespace = 1
    LEFT JOIN redirect rd ON rd.rd_from = talk.page_id
    LEFT JOIN page_props pp ON pp.pp_page = p.page_id AND pp.pp_propname = 'disambiguation'
    WHERE
        p.page_id <> 9587854 -- exclude الصفحة الرئيسية
        AND p.page_namespace = 0
        AND p.page_is_redirect = 0
        AND pp.pp_page IS NULL
        -- Step 2: Combine the filter logic so the engine checks everything in one pass
        AND (
            -- Condition for 'Missing Talk'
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
            -- Condition for 'No Listed WikiProjects'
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
        p.page_len DESC
    LIMIT 500
)
SELECT
    Article,
    PageSize AS `Size (bytes)`,
    DATE_FORMAT(
        (
            SELECT rev_timestamp
            FROM revision
            WHERE rev_page = top_candidates.page_id
              AND rev_parent_id = 0
            ORDER BY rev_timestamp ASC
            LIMIT 1
        ),
        '%Y-%m-%d'
    ) AS `Create Date`,
    `Status`
FROM top_candidates
ORDER BY PageSize DESC;"""
file_path = 'stub/largest_articles_not_included_in_wikiprojects.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/أكبر المقالات غير المندرجة في مشاريع ويكي"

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


def size(row, result, index):
    return str(int(row['Size (bytes)']))


def create_date(row, result, index):
    return decode(row['Create Date'])


def status(row, result, index):
    value = decode(row['Status'])
    return STATUS_LABELS.get(value, value)


columns = [
    ("المقالة", None, article_link),
    ("الحجم (بايت)", None, size),
    ("تاريخ الإنشاء", None, create_date),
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
