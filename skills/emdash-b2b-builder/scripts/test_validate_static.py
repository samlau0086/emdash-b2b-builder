#!/usr/bin/env python3
"""静态检查器的行为测试。"""

import tempfile
import unittest
from pathlib import Path

from validate_static import validate


class StaticValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.manifest = {
            "site": "https://example.com",
            "routes": [
                {"path": "/", "file": "index.html", "indexable": True, "contains": ["产品内容"]},
                {"path": "/thank-you/", "file": "thank-you/index.html", "indexable": False, "contains": ["成功"]},
            ],
        }
        (self.root / "index.html").write_text(
            '<title>产品</title><link rel="canonical" href="https://example.com/">'
            '<h1>产品内容</h1>', encoding="utf-8"
        )
        (self.root / "thank-you").mkdir()
        (self.root / "thank-you/index.html").write_text(
            '<title>感谢</title><meta name="robots" content="noindex"><h1>成功</h1>',
            encoding="utf-8",
        )
        (self.root / "sitemap.xml").write_text(
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            '<url><loc>https://example.com/</loc></url></urlset>', encoding="utf-8"
        )

    def test_valid_site(self):
        self.assertEqual(validate(self.root, self.manifest), [])

    def test_missing_page(self):
        (self.root / "index.html").unlink()
        self.assertTrue(any("缺少文件" in e for e in validate(self.root, self.manifest)))

    def test_content_in_script_is_not_page_content(self):
        (self.root / "index.html").write_text(
            '<title>产品</title><link rel="canonical" href="https://example.com/">'
            '<h1>首页</h1><script>产品内容</script>', encoding="utf-8"
        )
        self.assertTrue(any("缺少主要文字" in e for e in validate(self.root, self.manifest)))

    def test_canonical_sitemap_and_cms_reference_fail(self):
        (self.root / "index.html").write_text(
            '<title>产品</title><link rel="canonical" href="https://wrong.example/">'
            '<h1>产品内容</h1><img src="/_emdash/api/media/file/1">', encoding="utf-8"
        )
        (self.root / "sitemap.xml").write_text("<urlset/>", encoding="utf-8")
        errors = validate(self.root, self.manifest)
        self.assertTrue(any("canonical" in e for e in errors))
        self.assertTrue(any("sitemap" in e for e in errors))
        self.assertTrue(any("CMS" in e for e in errors))

    def test_path_escape_and_duplicate_file_fail(self):
        self.manifest["routes"].append(
            {"path": "/outside/", "file": "../outside.html", "indexable": True, "contains": ["内容"]}
        )
        self.manifest["routes"].append(
            {"path": "/duplicate/", "file": "index.html", "indexable": True, "contains": ["产品内容"]}
        )
        errors = validate(self.root, self.manifest)
        self.assertTrue(any("越出" in e for e in errors))
        self.assertTrue(any("重复路由或文件" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
