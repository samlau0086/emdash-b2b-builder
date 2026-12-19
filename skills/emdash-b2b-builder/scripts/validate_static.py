#!/usr/bin/env python3
"""检查路由清单对应的静态 HTML 和 sitemap。"""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title_parts = []
        self.text_parts = []
        self.headings = []
        self.canonicals = []
        self.robots = []
        self.hidden = 0
        self.in_title = False
        self.in_h1 = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ("script", "style", "template"):
            self.hidden += 1
        if tag == "title":
            self.in_title = True
        if tag == "h1":
            self.in_h1 = True
            self.headings.append("")
        if tag == "link" and "canonical" in attrs.get("rel", "").lower().split():
            self.canonicals.append(attrs.get("href", ""))
        if tag == "meta" and attrs.get("name", "").lower() == "robots":
            self.robots.append(attrs.get("content", "").lower())

    def handle_endtag(self, tag):
        if tag in ("script", "style", "template") and self.hidden:
            self.hidden -= 1
        if tag == "title":
            self.in_title = False
        if tag == "h1":
            self.in_h1 = False

    def handle_data(self, data):
        if self.in_title:
            self.title_parts.append(data)
        elif not self.hidden:
            self.text_parts.append(data)
        if self.in_h1 and self.headings:
            self.headings[-1] += data


def validate(dist, manifest):
    errors = []
    root = dist.resolve()
    site = manifest.get("site", "").rstrip("/")
    parsed_site = urlsplit(site)
    if parsed_site.scheme not in ("http", "https") or not parsed_site.netloc or parsed_site.path:
        errors.append("site 必须是无路径的 HTTP(S) 站点源")
    routes = manifest.get("routes")
    if not isinstance(routes, list) or not routes:
        return errors + ["routes 必须是非空数组"]

    seen_paths, seen_files, titles, indexable = set(), set(), set(), set()
    for route in routes:
        if not isinstance(route, dict):
            errors.append("路由项必须是对象")
            continue
        path, file = route.get("path"), route.get("file")
        if not isinstance(path, str) or not path.startswith("/") or "?" in path or "#" in path or ".." in path.split("/"):
            errors.append(f"无效路由: {path}")
            continue
        if not isinstance(file, str) or not file or Path(file).is_absolute():
            errors.append(f"{path}: 无效文件路径")
            continue
        target = (root / file).resolve()
        if not target.is_relative_to(root):
            errors.append(f"{path}: 文件越出构建目录")
            continue
        if path in seen_paths or target in seen_files:
            errors.append(f"{path}: 重复路由或文件")
        seen_paths.add(path)
        seen_files.add(target)
        if not isinstance(route.get("indexable"), bool):
            errors.append(f"{path}: indexable 必须是布尔值")
            continue
        contains = route.get("contains")
        if not isinstance(contains, list) or not contains or any(not isinstance(item, str) or not item.strip() for item in contains):
            errors.append(f"{path}: contains 必须是非空文字数组")
            continue
        if route["indexable"]:
            indexable.add(site + path)
        if not target.is_file():
            errors.append(f"{path}: 缺少文件 {file}")
            continue
        try:
            raw = target.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            errors.append(f"{path}: 文件读取失败: {exc}")
            continue
        page = Page()
        page.feed(raw)
        title = " ".join("".join(page.title_parts).split())
        text = " ".join(" ".join(page.text_parts).split())
        if not title or title in titles:
            errors.append(f"{path}: title 为空或重复")
        titles.add(title)
        if len(page.headings) != 1 or not page.headings[0].strip():
            errors.append(f"{path}: 必须有一个非空 H1")
        for expected in contains:
            if " ".join(expected.split()) not in text:
                errors.append(f"{path}: 缺少主要文字 {expected!r}")
        noindex = any("noindex" in item for item in page.robots)
        if route["indexable"]:
            if page.canonicals != [site + path]:
                errors.append(f"{path}: canonical 不匹配")
            if noindex:
                errors.append(f"{path}: 可索引页面包含 noindex")
        elif not noindex:
            errors.append(f"{path}: 非索引页面缺少 noindex")
        if "/_emdash/api/" in raw.lower():
            errors.append(f"{path}: 包含 CMS 运行时 API 引用")

    sitemap = root / "sitemap.xml"
    try:
        tree = ET.parse(sitemap)
        locations = [
            (element.text or "").strip()
            for element in tree.iter()
            if element.tag.rsplit("}", 1)[-1] == "loc"
        ]
        if tree.getroot().tag.rsplit("}", 1)[-1] != "urlset":
            errors.append("sitemap.xml 必须是 urlset；sitemap 索引需由项目单独验证")
        if len(locations) != len(set(locations)) or set(locations) != indexable:
            errors.append("sitemap.xml 与可索引路由不一致或含重复 URL")
    except (OSError, ET.ParseError) as exc:
        errors.append(f"无法读取 sitemap.xml: {exc}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        if not isinstance(manifest, dict):
            raise ValueError("清单根节点必须是对象")
        errors = validate(args.dist, manifest)
    except (OSError, UnicodeError, ValueError) as exc:
        errors = [f"清单读取失败: {exc}"]
    if errors:
        for error in errors:
            print(f"失败: {error}", file=sys.stderr)
        return 1
    print(f"通过: {len(manifest['routes'])} 条路由及 sitemap")
    return 0


if __name__ == "__main__":
    sys.exit(main())
