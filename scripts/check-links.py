"""Check rendered links and anchors. CI also checks the Java guide paths."""
import os
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.links = []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if "id" in values:
            self.ids.add(values["id"])
        for attr in ("href", "src"):
            if values.get(attr):
                self.links.append(values[attr])


root = Path("_site")
pages = {path: Page(path) for path in root.rglob("*.html")}
java = os.getenv("JAVA_GUIDES_ROOT")
prefix = "/Nanofaas/nanofaas-control-plane-java/blob/main/"
errors = []
for path, page in pages.items():
    for link in page.links:
        url = urlsplit(urljoin("https://nanofaas.github.io/" + str(path.relative_to(root)), link))
        if url.hostname == "nanofaas.github.io":
            target = root / unquote(url.path).lstrip("/")
            if target.is_dir():
                target /= "index.html"
            if target.is_file() and (not url.fragment or
                                     target in pages and unquote(url.fragment) in pages[target].ids):
                continue
        elif java and url.hostname == "github.com" and url.path.startswith(prefix):
            if (Path(java) / unquote(url.path[len(prefix):])).is_file():
                continue
        else:
            continue
        errors.append(f"{path}: {link}")
if errors:
    raise SystemExit("\n".join(errors))
