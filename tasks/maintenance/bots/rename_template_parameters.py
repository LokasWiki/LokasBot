import copy
import json
import logging
import os

from core.utils.file import File
from core.utils.helpers import prepare_str
import wikitextparser as wtp

try:
    from wikitextparser._wikitext import DeadIndexError
except ImportError:  # pragma: no cover - older/newer wikitextparser
    class DeadIndexError(Exception):
        pass


def replace_to(searched_list, arg, template):
    my_arg = None
    for need_arg in searched_list:
        if template.has_arg(need_arg.strip().lower()):
            tem_arg = copy.deepcopy(template.get_arg(need_arg.strip().lower()))
            if len(tem_arg.value) >= 10:
                template.del_arg(need_arg.strip().lower())
                my_arg = tem_arg

    if my_arg is not None:
        template.set_arg(arg.strip().lower(), my_arg.value.strip())
    return template


class RenameTemplateParameters:
    def __init__(self, page, text, summary):
        self.page = page
        self.text = text
        self.summary = summary
        home_path = os.path.expanduser("~")
        file = File(script_dir=home_path)
        file_path = prepare_str('rename_template_parameters.txt')
        file.set_stub_path(file_path)
        file.get_json_content()
        self.templates = json.loads(file.contents)

    def __call__(self):

        temp_text = self.text
        self.fix()
        if temp_text != self.text:
            self.summary += "، تعريب"
        return self.text, self.summary

    def fix(self):
        text = self.text
        for need_template in self.templates:
            template_name = prepare_str(need_template[0])
            for saved_new_parameter in need_template[1]:
                try:
                    from_str = saved_new_parameter[0]
                    to_str = saved_new_parameter[1]
                except (TypeError, IndexError):
                    continue
                # Re-parse for every replacement: mutating a template in a
                # parsed wikitext tree can invalidate spans of the remaining
                # template objects and raise DeadIndexError on later passes.
                while True:
                    parsed = wtp.parse(text)
                    changed = False
                    for template in parsed.templates:
                        try:
                            if prepare_str(template.name) != template_name:
                                continue
                            old_template = str(template)
                            local = wtp.parse(old_template).templates[0]
                            new_template = str(
                                replace_to([from_str], to_str, local))
                        except DeadIndexError:
                            continue
                        except Exception as e:
                            logging.warning(
                                f"Skipping template parameter rename: {e}")
                            continue
                        if new_template != old_template:
                            text = text.replace(old_template, new_template)
                            changed = True
                            break
                    if not changed:
                        break

        self.text = text
