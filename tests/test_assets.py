"""Check bundled assets without loading camera or ML dependencies."""
from html.parser import HTMLParser
import re
import unittest

from model_paths import PROJECT_ROOT, YOLO_CONFIG, YOLO_LABELS, YOLO_WEIGHTS


class AssetReferences(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ("src", "href") and value and value.startswith("../static/"):
                self.paths.append(value.removeprefix("../"))


class AssetTests(unittest.TestCase):
    def test_yolo_assets(self):
        for path in (YOLO_CONFIG, YOLO_LABELS, YOLO_WEIGHTS):
            self.assertTrue(path.is_file(), str(path))
            self.assertGreater(path.stat().st_size, 0)
        config = YOLO_CONFIG.read_text(encoding="utf-8")
        counts = re.findall(r"^classes\s*=\s*(\d+)", config, re.MULTILINE)
        labels = YOLO_LABELS.read_text(encoding="utf-8").splitlines()
        self.assertTrue(counts)
        self.assertTrue(all(int(count) == len(labels) for count in counts))

    def test_template_static_assets(self):
        for template in (PROJECT_ROOT / "templates").glob("*.html"):
            parser = AssetReferences()
            parser.feed(template.read_text(encoding="utf-8"))
            for path in parser.paths:
                self.assertTrue((PROJECT_ROOT / path).is_file(), f"{template.name}: {path}")


if __name__ == "__main__":
    unittest.main()
