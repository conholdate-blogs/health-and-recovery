"""List translated posts whose title, seoTitle or description is still English (read-only).

Usage: .venv/bin/python scripts/ops/english_left_in_translations.py <blog repo>
Output (tab-separated): field, "same" (equals the English text) or "noscript" (no letter of the language's own
script), language, post folder, text. Half-translated texts are not found.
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
                if same or (lang in SCRIPTS and not re.search(f"[{SCRIPTS[lang]}]", text)):
                    counts[field] += 1
                    print(field, "same" if same else "noscript", lang, path.parent.relative_to(content), text, sep="\t")
    print(f"{total} translations, English left: {dict(counts)}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
