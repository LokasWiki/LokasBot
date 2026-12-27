import logging
import traceback

import pywikibot
from pywikibot import pagegenerators


from core.utils.helpers import check_status, save_page_skipping_locked, is_abuse_filter_disallowed
from tasks.maintenance.module import Pipeline,PipelineTasks,clean_summary,TASK_SUMMARY

site = pywikibot.Site()

list_of_pages = []

categories_names = [
    "تصنيف:صفحة تستعمل قالب بوابة من دون شريط",
    "تصنيف:صفحات_تحتوي_بوابات_مكررة_باستخدام_قالب_بوابة",
    "تصنيف:مقالات_تحتوي_بوابات_مكررة"
]

for cat in categories_names:
    cat_obj = pywikibot.Category(site, cat)
    gen = pagegenerators.CategorizedPageGenerator(category=cat_obj,namespaces=[0])
    for page in gen:
        try:
            if page.exists() and (not page.isRedirectPage()):
                text = page.text
                pipeline = Pipeline(page, text, TASK_SUMMARY, PipelineTasks.portals_merge_steps, PipelineTasks.extra_steps)
                processed_text, processed_summary = pipeline.process()
                # write processed text back to the page
                if pipeline.hasChange() and check_status("مستخدم:LokasBot/إيقاف مهمة صيانة المقالات"):
                    print("start save " + page.title())
                    save_page_skipping_locked(page, processed_text, clean_summary(processed_summary))
                else:
                    print("page not changed " + page.title())

        except Exception as e:
            if is_abuse_filter_disallowed(e):
                logging.warning(f"Page [[{page.title()}]] blocked by AbuseFilter; skipping.")
            else:
                logging.error(f"An error occurred while processing: {e}")
                logging.exception(e)
