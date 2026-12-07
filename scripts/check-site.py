#!/usr/bin/env python3
"""Check generated output, local links, seed content, RSS and static routes."""
from html.parser import HTMLParser
from html import unescape
from pathlib import Path
from urllib.parse import urlparse, unquote
import sys
import xml.etree.ElementTree as ET

class HTML(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links = []
        self.jokes = 0
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "div" and attrs.get("class") == "material":
            self.jokes += 1
        for attribute in ["href", "src"]:
            if attribute in attrs:
                self.links.append(attrs[attribute])


def check(root):
    home = (root / "index.html").read_text()
    assert HTML(home).jokes == 1, "Homepage should show one joke"
    assert "Sadgebra" in home and "$ du hast mich" not in home
    one = (root / "tracks/001/index.html").read_text()
    two = (root / "tracks/002/index.html").read_text()
    assert HTML(one).jokes == HTML(two).jokes == 1
    assert "clinical depression × seasonal depression is some tough mental health math" in one
    assert "$ du hast mich\ndu: cannot access 'hast': No such file or directory\ndu: cannot access 'mich': No such file or directory\n" in unescape(two)
    assert "Next · 002" in one and "Previous · 001" in two
    assert "og:description" in two and "data-copy=" in two
    assert HTML((root / "tracks/index.html").read_text()).jokes == 0
    assert (root / "random/index.html").is_file() and (root / "404.html").is_file()
    rss = ET.parse(root / "rss.xml")
    items = rss.findall("./channel/item")
    assert len(items) >= 2
    links = [i.findtext("link") for i in items]
    assert any(link.endswith("/tracks/001/") for link in links)
    assert any(link.endswith("/tracks/002/") for link in links)
    for page in root.rglob("*.html"):
        for link in HTML(page.read_text()).links:
            parsed = urlparse(link)
            if parsed.scheme and parsed.netloc != "dryrun.getmoist.dev":
                continue
            if not parsed.path.startswith("/"):
                continue
            target = root / unquote(parsed.path).lstrip("/")
            if parsed.path.endswith("/"):
                target /= "index.html"
            assert target.exists(), f"Broken local route in {page}: {link}"
    print("Static checks passed: content, one joke per page, navigation, RSS, links and fallback routes.")

if __name__ == "__main__":
    check(Path(sys.argv[1] if len(sys.argv) > 1 else "public"))
