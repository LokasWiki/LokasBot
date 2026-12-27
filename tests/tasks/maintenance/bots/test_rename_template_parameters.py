from tasks.maintenance.bots.rename_template_parameters import RenameTemplateParameters


def make_bot(text, templates):
    bot = RenameTemplateParameters.__new__(RenameTemplateParameters)
    bot.page = None
    bot.text = text
    bot.summary = ""
    bot.templates = templates
    return bot


def test_renames_multiple_parameters_in_one_template():
    bot = make_bot(
        "{{معلومات|old1=abcdefghij|old2=klmnopqrst}}",
        [["معلومات", [["old1", "new1"], ["old2", "new2"]]]],
    )
    bot.fix()
    assert "new1=abcdefghij" in bot.text
    assert "new2=klmnopqrst" in bot.text
    assert "old1=" not in bot.text
    assert "old2=" not in bot.text


def test_renames_repeated_and_nested_templates():
    bot = make_bot(
        "{{معلومات|old1=abcdefghij}} "
        "{{معلومات|x=1|old1=klmnopqrst|nested={{معلومات|old1=zzzzzzzzzz}}}}",
        [["معلومات", [["old1", "new1"]]]],
    )
    bot.fix()
    assert bot.text.count("new1=") == 3
    assert "old1=" not in bot.text


def test_short_values_are_untouched():
    bot = make_bot(
        "{{معلومات|old1=short}}",
        [["معلومات", [["old1", "new1"]]]],
    )
    bot.fix()
    assert bot.text == "{{معلومات|old1=short}}"
