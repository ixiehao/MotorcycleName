#!/usr/bin/env python3
"""Generate crawler-readable language pages and Markdown mirrors from the shared website copy."""

import html
import re
import sys
from pathlib import Path

SITE = "https://ixiehao.github.io/MotorcycleName/"
DATA = "https://raw.githubusercontent.com/ixiehao/MotorcycleName/main/dist/motorcycle-names-database.json"
REPO = "https://github.com/ixiehao/MotorcycleName"
LANGUAGES = ("en", "zh-CN", "zh-TW", "ja")
LABELS = {
    "en": ("Data", "Pages", "Source", "Full JSON database", "License: CC BY-SA 4.0.",
           "Names and sales status can vary by market and over time. Confirm formal naming with the manufacturer."),
    "zh-CN": ("数据", "页面", "源码", "完整 JSON 资料库", "许可：CC BY-SA 4.0。",
              "车型名称和销售状态可能因市场与时间而异；正式名称请以制造商公布的信息为准。"),
    "zh-TW": ("資料", "頁面", "原始碼", "完整 JSON 資料庫", "授權：CC BY-SA 4.0。",
              "車型名稱和銷售狀態可能因市場與時間而異；正式名稱請以製造商公布的資訊為準。"),
    "ja": ("データ", "ページ", "ソース", "完全な JSON データベース", "ライセンス：CC BY-SA 4.0。",
           "名称や販売状況は市場や時期によって異なる場合があります。正式名称はメーカーの情報をご確認ください。"),
}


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
        match = re.search(
            rf'\n    {key}: \{{\s*meta: "([^"\n]+)",\s*desc: "([^"\n]+)",\s*'
            rf'eyebrow: "[^"\n]+",\s*title: "([^"\n]+)",\s*intro: "([^"\n]+)"',
            script,
        )
        if not match:
            raise ValueError(f"Missing metadata for {lang}")
        meta, description, _headline, intro = match.groups()
        title, description, intro = (html.escape(value, quote=True) for value in (meta, description, intro))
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
        page = replace_once(r'(<link id="markdown" rel="alternate" type="text/markdown" href=")[^"]*("\s*/>)',
                            f'<link id="markdown" rel="alternate" type="text/markdown" href="{SITE}{lang}.md" />', page)
        page = re.sub(r'(<a href="[A-Za-z-]+\.html" data-language="[A-Za-z-]+") aria-current="page"(>[^<]*</a>)', r'\1\2', page)
        marker = f'<a href="{lang}.html" data-language="{lang}"'
        page = replace_once(re.escape(marker) + r'>', f'{marker} aria-current="page">', page)
        (site / f"{lang}.html").write_text(page, encoding="utf-8")
        data_label, pages_label, source_label, download_label, license_label, trust = LABELS[lang]
        markdown = [
            f"# {html.unescape(title)}", "", f"> {html.unescape(description)}", "", f"<{url}>", "",
            html.unescape(intro), "",
            f"## {data_label}", "",
            f"- [{download_label}]({DATA})",
            f"- {license_label}{' ' if lang == 'en' else ''}{trust}", "",
            f"## {pages_label}", "",
            *[f"- [{label}]({SITE}{code}.md)" for code, label in
              (("en", "English"), ("zh-CN", "简体中文"), ("zh-TW", "繁體中文"), ("ja", "日本語"))],
            "", f"## {source_label}", "", f"- [GitHub]({REPO})", "",
        ]
        (site / f"{lang}.md").write_text("\n".join(markdown), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: build_pages_languages.py SITE_DIRECTORY")
    main(sys.argv[1])
