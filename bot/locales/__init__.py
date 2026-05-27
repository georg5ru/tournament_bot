from bot.locales import en, ru

LOCALES = {"ru": ru.TEXTS, "en": en.TEXTS}


def t(lang: str, key: str, **kwargs) -> str:
    texts = LOCALES.get(lang, LOCALES["ru"])
    template = texts.get(key, LOCALES["ru"].get(key, key))
    return template.format(**kwargs) if kwargs else template
