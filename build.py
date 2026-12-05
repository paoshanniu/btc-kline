# -*- coding: utf-8 -*-
"""Inline data.js into template.html -> index.html (single self-contained file)."""
from pathlib import Path

base = Path(__file__).parent
tpl = (base / "template.html").read_text(encoding="utf-8")
data = (base / "data.js").read_text(encoding="utf-8")
html = tpl.replace("/*__DATA__*/", data)
(base / "index.html").write_text(html, encoding="utf-8")
print("index.html", len(html), "bytes")
