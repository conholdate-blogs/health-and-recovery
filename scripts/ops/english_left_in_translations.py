"""List translated posts whose title, seoTitle or description is still English (read-only).

Usage: .venv/bin/python scripts/ops/english_left_in_translations.py <blog repo>
Output (tab-separated): field, kind, language, post folder, text. Kinds: "same" (equals the English text), "noscript"
(no letter of the language's own script), "partly" (an English piece such as "HTML to PDF" or "Convert" is left),
"mistranslated" (Markdown as a price reduction, Word to MD as a doctor, PDF as a defence force, or a typo like JPT).
"""
import collections
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from scripts.ops.seo_title_copied import front_matter  # noqa: E402

ARABIC, CYRILLIC, HAN = "؀-ۿ", "Ѐ-ӿ", "一-鿿"
SCRIPTS = {
    "ar": ARABIC, "fa": ARABIC, "ru": CYRILLIC, "uk": CYRILLIC, "zh": HAN, "zh-tw": HAN, "zh-hant": HAN,
    "he": "֐-׿", "el": "Ͱ-Ͽ", "ka": "Ⴀ-ჿ", "th": "฀-๿",
    "ko": "가-힯", "ja": "぀-ヿ" + HAN,
}
# "X to Y" between two names; Danish "to" (two) never stands between capitalised format names.
PARTLY = re.compile(r"\b[A-Z][\w/#+.]* to [A-Z]|\b(?:Convert|Converting|Converter|Extract|How to|Merge|Split) [A-Z]")
KEPT = re.compile(r"Convert API|Aspose\.\S+ Convert|Mail Merge|Sammenlign to")
PORTUGUESE = re.compile(r"\bConverter\b")
MISTRANSLATED = re.compile(
    r"доктор\w* медиц|уценк|уцінк|rebajas|[Rr]emarcação|تخفيض السعر|قوات الدفاع الشعبي|شجار|医師へ|"
    r"\\\\\"|\b(?:JPT|JGP|DPF|JSOn|HTMl)\b|[jJ]ğeg")


def norm(text) -> str:
    return re.sub(r"\W+", " ", str(text or "")).strip().lower()


def main(repo: Path) -> None:
    counts, total, content = collections.Counter(), 0, repo / "content"
    for english in sorted(content.rglob("index.md")):
        translations = sorted(english.parent.glob("index.*.md"))
        source = front_matter(english) if translations else {}
        for path in translations:
            total += 1
            lang, meta = path.name[6:-3], front_matter(path)
            for field in ("title", "seoTitle", "description"):
                text = str(meta.get(field) or "")
                if not text:
                    continue
                same = norm(text) == norm(source.get(field))
                own = PORTUGUESE.sub("", text) if lang == "pt" else text
                kind = ("same" if same
                        else "noscript" if lang in SCRIPTS and not re.search(f"[{SCRIPTS[lang]}]", text)
                        else "mistranslated" if MISTRANSLATED.search(text)
                        else "partly" if PARTLY.search(KEPT.sub("", own)) else "")
                if kind:
                    counts[f"{field} {kind}"] += 1
                    print(field, kind, lang, path.parent.relative_to(content), text, sep="\t")
    print(f"{total} translations, English left: {dict(counts)}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
