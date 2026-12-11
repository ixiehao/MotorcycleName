#!/usr/bin/env python3
"""Generate crawler-readable language pages from the shared website copy."""

import html
import re
import sys
from pathlib import Path

SITE = "https://ixiehao.github.io/MotorcycleName/"
LANGUAGES = ("en", "zh-CN", "zh-TW", "ja")


def replace_once(pattern: str, replacement: str, source: str) -> str:
    result, count = re.subn(pattern, lambda _: replacement, source, count=0)
    if count != 1:
        raise ValueError(f"Expected one match for {pattern}, found {count}")
    return result


def main(directory: str) -> None:
    site = Path(directory)
    template = (site / "index.html").read_text(encoding="utf-8")
    script = (site / "promotion.js").read_text(encoding="utf-8")
    for lang in LANGUAGES:
        key = re.escape(lang if lang in ("en", "ja") else f'"{lang}"')
        match = re.search(rf'\n    {key}: \{{\s*meta: "([^"\n]+)",\s*desc: "([^"\n]+)"', script)
        if not match:
            raise ValueError(f"Missing metadata for {lang}")
        title, description = map(lambda value: html.escape(value, quote=True), match.groups())
        url = SITE + lang + ".html"
        page = replace_once(r'<html lang="[^"]+">', f'<html lang="{lang}">', template)
        page = replace_once(r'<title>[^<]*</title>', f'<title>{title}</title>', page)
        for identifier, value in (("meta-description", description), ("og-title", title),
                                  ("og-description", description), ("twitter-title", title),
                                  ("twitter-description", description), ("og-image-alt", title),
                                  ("twitter-image-alt", title), ("og-url", url)):
            pattern = rf'(<meta id="{identifier}" [^>]* content=")[^"]*("\s*/>)'
            page, count = re.subn(pattern, lambda m: m.group(1) + value + m.group(2), page)
            if count != 1:
                raise ValueError(f"Expected one {identifier}, found {count}")
        page = replace_once(r'(<link id="canonical" rel="canonical" href=")[^"]*("\s*/>)',
                            f'<link id="canonical" rel="canonical" href="{url}" />', page)
        (site / f"{lang}.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: build_pages_languages.py SITE_DIRECTORY")
    main(sys.argv[1])
