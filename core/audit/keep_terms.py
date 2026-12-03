"""Words a translation keeps in English, so they do not count as "untranslated text" (SK, 2026-11-12; rules of the
blog translation agent: product and brand names, file formats and abbreviations, platforms, code, URLs and paths
stay as they are).

`translatable_words(text, host, extra)` returns the Latin words left after removing those; the untranslated checks
(crawl title/description_untranslated, repo post_text_untranslated) flag a value only when at least MIN_WORDS remain.
Brand names are recognised by shape (Brand.Product, optionally "for <platform>" / "via <platform>"), never by name,
so this module stays tenant-neutral; a tenant can add its own terms (`audit.translation.keep_terms`, regexes).
"""

from __future__ import annotations

import re

MIN_WORDS = 3
# Brand.Product[.Sub] with an optional "for .NET", "for Python via .NET", "for Node.js via Java" tail
PRODUCT = re.compile(r"\b[A-Z][A-Za-z0-9]*\.[A-Z][A-Za-z0-9]*(?:\.[A-Za-z0-9]+)*"
                     r"(?:\s+for\s+[.\w#+-]+(?:\s+via\s+[.\w#+-]+)?)?")
URL_OR_PATH = re.compile(r"https?://\S+|\S*/\S*|\S+\.(?:md|html?|xml|json|ya?ml)\b")
CODE = re.compile(r"`[^`]*`")
ABBREVIATION = re.compile(r"\b[A-Z0-9][A-Z0-9#+.-]*[A-Z0-9#+]\b")  # PDF, REST, API, XLSX, C#, C++, HTML5
PLATFORMS = {"net", "java", "python", "node", "js", "javascript", "typescript", "php", "go", "golang", "ruby",
             "swift", "kotlin", "android", "ios", "linux", "windows", "macos", "docker", "excel", "word",
             "powerpoint", "outlook", "visio", "markdown", "cloud", "sdk", "sdks", "api", "apis", "rest"}
WORD = re.compile(r"[A-Za-z]{2,}")
OTHER_SCRIPT = re.compile(r"[^\W\d_A-Za-z]+")  # letters outside A-Z
CJK = re.compile(r"[\u0e00-\u0e7f\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]")


def translatable_words(text: str, host: str = "", extra: list[str] | None = None) -> list[str]:
    for rx in [CODE, URL_OR_PATH, PRODUCT, *(re.compile(x) for x in extra or [])]:
        text = rx.sub(" ", text)
    text = ABBREVIATION.sub(" ", text)
    skip = PLATFORMS | {w.lower() for w in host.split(".") if w}
    return [w for w in WORD.findall(text) if w.lower() not in skip]


def looks_untranslated(value: str, host: str = "", extra: list[str] | None = None) -> bool:
    """True when the value has at least MIN_WORDS words a translation should have translated."""
    return len(translatable_words(value, host, extra)) >= MIN_WORDS


def keyword_list(text: str, host: str = "") -> bool:
    """True when a title is a string of keywords (formats, platforms, abbreviations) instead of a phrase: at least
    6 such terms and at least 3 of them per other word, e.g. 'DOC PDF PPT Excel Conversion REST APIs: C# .NET
    Python Java' (10 terms, 1 word). A tutorial title such as 'Convert PDF to DOCX in C# .NET using REST API'
    (6 terms, 4 words) is not one (Shoaib Khan, 3 Dec 2026: "write a proper title", "flag it")."""
    terms = len(ABBREVIATION.findall(text))
    rest = ABBREVIATION.sub(" ", text)
    words = WORD.findall(rest)
    skip = {w.lower() for w in host.split(".") if w}
    terms += sum(1 for w in words if w.lower() in PLATFORMS)
    others = len([w for w in words if w.lower() not in PLATFORMS and w.lower() not in skip])
    # other scripts are words too: CJK has no spaces, so two characters count as one word (3 Dec 2026: a Chinese
    # post title was flagged because only Latin words counted)
    for run in OTHER_SCRIPT.findall(rest):
        others += max(1, len(run) // 2) if CJK.match(run) else 1
    return terms >= 6 and terms >= 3 * max(1, others)
