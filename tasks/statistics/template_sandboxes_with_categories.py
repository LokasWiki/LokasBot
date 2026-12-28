from tasks.statistics.module import UpdatePage, ArticleTables, index

# SQL ported from enwiki [[Wikipedia:Database reports/Template sandboxes with categories]].
# The 15 tracking categories with Arabic interlanguage links were replaced with
# their arwiki category titles; en-only tracking categories remain harmless.
query = """SELECT page_title
FROM page
WHERE page_namespace = 10
  AND page_is_redirect = 0
  AND page_title LIKE '%/%sandbox%'
  AND NOT EXISTS
    (SELECT 1
     FROM categorylinks
     JOIN linktarget ON lt_id = cl_target_id
     WHERE cl_from = page_id
       -- no point checking lt_namespace, this won't be indexed anyway
       AND lt_title NOT IN
         ('Article_message_templates_with_missing_parameters',
          'صناديق_رسائل_ملفات',
          'Intricate_templates',
          'مقالات_تستند_على_ويكي_بيانات',
          'قوالب_تستند_على_وحدات_لوا',
          'Navbox_orphans',
          'صناديق_تصفح_ذات_خلفيات_ملونة',
          'Navboxes_using_borders',
          'صناديق_تصفح_بلا_لوائح_مسطحة',
          'صفحات_غير_مفهرسة',
          'مقالات_قيد_التطوير',
          'Pages_transcluding_nonexistent_sections',
          'Pages_using_gadget_Calculator',
          'Pages_using_gadget_ImageStackPopup',
          'Pages_using_gadget_Vivarium',
          'Pages_using_gadget_WikiMiniAtlas',
          'Pages_using_Template:Background_color_with_invalid_color_combination',
          'Pages_using_the_EasyTimeline_extension',
          'Pages_using_the_Graph_extension',
          'Pages_using_the_Kartographer_extension',
          'Pages_using_the_Phonos_extension',
          'Pages_using_the_WikiHiero_extension',
          'Pages_with_broken_maps',
          'Pages_with_broken_reference_names',
          'Pages_with_disabled_graphs',
          'Pages_with_disallowed_DISPLAYTITLE_modifications',
          'صفحات_تحوي_وصلات_ملفات_معطوبة',
          'Pages_with_non-numeric_formatnum_arguments',
          'Pages_with_parser_function_time_errors',
          'Pages_with_Phonos_rendering_errors',
          'Pages_with_reference_errors',
          'صفحات_بها_أخطاء_في_البرنامج_النصي',
          'Potentially_illegible_navboxes',
          'Sidebars_with_styles_needing_conversion',
          'صفحات_توثيق_قالب',
          'Templates_generating_hAudio_microformats',
          'Templates_needing_substitution_checking',
          'Templates_that_are_not_mobile_friendly',
          'قوالب_تستخدم_بيانات_من_ويكي_بيانات',
          'قوالب_تستخدم_قالب_بيانات_القالب',
          'Templates_using_TemplateStyles',
          'Templates_using_Toolforge',
          'Templates_using_under-protected_Lua_modules',
          'Templates_with_missing_or_incorrect_documentation',
          'Userboxes_with_insufficient_color_contrast',
          'Wikipedia_extended-confirmed-protected_templates',
          'Wikipedia_fully_protected_templates',
          'Wikipedia_move-protected_templates',
          'قوالب_محمية_جزئيا',
          'قوالب_تنسخ',
          'Wikipedia_template-protected_templates',
          'قوالب_ويكيبيديا_تنسخ_تلقائيا'
    ))
GROUP BY page_title
LIMIT 2000;"""
file_path = 'stub/template_sandboxes_with_categories.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/ملاعب القوالب المصنفة"


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def template_link(row, result, index):
    return f"[[قالب:{decode(row['page_title'])}]]"


columns = [
    ("الرقم", None, index),
    ("القالب", None, template_link),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
