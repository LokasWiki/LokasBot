from tasks.statistics.module import UpdatePage, ArticleTables, index

# SQL ported from enwiki [[Wikipedia:Database reports/Uncategorized templates]].
# The 20 tracking categories with Arabic interlanguage links were replaced
# with their arwiki category titles; en-only tracking categories remain as
# harmless exclusions. Navbox module keeps its linktarget title on arwiki.
query = """SELECT page_title, MAX(CASE WHEN lt_id IS NOT NULL THEN 'Yes' ELSE '' END) as Navbox
FROM page
LEFT JOIN templatelinks ON page_id=tl_from AND tl_from_namespace=10
LEFT JOIN linktarget ON tl_target_id=lt_id AND lt_namespace=828 AND lt_title='Navbox'
WHERE page_namespace=10
AND page_is_redirect=0
AND page_title NOT LIKE '%/%'
AND page_title NOT IN ('DatBot_filters', -- an oddball
                       'Did_you_know') -- local consensus that the page does not need documentation or categories
AND NOT EXISTS
  (SELECT 1
   FROM categorylinks
   JOIN linktarget ON lt_id = cl_target_id
   WHERE cl_from = page_id
     AND lt_namespace = 14
     AND lt_title NOT IN ('Article_message_templates_with_missing_parameters',
                          'صناديق_رسائل_ملفات',
                          'Flag_icons_missing_country_data_templates',
                          'Intricate_templates',
                          'مقالات_تستند_على_ويكي_بيانات',
                          'قوالب_تستند_على_وحدات_لوا',
                          'Navbox_orphans',
                          'صناديق_تصفح_ذات_خلفيات_ملونة',
                          'Navboxes_using_borders',
                          'صناديق_تصفح_بلا_لوائح_مسطحة',
                          'صفحات_غير_مفهرسة',
                          'مقالات_قيد_التطوير',
                          'صفحات_ترصدها_بوتات_ويكيبيديا',
                          'Pages_that_use_sub-references',
                          'Pages_transcluding_nonexistent_sections',
                          'Pages_using_gadget_Calculator',
                          'Pages_using_gadget_ImageStackPopup',
                          'Pages_using_gadget_Vivarium',
                          'Pages_using_gadget_WikiMiniAtlas',
                          'Pages_using_multiple_image_with_auto_scaled_images',
                          'Pages_using_sidebar_with_the_child_parameter',
                          'Pages_using_sports_table_with_possibly_ignored_parameters',
                          'Pages_using_Template:Background_color_with_invalid_color_combination',
                          'Pages_using_the_EasyTimeline_extension',
                          'Pages_using_the_Graph_extension',
                          'Pages_using_the_Kartographer_extension',
                          'Pages_using_the_Phonos_extension',
                          'Pages_using_the_Score_extension',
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
                          'Pages_with_timeline_metadata',
                          'Potentially_illegible_navboxes',
                          'Sidebars_with_styles_needing_conversion',
                          'قوالب_رسائل_بذرة_بحاجة_لاهتمام',
                          'صفحات_توثيق_قالب',
                          'قوالب_تستند_على_وحدة_String',
                          'Templates_generating_hAudio_microformats',
                          'Templates_including_undated_clean-up_tags',
                          'Templates_needing_substitution_checking',
                          'Templates_that_are_not_mobile_friendly',
                          'Templates_using_Automatic_category_TOC',
                          'قوالب_تستخدم_بيانات_من_ويكي_بيانات',
                          'قوالب_تستخدم_قالب_بيانات_القالب',
                          'Templates_using_TemplateStyles',
                          'Templates_using_Toolforge',
                          'Templates_using_under-protected_Lua_modules',
                          'Templates_with_crude_or_incomplete_TemplateData',
                          'Templates_with_missing_or_incorrect_documentation',
                          'Userboxes_with_insufficient_color_contrast',
                          'أشرطة_مشروع_ويكي_بأخطاء_في_التنسيق',
                          'WikiProject_banners_without_banner_shells',
                          'Wikipedia_extended-confirmed-protected_pages',
                          'Wikipedia_extended-confirmed-protected_templates',
                          'Wikipedia_fully_protected_templates',
                          'Wikipedia_move-protected_templates',
                          'Wikipedia_never-substituted_templates',
                          'قوالب_محمية_جزئيا',
                          'قوالب_تنسخ',
                          'Wikipedia_template-protected_templates',
                          'قوالب_ويكيبيديا',
                          'قوالب_ويكيبيديا_تنسخ_تلقائيا')
  )
GROUP BY page_title
LIMIT 1000;"""
file_path = 'stub/uncategorized_templates.txt'
page_name = "ويكيبيديا:تقارير قاعدة البيانات/قوالب غير مصنفة"


def decode(value):
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return value.decode('utf-8')
    return str(value)


def template_link(row, result, index):
    return f"[[قالب:{decode(row['page_title'])}]]"


def navbox_status(row, result, index):
    return 'نعم' if decode(row['Navbox']) == 'Yes' else ''


columns = [
    ("الرقم", None, index),
    ("القالب", None, template_link),
    ("صندوق تصفح", None, navbox_status),
]


def main(*args: str) -> int:
    tables = ArticleTables()
    tables.add_table("main_table", columns)

    updater = UpdatePage(query, file_path, page_name, tables)
    updater.update()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
