"""Parse the SEO-relevant facts of one HTML page: title, meta description, H1, canonical, robots, hreflang,
and for AI readiness the text a crawler sees without JavaScript and the JSON-LD types.

Head-only signals (canonical, hreflang, robots meta) are read from <head> only, as search engines do.
HTTP headers add `Link: rel=canonical` and `X-Robots-Tag`.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from urllib.parse import urljoin

_LINK_HEADER_RE = re.compile(r'<([^>]+)>\s*;([^,]*)')
# head-only tags looked for in <body> (a <title> inside an inline SVG is fine and does not count)
BODY_HEAD_TAGS = (("title", "title"), ("meta description", "meta[name=description]"),
                  ("meta robots", "meta[name=robots]"), ("viewport", "meta[name=viewport]"),
                  ("canonical", "link[rel=canonical]"), ("hreflang", "link[rel=alternate][hreflang]"))
# Head-only meta tags whose place in <body> also shows that <head> ended early (OG/Twitter: link previews). JSON-LD is
# valid in <body>, so it is reported only alongside these, never alone.
BODY_SOCIAL_TAGS = (("Open Graph", "meta[property^='og:']"), ("Twitter card", "meta[name^='twitter:']"))


@dataclass
class PageFacts:
    titles: list[str] = field(default_factory=list)
    descriptions: list[str] = field(default_factory=list)
    h1: list[str] = field(default_factory=list)
    canonicals: list[str] = field(default_factory=list)  # absolute, from <head> and the Link header
    head_canonicals: int = 0  # how many of them are <link> tags in <head>
    robots: list[str] = field(default_factory=list)  # meta robots/googlebot + X-Robots-Tag values, lower case
    hreflang: list[tuple[str, str]] = field(default_factory=list)  # (code as written, absolute href)
    html_lang: str | None = None
    viewport: str | None = None
    generator: str | None = None
    refresh: str | None = None  # <meta http-equiv=refresh> content
    text_chars: int | None = None  # visible main text in the raw HTML (no scripts, nav, header, footer), no spaces
    jsonld_types: list[str] = field(default_factory=list)  # @type of each JSON-LD item (incl. @graph)
    jsonld_invalid: int = 0  # JSON-LD blocks that do not parse
    # head-only tags that the parser found in <body>: <head> was closed early, usually by a <div> or other body
    # element written into it; browsers and search engines do the same (Google ignores canonical/hreflang there)
    body_head_tags: list[str] = field(default_factory=list)
    share_images: list[str] = field(default_factory=list)  # og:image, twitter:image and JSON-LD image, absolute
    body_social_tags: list[str] = field(default_factory=list)  # OG/Twitter in <body> (+ "JSON-LD" when also there)

    def to_dict(self) -> dict:
        return asdict(self)

    @property
    def noindex(self) -> bool:
        return any("noindex" in r or "none" in [t.strip() for t in r.split(",")] for r in self.robots)


def _in_svg(node) -> bool:
    p = node.parent
    while p is not None:
        if p.tag == "svg":
            return True
        p = p.parent
    return False


def _clean(text: str | None) -> str:
    return " ".join((text or "").split())


def _rel_tokens(value: str | None) -> set[str]:
    return {t.lower() for t in (value or "").split()}


def link_header_canonicals(value: str | None, base_url: str) -> list[str]:
    out = []
    for target, params in _LINK_HEADER_RE.findall(value or ""):
        m = re.search(r'rel\s*=\s*"?([^";]+)"?', params, re.I)
        if m and "canonical" in _rel_tokens(m.group(1)):
            out.append(urljoin(base_url, target.strip()))
    return out


def parse_page(html: bytes | str, base_url: str, headers: dict | None = None) -> PageFacts:
    from selectolax.lexbor import LexborHTMLParser  # imported late so offline tests of other modules don't need it

    text = html.decode("utf-8", "replace") if isinstance(html, bytes) else html
    tree = LexborHTMLParser(text)
    headers = headers or {}
    facts = PageFacts()

    root = tree.css_first("html")
    if root is not None:
        facts.html_lang = (root.attributes.get("lang") or "").strip() or None

    facts.titles = [_clean(n.text()) for n in tree.css("head title")]
    for label, sel in BODY_HEAD_TAGS:
        if label == "title":
            found = any(not _in_svg(n) for n in tree.css("body title"))
        else:
            found = tree.css_first("body " + sel) is not None
        if found:
            facts.body_head_tags.append(label)
    facts.body_social_tags = [label for label, sel in BODY_SOCIAL_TAGS if tree.css_first("body " + sel) is not None]
    if facts.body_social_tags and tree.css_first('body script[type="application/ld+json"]') is not None \
            and tree.css_first('head script[type="application/ld+json"]') is None:
        facts.body_social_tags.append("JSON-LD")
    for n in tree.css("head meta"):
        attrs = {k.lower(): v for k, v in n.attributes.items()}
        name = (attrs.get("name") or "").strip().lower()
        content = attrs.get("content")
        if (attrs.get("http-equiv") or "").strip().lower() == "refresh":
            facts.refresh = _clean(content)
        if name == "description":
            facts.descriptions.append(_clean(content))
        elif name in ("robots", "googlebot"):
            facts.robots.append(_clean(content).lower())
        elif name == "viewport":
            facts.viewport = _clean(content)
        elif name == "generator":
            facts.generator = _clean(content)

    images = [n.attributes.get("content") for n in tree.css(
        "meta[property='og:image'], meta[name='og:image'], meta[name='twitter:image'], meta[property='twitter:image']")]

    for n in tree.css("head link"):
        rel = _rel_tokens(n.attributes.get("rel"))
        href = (n.attributes.get("href") or "").strip()
        if not href:
            continue
        if "canonical" in rel:
            facts.canonicals.append(urljoin(base_url, href))
        elif "alternate" in rel and n.attributes.get("hreflang"):
            facts.hreflang.append((n.attributes["hreflang"].strip(), urljoin(base_url, href)))

    facts.head_canonicals = len(facts.canonicals)
    facts.canonicals += link_header_canonicals(headers.get("link"), base_url)
    if headers.get("x-robots-tag"):
        facts.robots.append(headers["x-robots-tag"].lower())
    facts.h1 = [_clean(n.text(deep=True)) for n in tree.css("h1")]

    for n in tree.css('script[type="application/ld+json"]'):
        try:
            data = json.loads(n.text() or "")
        except ValueError:
            facts.jsonld_invalid += 1
            continue
        for item in data if isinstance(data, list) else data.get("@graph", [data]) if isinstance(data, dict) else []:
            t = item.get("@type") if isinstance(item, dict) else None
            if isinstance(item, dict) and isinstance(item.get("image"), str):
                images.append(item["image"])
            facts.jsonld_types += [str(x) for x in t] if isinstance(t, list) else [str(t)] if t else []

    facts.share_images = list(dict.fromkeys(urljoin(base_url, i.strip()) for i in images if i and i.strip()))

    # What a crawler that does not run JavaScript reads: body text without code, page chrome and hidden templates.
    if tree.body is not None:
        for n in tree.body.css("script, style, noscript, template, svg, header, nav, footer"):
            n.decompose()
        facts.text_chars = len("".join(tree.body.text(separator=" ").split()))
    return facts
